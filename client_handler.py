from openai import OpenAIError
from pydantic import ValidationError

from models import ProductRequest
from generate_listing import create_client, generate_product_listing


def format_errors(error):
    errors = []

    for issue in error.errors():
        field = ".".join(str(item) for item in issue["loc"])

        errors.append({
            "field": field,
            "message": issue["msg"]
        })

    return errors


def handle_client_request(payload: dict, client=None):
    try:
        product = ProductRequest.model_validate(payload)

    except ValidationError as error:
        return {
            "success": False,
            "data": None,
            "error_type": "input_validation",
            "errors": format_errors(error)
        }

    try:
        if client is None:
            with create_client() as api_client:
                listing = generate_product_listing(api_client, product)
        else:
            listing = generate_product_listing(client, product)

    except ValidationError as error:
        return {
            "success": False,
            "data": None,
            "error_type": "output_validation",
            "errors": format_errors(error)
        }

    except (OpenAIError, RuntimeError, ValueError) as error:
        if isinstance(error, OpenAIError):
            message = (
                "The AI service request failed. "
                "Please try again later or contact support."
            )
        else:
            message = (
                "Unable to generate a valid product listing. "
                "Please try again or contact support."
            )

        return {
            "success": False,
            "data": None,
            "error_type": "processing_error",
            "errors": [{"message": message}]
        }

    return {
        "success": True,
        "data": listing.model_dump(),
        "error_type": None,
        "errors": []
    }