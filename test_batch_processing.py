import json
from pathlib import Path
from unittest.mock import Mock
from types import SimpleNamespace

from batch_processing import load_batch, process_batch


def mock_response(name):
    listing = {
        "title": name,
        "description": (
            f"The {name} is presented here as a synthetic listing test. "
            * 15
        ),
        "features": [
            "Test feature one",
            "Test feature two",
            "Test feature three",
            "Test feature four",
            "Test feature five"
        ],
        "keywords": "clothing, cotton, casual, fashion, style, shirt, everyday, outfit, basic, wear"
    }

    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    content=json.dumps(listing)
                ),
                finish_reason="stop"
            )
        ]
    )


payloads = load_batch("data/batch_products.json")

client = Mock()

client.chat.completions.create.side_effect = [
    mock_response("Cotton T-shirt"),
    mock_response("Cotton Polo Shirt")
]

summary = process_batch(payloads, client)

assert summary["total"] == 4
assert summary["successful"] == 2
assert summary["failed"] == 2

assert [
    result["success"] for result in summary["results"]
] == [True, False, True, False]

assert client.chat.completions.create.call_count == 2

print("PASS: Batch processing completed")
print("Total requests:", summary["total"])
print("Successful:", summary["successful"])
print("Failed:", summary["failed"])
print("Simulated API calls:", client.chat.completions.create.call_count)

output_file = Path("outputs/batch_mock_results.json")
output_file.write_text(
    json.dumps(summary, indent=2),
    encoding="utf-8"
)

print("Batch results saved:", output_file)

# Test recovery after an API failure

from openai import OpenAIError

print("\nTesting batch resilience:")

failure_client = Mock()

failure_client.chat.completions.create.side_effect = [
    OpenAIError("Simulated API failure"),
    mock_response("Cotton Polo Shirt")
]

failure_summary = process_batch(payloads, failure_client)

assert failure_summary["total"] == 4
assert failure_summary["successful"] == 1
assert failure_summary["failed"] == 3

assert [
    result["success"]
    for result in failure_summary["results"]
] == [False, False, True, False]

assert failure_summary["results"][0]["error_type"] == "processing_error"

assert failure_client.chat.completions.create.call_count == 2

print("PASS: API exception handled")
print("PASS: Batch continued after API failure")
print("Successful:", failure_summary["successful"])
print("Failed:", failure_summary["failed"])

Path("outputs/batch_failure_results.json").write_text(
    json.dumps(failure_summary, indent=2),
    encoding="utf-8"
)


from tempfile import TemporaryDirectory
from batch_processing import BatchLoadError


print("\nTesting batch file error handling:")


def check_batch_error(file_path, expected_error):
    try:
        load_batch(file_path)

    except BatchLoadError as error:
        assert error.error_type == expected_error
        assert str(error)

        print(f"PASS: {expected_error}")
        print(f"  {error}")

    else:
        raise AssertionError(
            f"FAIL: Expected {expected_error}"
        )


with TemporaryDirectory() as directory:
    temporary_dir = Path(directory)

    # Test 1: Malformed batch JSON
    malformed = temporary_dir / "malformed.json"
    malformed.write_text('[{"name": "Product"}', encoding="utf-8")

    check_batch_error(malformed, "json_syntax")


    # Test 2: JSON object instead of array
    non_array = temporary_dir / "non_array.json"
    non_array.write_text('{"name": "Product"}', encoding="utf-8")

    check_batch_error(non_array, "invalid_batch_structure")


    # Test 3: Missing batch file
    check_batch_error(
        temporary_dir / "missing.json",
        "file_not_found"
    )


    # Test 4: Invalid file encoding
    invalid_encoding = temporary_dir / "encoding.json"
    invalid_encoding.write_bytes(b"\xff\xfe")

    check_batch_error(invalid_encoding, "file_read_error")


    # Test 5: Directory instead of file
    check_batch_error(temporary_dir, "file_read_error")


    # Test 6: Empty JSON array
    empty_batch = temporary_dir / "empty.json"
    empty_batch.write_text("[]", encoding="utf-8")

    payloads = load_batch(empty_batch)

    assert payloads == []

    empty_client = Mock()
    summary = process_batch(payloads, empty_client)

    assert summary["total"] == 0
    assert summary["successful"] == 0
    assert summary["failed"] == 0
    assert summary["results"] == []

    empty_client.chat.completions.create.assert_not_called()

    print("PASS: Empty batch handled without API calls")


print("\nAll batch file error tests passed.")