import json
from pathlib import Path
from pydantic import ValidationError
from models import ProductRequest


def failure_result(error_type, errors):
    return {
        "success": False,
        "data": None,
        "error_type": error_type,
        "errors": errors
    }


def load_and_validate_json(file_path):
    try:
        with Path(file_path).open("r", encoding="utf-8") as file:
            data = json.load(file)

        product = ProductRequest.model_validate(data)

        return {
            "success": True,
            "data": product,
            "error_type": None,
            "errors": []
        }

    except FileNotFoundError:
        return failure_result(
            "file_not_found",
            [{"field": "file", "message": "File not found"}]
        )

    except json.JSONDecodeError as error:
        return failure_result(
            "json_syntax",
            [{
                "field": "file",
                "message": f"Invalid JSON syntax: {error}"
            }]
        )

    except ValidationError as error:
        errors = []

        for issue in error.errors():
            field = ".".join(
                str(item) for item in issue["loc"]
            )

            errors.append({
                "field": field or "root",
                "message": issue["msg"]
            })

        return failure_result(
            "input_validation",
            errors
        )

    except (OSError, UnicodeError):
        return failure_result(
            "file_read_error",
            [{"field": "file", "message": "Unable to read file"}]
        )


if __name__ == "__main__":
    data_dir = Path(__file__).resolve().parent / "data"

    test_files = [
        "valid_product.json",
        "invalid_product.json",
        "malformed_product.json",
        "missing_product.json"
    ]

    for filename in test_files:
        print(f"\nTesting: {filename}")

        result = load_and_validate_json(data_dir / filename)

        if result["success"]:
            print("Validation successful.")
            print(result["data"].model_dump_json(indent=2))
        else:
            print(json.dumps(result, indent=2))
            print("Request rejected.")