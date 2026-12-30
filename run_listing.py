import sys
from pathlib import Path
from openai import OpenAIError
from pydantic import ValidationError

from validate_json import load_and_validate_json
from generate_listing import create_client, generate_product_listing


def main(file_path, output_file=None):
    validation_result = load_and_validate_json(file_path)

    if not validation_result["success"]:
        print(f"Error type: {validation_result['error_type']}")

        for issue in validation_result["errors"]:
            print(f"- {issue['field']}: {issue['message']}")

        print("Request rejected before API call.")
        return 1

    product = validation_result["data"]

    print("Input validation successful.")
    print("Sending validated data to OpenAI...")

    try:
        with create_client() as client:
            listing = generate_product_listing(client, product)

    except ValidationError as error:
        print("API output failed validation:")

        for issue in error.errors():
            field = ".".join(str(item) for item in issue["loc"])

            print(f"- {field}: {issue['msg']}")

            if field == "description":
                value = issue.get("input")

                if isinstance(value, str):
                    print(f"  Actual word count: {len(value.split())}")

        return 1

    except OpenAIError as error:
        print(f"API request failed: {type(error).__name__}")
        return 1

    except (RuntimeError, ValueError) as error:
        print(f"Processing failed: {error}")
        return 1

    print("Output validation successful.")

    result = listing.model_dump_json(indent=2)
    print(result)

    if output_file is None:
        output_file = (
            Path(__file__).resolve().parent
            / "outputs"
            / "live_listing.json"
        )
    else:
        output_file = Path(output_file)

    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(result, encoding="utf-8")

    print(f"\nListing saved to: {output_file}")

    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python run_listing.py <json_file>")
        sys.exit(1)

    sys.exit(main(sys.argv[1]))