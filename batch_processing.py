import json
from pathlib import Path

from client_handler import handle_client_request


def process_batch(payloads, client=None):
    if not isinstance(payloads, list):
        raise ValueError("Batch input must be a JSON array")

    results = []

    for index, payload in enumerate(payloads, start=1):
        result = handle_client_request(payload, client)
        result["request_id"] = index
        results.append(result)

    successful = sum(result["success"] for result in results)

    return {
        "total": len(results),
        "successful": successful,
        "failed": len(results) - successful,
        "results": results
    }


class BatchLoadError(ValueError):
    def __init__(self, error_type, message):
        self.error_type = error_type
        super().__init__(message)


def load_batch(file_path):
    try:
        with Path(file_path).open("r", encoding="utf-8") as file:
            payloads = json.load(file)

    except FileNotFoundError:
        raise BatchLoadError(
            "file_not_found",
            "Batch file not found"
        ) from None

    except json.JSONDecodeError:
        raise BatchLoadError(
            "json_syntax",
            "Batch file contains invalid JSON"
        ) from None

    except (OSError, UnicodeError):
        raise BatchLoadError(
            "file_read_error",
            "Unable to read batch file"
        ) from None

    if not isinstance(payloads, list):
        raise BatchLoadError(
            "invalid_batch_structure",
            "Batch input must be a JSON array"
        )

    return payloads