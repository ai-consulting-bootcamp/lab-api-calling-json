from pathlib import Path
from dotenv import dotenv_values
from openai import OpenAI

from models import ProductRequest, ProductListing
from create_prompt import create_product_listing_prompt


def create_client():
    env_path = Path(__file__).resolve().parent / ".env"
    api_key = dotenv_values(env_path).get("OPENAI_API_KEY")

    if not api_key or api_key == "your_openai_api_key_here":
        raise RuntimeError("OpenAI API key is missing")

    return OpenAI(
        api_key=api_key,
        timeout=30.0,
        max_retries=2
    )


def generate_product_listing(
    client,
    product: ProductRequest
) -> ProductListing:

    if not isinstance(product, ProductRequest):
        raise TypeError("A validated ProductRequest is required")

    prompt = create_product_listing_prompt(product)

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        response_format={"type": "json_object"},
        max_completion_tokens=800
    )

    choices = getattr(response, "choices", None)

    if not isinstance(choices, (list, tuple)) or not choices:
        raise RuntimeError("API response contains no valid choices")

    choice = choices[0]
    message = getattr(choice, "message", None)

    if message is None or not hasattr(message, "content"):
        raise RuntimeError("API response is missing message content")

    if getattr(choice, "finish_reason", None) != "stop":
        raise RuntimeError("API response was incomplete")

    content = message.content

    if content is None:
        raise ValueError("Empty API response")

    if not isinstance(content, str):
        raise RuntimeError("API response content has an invalid type")

    if not content.strip():
        raise ValueError("Empty API response")
    listing = ProductListing.model_validate_json(content)

    return listing