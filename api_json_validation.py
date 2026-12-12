
"""
API with JSON Validation using Pydantic
Steps 1 to 6: Complete JSON API validation workflow
"""

import json
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field, ValidationError, field_validator


# Load API key
env_path = Path(__file__).resolve().parent.parent / "OpenAI_API" / ".env"
load_dotenv(dotenv_path=env_path)

client = OpenAI()


# Input model
class ProductRequest(BaseModel):
    name: str = Field(min_length=1)
    price: float = Field(gt=0)
    category: str = Field(min_length=1)
    description: str = Field(min_length=1)
    additional_info: Optional[str] = None

    @field_validator("name", "category", "description")
    @classmethod
    def text_must_not_be_empty(cls, value):
        if not value.strip():
            raise ValueError("This field cannot be empty")
        return value


# Output model
class ProductListing(BaseModel):
    title: str
    description: str
    features: list[str]
    keywords: str

    @field_validator("title", "description", "keywords")
    @classmethod
    def text_must_not_be_empty(cls, value):
        if not value.strip():
            raise ValueError("This field cannot be empty")
        return value


# Create prompt
def create_product_listing_prompt(product):
    return f"""
You are an expert e-commerce copywriter.

Create a professional product listing using:

Product name: {product.name}
Price: ${product.price:.2f}
Category: {product.category}
Description: {product.description}
Additional information: {product.additional_info or "None"}

Return a JSON object with:
- title: SEO-friendly title, maximum 60 characters
- description: product description of 150-200 words
- features: list of 5-7 key features
- keywords: string containing 10-15 SEO keywords
"""


# Generate and validate listing
def generate_product_listing(product):
    prompt = create_product_listing_prompt(product)

    response = client.responses.create(
        model="gpt-4o-mini",
        input=prompt,
        text={"format": {"type": "json_object"}}
    )

    listing_data = json.loads(response.output_text)

    return ProductListing.model_validate(listing_data)


# Handle one client request
def handle_client_request(payload: dict):
    try:
        # Validate incoming product data
        product = ProductRequest.model_validate(payload)

        # Generate and validate product listing
        listing = generate_product_listing(product)

        return {
            "success": True,
            "data": {
                "product": product.model_dump(),
                "listing": listing.model_dump()
            },
            "error": None
        }

    except ValidationError as error:
        return {
            "success": False,
            "data": None,
            "error": {
                "type": "ValidationError",
                "details": error.errors()
            }
        }

    except Exception as error:
        return {
            "success": False,
            "data": None,
            "error": {
                "type": "ProcessingError",
                "details": str(error)
            }
        }


# Validate a JSON file
def validate_json_file(file_name):
    file_path = Path(__file__).parent / file_name

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        product = ProductRequest.model_validate(data)

        print(f"\nInput validation successful: {file_name}")
        return product

    except (ValidationError, json.JSONDecodeError, FileNotFoundError) as error:
        print(f"\nInput validation failed: {file_name}")
        print(error)
        return None


# Process one product from a JSON file
def process_product(file_name):
    file_path = Path(__file__).parent / file_name

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            payload = json.load(file)

        result = handle_client_request(payload)

        print("\nCLIENT REQUEST RESULT")
        print(json.dumps(result, indent=4, ensure_ascii=False))

    except (json.JSONDecodeError, FileNotFoundError) as error:
        print("File error:", error)


# Process multiple client requests
def process_batch_requests(file_name):
    file_path = Path(__file__).parent / file_name

    successful_requests = []
    errors = []

    with open(file_path, "r", encoding="utf-8") as file:
        products = json.load(file)

    for index, payload in enumerate(products, start=1):
        print(f"\nProcessing product {index}: {payload.get('name', 'Unknown')}")

        result = handle_client_request(payload)

        if result["success"]:
            successful_requests.append(result["data"])
            print("Listing generated successfully!")

        else:
            errors.append({
                "product": payload.get("name", "Unknown"),
                "error": result["error"]
            })
            print("Request failed!")

    results = {
        "successful_requests": successful_requests,
        "errors": errors,
        "summary": {
            "total_requests": len(products),
            "successful": len(successful_requests),
            "failed": len(errors)
        }
    }

    output_path = Path(__file__).parent / "batch_results.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    print("\nBATCH PROCESSING SUMMARY")
    print("Total requests:", len(products))
    print("Successful:", len(successful_requests))
    print("Failed:", len(errors))
    print("Results saved to batch_results.json")


print("=" * 50)
print("COMPLETE JSON API WORKFLOW")
print("=" * 50)

process_batch_requests("batch_products.json")
