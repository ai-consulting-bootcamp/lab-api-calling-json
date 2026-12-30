# API Calling with JSON

This repository contains everything you need for this lab.

## Files

- [`instructions.md`](./instructions.md) — the lab instructions
- [`rubric.md`](./rubric.md) — how your submission is graded; this is what the AI reviewer checks your PR against

## How to complete this lab

1. **Fork** this repository.
2. Do the work described in `instructions.md`, committing to your fork.
3. Open a **pull request** back into this repository.
4. You'll receive **AI feedback** on your PR based on `rubric.md`. Address any blocking feedback and push updates to the same PR.

## Submission hygiene

- Keep this repository scoped to this lab only — no unrelated projects or personal files.
- Use clear, descriptive filenames.
- Remove secrets, API keys, and tokens before committing.

---

## Student Implementation — Lab M1.06

**Author:** Isata Dionne Koroma

### Project Overview

A Python-based product listing generator that integrates
JSON validation, Pydantic models, the OpenAI API,
structured error handling and batch processing.

### Architecture

```mermaid
flowchart TD
    A[Client JSON Request] --> B[Pydantic Input Validation]
    B -->|Invalid| C[Structured Error Response]
    B -->|Valid| D[Prompt Construction]
    D --> E[OpenAI API]
    E --> F[Pydantic Output Validation]
    F -->|Invalid| C
    F -->|Valid| G[Validated JSON Response]
    E -->|API Failure| C
```

### Technologies

- Python 3.11.13
- Pydantic
- OpenAI API
- python-dotenv
- JSON
- unittest.mock
- Git and GitHub

### Installation

Use a suitable Python environment and install the
documented dependencies:

```bash
python -m pip install -r requirements.txt
```

For live API processing, create a local .env file
based on .env.example and configure an OpenAI API key.

Never commit the actual .env file.

### Run Offline Tests

```bash
python pydantic_basics.py
python test_models.py
python validate_json.py
python test_api_integration.py
python test_batch_processing.py
python test_client_handler.py
```

These tests do not require live API requests.
The client handler test replays the saved live listing.

### Run Live API Processing

```bash
python run_listing.py data/valid_product.json
```

This command makes a real OpenAI API request and
may incur API charges.

### Verified Results

- All six core practical lab steps implemented.
- Complete offline test suite finished with exit status 0.
- Live output passed all four structural validation rules.
- Mixed batch: two successful, two rejected requests.
- Simulated API failure: batch continued processing.
- All five client request handler checks passed.

### Evidence and Documentation

- [Complete lab proof](lab_proof.md)
- [Live API output](outputs/live_listing.json)
- [Batch processing results](outputs/batch_mock_results.json)
- [Batch resilience results](outputs/batch_failure_results.json)
- [Client handler results](outputs/client_handler_results.json)

### Limitations

Structural validation does not guarantee factual accuracy.
Generated product claims require independent verification.

Batch resilience was tested using simulated API responses.

The malformed JSON test fixture is intentionally invalid.

### Status

Core implementation and testing completed.

---

## Post-Submission Feedback Improvements

**Date:** 30 December 2026

Following the initial submission, all five technical
improvement areas identified in the Ironhack iteration
feedback were addressed and tested.

### Implemented Improvements

| Lab Step  | Improvement                                                         | Additional Checks Passed |
| --------- | ------------------------------------------------------------------- | -----------------------: |
| Step 2    | Explicit input field length constraints and boundary testing        |                       10 |
| Step 3    | Structured JSON validation results and automated file error testing |                        6 |
| Step 4    | Defensive API response handling                                     |                        8 |
| Step 4    | Runner-level validation and output persistence testing              |                        5 |
| Step 5    | Structured batch file error handling                                |                        6 |
| Step 6    | Defensive client handling and safe error messages                   |                        7 |
| **Total** | **Five feedback areas addressed**                                   |                   **42** |

### Input Validation Constraints

| Input Field     |  Maximum Length |
| --------------- | --------------: |
| name            |  100 characters |
| category        |  100 characters |
| article_type    |  100 characters |
| colour          |   50 characters |
| additional_info | 1000 characters |

These limits are implementation design decisions.
Automated boundary tests verify acceptance at each
maximum and rejection above it.

### Structured Validation Results

The JSON loader now returns a consistent result
containing:

- `success`
- `data`
- `error_type`
- `errors`

Successful validation returns a ProductRequest model
in the data field. Consumers can use `model_dump()`
to convert it into a dictionary.

Failed validation returns structured error information
instead of relying on printed messages and a None
return value.

Supported validation error categories include:

- input_validation
- file_not_found
- json_syntax
- file_read_error

The runner and API integration tests were adapted
to the updated return contract.

### API Reliability

Defensive checks now cover missing choices,
empty choices, missing messages, missing content,
incorrect content types, incomplete responses,
whitespace-only content and null content.

Runner-level tests verify that:

- Invalid input is rejected before API client creation.
- Validated output is persisted and revalidated.
- Invalid output is not saved.
- Unexpected API responses are handled.
- Original live API evidence remains unchanged.

The runner supports an optional output destination
for isolated testing while preserving its original
default output location and command-line interface.

### Batch Processing Reliability

A custom BatchLoadError exception provides
machine-readable error categories and clear messages
for batch-level file failures.

Automated tests cover malformed JSON, non-array input,
missing files, invalid encoding, file read errors
and empty batches.

Individual request failure isolation remains intact.

### Client Request Handling

The client handler preserves a consistent response
structure when API responses are malformed.

Fixed client-facing processing error messages help
prevent exposure of sensitive provider and internal
configuration details.

Automated tests use fictional sensitive values
to verify that these details are not returned.

### Complete Expanded Regression Suite

Run the following commands from the repository root:

```bash
python pydantic_basics.py && \
python test_models.py && \
python validate_json.py && \
python test_json_validation.py && \
python test_api_integration.py && \
python test_run_listing.py && \
python test_batch_processing.py && \
python test_client_handler.py && \
echo "PASS: Complete expanded regression suite"
```

Verified result on 30 December 2026:

```text
PASS: Complete expanded regression suite
Test suite exit status: 0
```

### Supporting Evidence

- [Detailed Lab Proof](lab_proof.md)
- [Original Live API Output](outputs/live_listing.json)
- [Batch Mock Results](outputs/batch_mock_results.json)
- [Batch Failure Results](outputs/batch_failure_results.json)
- [Client Handler Results](outputs/client_handler_results.json)
- [Defensive Client Results](outputs/client_defensive_results.json)
- [JSON Validation Tests](test_json_validation.py)
- [Runner-Level Tests](test_run_listing.py)

### Limitations

The expanded regression tests use simulated API
responses and previously saved live output.

No additional live API calls were required during
the feedback improvement phase.

Structural validation does not independently verify
the factual accuracy of generated product claims.

Production deployment would require further testing
of real network failures, operational monitoring,
security controls and factual output verification.

### Updated Status

All five technical feedback areas have been
addressed, and the complete expanded offline
regression suite has passed.

The updated implementation is ready for submission
and further review.
