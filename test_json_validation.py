from pathlib import Path
from tempfile import TemporaryDirectory

from models import ProductRequest
from validate_json import load_and_validate_json


data_dir = Path(__file__).resolve().parent / "data"

expected_keys = {
    "success",
    "data",
    "error_type",
    "errors"
}


def check_failure(result, expected_error):
    assert set(result.keys()) == expected_keys
    assert result["success"] is False
    assert result["data"] is None
    assert result["error_type"] == expected_error
    assert len(result["errors"]) > 0

    for issue in result["errors"]:
        assert "field" in issue
        assert "message" in issue


# Test 1: Valid JSON input
result = load_and_validate_json(
    data_dir / "valid_product.json"
)

assert set(result.keys()) == expected_keys
assert result["success"] is True
assert isinstance(result["data"], ProductRequest)
assert result["error_type"] is None
assert result["errors"] == []

print("PASS: Valid JSON returns validated product")


# Test 2: Invalid product data
result = load_and_validate_json(
    data_dir / "invalid_product.json"
)

check_failure(result, "input_validation")

fields = {issue["field"] for issue in result["errors"]}

assert {"name", "price", "category"}.issubset(fields)

print("PASS: Invalid product returns field-level errors")


# Test 3: Malformed JSON
result = load_and_validate_json(
    data_dir / "malformed_product.json"
)

check_failure(result, "json_syntax")

print("PASS: Malformed JSON handled")


with TemporaryDirectory() as directory:
    temporary_dir = Path(directory)

    # Test 4: Missing file
    result = load_and_validate_json(
        temporary_dir / "missing.json"
    )

    check_failure(result, "file_not_found")

    print("PASS: Missing file handled")

    # Test 5: Invalid UTF-8 encoding
    invalid_encoding = temporary_dir / "encoding.json"
    invalid_encoding.write_bytes(b"\xff\xfe")

    result = load_and_validate_json(invalid_encoding)

    check_failure(result, "file_read_error")

    print("PASS: Invalid file encoding handled")

    # Test 6: Directory instead of file
    result = load_and_validate_json(temporary_dir)

    check_failure(result, "file_read_error")

    print("PASS: File read error handled")


print("All JSON validation tests passed.")