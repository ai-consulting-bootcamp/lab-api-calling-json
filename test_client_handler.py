import json
from pathlib import Path
from unittest.mock import Mock, patch
from types import SimpleNamespace
from openai import OpenAIError

from client_handler import handle_client_request


payload = json.loads(
    Path("data/valid_product.json").read_text()
)

listing = json.loads(
    Path("outputs/live_listing.json").read_text()
)

client = Mock()


def mock_response(data):
    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    content=json.dumps(data)
                ),
                finish_reason="stop"
            )
        ]
    )


# Test 1: Valid request
client.chat.completions.create.return_value = mock_response(listing)

success = handle_client_request(payload, client)

assert success["success"] is True
assert success["data"] is not None
assert success["errors"] == []

print("PASS: Valid client request")


# Test 2: Invalid request
invalid_payload = {**payload, "price": -19.99}

with patch("client_handler.create_client") as factory:
    invalid = handle_client_request(invalid_payload)
    factory.assert_not_called()

assert invalid["success"] is False
assert invalid["error_type"] == "input_validation"

print("PASS: Invalid request rejected before API call")


# Test 3: Invalid API output
bad_listing = {**listing, "description": "Too short"}

client.chat.completions.create.return_value = mock_response(bad_listing)

invalid_output = handle_client_request(payload, client)

assert invalid_output["success"] is False
assert invalid_output["error_type"] == "output_validation"

print("PASS: Invalid API output rejected")


# Test 4: API failure
client.chat.completions.create.side_effect = OpenAIError(
    "Simulated API failure"
)

api_failure = handle_client_request(payload, client)

assert api_failure["success"] is False
assert api_failure["error_type"] == "processing_error"

print("PASS: API failure handled")


# Verify consistent response structure
expected_keys = {"success", "data", "error_type", "errors"}

results = {
    "valid_request": success,
    "invalid_request": invalid,
    "invalid_output": invalid_output,
    "api_failure": api_failure
}

for result in results.values():
    assert set(result.keys()) == expected_keys

print("PASS: Consistent response structure")

Path("outputs/client_handler_results.json").write_text(
    json.dumps(results, indent=2),
    encoding="utf-8"
)

print("Client handler results saved")


print("\nTesting defensive client request handling:")

defensive_results = {}

expected_keys = {
    "success",
    "data",
    "error_type",
    "errors"
}


def check_processing_failure(result):
    assert set(result.keys()) == expected_keys
    assert result["success"] is False
    assert result["data"] is None
    assert result["error_type"] == "processing_error"
    assert len(result["errors"]) > 0
    assert result["errors"][0]["message"]


response_cases = {
    "missing_choices": SimpleNamespace(),
    "empty_choices": SimpleNamespace(choices=[]),
    "missing_message": SimpleNamespace(
        choices=[SimpleNamespace()]
    ),
    "invalid_content_type": SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content=123),
                finish_reason="stop"
            )
        ]
    ),
    "empty_content": SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content=""),
                finish_reason="stop"
            )
        ]
    )
}


for label, response in response_cases.items():
    defensive_client = Mock()

    defensive_client.chat.completions.create.return_value = response

    result = handle_client_request(payload, defensive_client)

    check_processing_failure(result)

    defensive_client.chat.completions.create.assert_called_once()

    defensive_results[label] = result

    print(f"PASS: {label} handled with consistent response")


# Test that provider details are not exposed
private_detail = "SIMULATED_PRIVATE_PROVIDER_DETAIL"

defensive_client = Mock()

defensive_client.chat.completions.create.side_effect = OpenAIError(
    private_detail
)

result = handle_client_request(payload, defensive_client)

check_processing_failure(result)

assert private_detail not in json.dumps(result)

assert result["errors"][0]["message"] == (
    "The AI service request failed. "
    "Please try again later or contact support."
)

defensive_results["provider_error"] = result

print("PASS: Sensitive provider details not exposed")


# Test that internal runtime details are not exposed
defensive_client = Mock()

defensive_client.chat.completions.create.side_effect = RuntimeError(
    "SIMULATED_INTERNAL_CONFIGURATION_DETAIL"
)

result = handle_client_request(payload, defensive_client)

check_processing_failure(result)

assert "SIMULATED_INTERNAL_CONFIGURATION_DETAIL" not in json.dumps(result)

defensive_results["runtime_error"] = result

print("PASS: Internal runtime details not exposed")


# Save additional test evidence
Path("outputs/client_defensive_results.json").write_text(
    json.dumps(defensive_results, indent=2),
    encoding="utf-8"
)

print("Defensive client handler results saved.")
print("All defensive client handler tests passed.")