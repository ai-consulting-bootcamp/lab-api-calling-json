# Lab M1.06 — API Calling with JSON

**Student:** Isata Dionne Koroma
**Programme:** Ironhack AI Consulting & Integration
**Date:** 30 December 2026

## 1. Lab Goal

The goal of this lab is to extend the previous ChatGPT
product listing generator with reliable JSON input
validation, API processing, output validation,
structured error handling and batch processing.

The application uses Pydantic to validate incoming
product information before making API requests and
to validate generated listings before accepting them.

## 2. Implementation

| File                                       | Purpose                            |
| ------------------------------------------ | ---------------------------------- |
| [pydantic_basics.py](pydantic_basics.py)   | Basic Pydantic validation          |
| [models.py](models.py)                     | Input and output validation models |
| [validate_json.py](validate_json.py)       | JSON loading and error handling    |
| [create_prompt.py](create_prompt.py)       | JSON-based prompt construction     |
| [generate_listing.py](generate_listing.py) | OpenAI API integration             |
| [run_listing.py](run_listing.py)           | Live single-request workflow       |
| [batch_processing.py](batch_processing.py) | Multiple-request processing        |
| [client_handler.py](client_handler.py)     | Reusable client request handler    |
| [requirements.txt](requirements.txt)       | Dependency versions                |

## 3. Validation Rules

### Input validation

- Product name must contain letters and cannot be empty.
- Price must be numeric, finite and greater than zero.
- Category, article type and colour are required.
- Additional information is optional.
- Unexpected fields are rejected.
- Incorrect data types are rejected.

### Output validation

- Title: 1–60 characters.
- Description: 150–200 words.
- Features: 5–7 non-empty strings.
- SEO keywords: 10–15 non-empty, comma-separated keywords.

## 4. Live Run and Evidence

Command:

```bash
python run_listing.py data/valid_product.json
```

Input:

[Valid product JSON](data/valid_product.json)

The request contains a blue cotton T-shirt priced at
19.99, including its category, article type and
additional product information.

Model used: gpt-4o-mini.

The live API response passed output validation and
was saved to the following file:

[Final live output](outputs/live_listing.json)

### Verified output metrics

| Validation rule    | Actual result | Status |
| ------------------ | ------------: | ------ |
| Title length       | 49 characters | PASS   |
| Description length |     175 words | PASS   |
| Product features   |             7 | PASS   |
| SEO keywords       |            10 | PASS   |

## 5. Error Handling and Troubleshooting

During live testing, the API generated a description
containing only 95 words.

Pydantic rejected the response because the required
description length was 150–200 words.

The prompt was improved by specifying three paragraphs,
a target of approximately 180 words and explicit
word-count instructions.

The subsequent live response contained 175 words
and passed validation.

The original validation rules were retained.

Other tested errors included:

- Missing required fields.
- Incorrect data types.
- Negative prices.
- Empty product names.
- Unexpected fields.
- Malformed JSON.
- Missing files.
- Invalid and empty API responses.
- Simulated API exceptions.

The malformed JSON file is intentionally invalid.

## 6. Batch Processing

Input dataset:

[Batch products](data/batch_products.json)

The offline batch test used four requests:
two valid and two invalid.

| Scenario              | Total | Successful | Failed |
| --------------------- | ----: | ---------: | -----: |
| Mixed batch           |     4 |          2 |      2 |
| Simulated API failure |     4 |          1 |      3 |

The application continued processing subsequent
requests after individual failures.

Evidence:

- [Batch mock results](outputs/batch_mock_results.json)
- [Batch failure results](outputs/batch_failure_results.json)

These tests used simulated API responses and did
not make live API requests.

## 7. Client Request Handler

The reusable handle_client_request() function validates
input, processes valid requests, validates API output
and returns a consistent response structure.

Response fields:

- success
- data
- error_type
- errors

The same handler is reused in batch processing.

All five client handler checks passed.

[Client handler test results](outputs/client_handler_results.json)

## 8. Testing and Reproducibility

Environment: Python 3.11.13.

Install the documented dependencies in a suitable
Python environment using:

```bash
python -m pip install -r requirements.txt
```

For live testing, create a local .env file based
on .env.example and configure an OpenAI API key.

The actual .env file is excluded from Git.

### Offline regression tests

Run from the repository root:

```bash
python pydantic_basics.py
python test_models.py
python validate_json.py
python test_api_integration.py
python test_batch_processing.py
python test_client_handler.py
```

The complete chained test suite finished with:

```text
Test suite exit status: 0
```

Dependency verification returned:

```text
No broken requirements found.
```

The test files reuse synthetic data and the saved
live listing. No live API calls are required for
these offline tests.

Installation in a completely fresh environment
has not yet been independently verified.

## 9. Limitations

Pydantic verifies data types, structure and defined
business rules. It does not guarantee factual accuracy.

The live listing included claims about softness,
breathability and durability that were not explicitly
provided by the client. A currency was also assumed.

Additional factual verification and human review
would be necessary before publishing listings.

API exceptions were simulated during offline tests.
Live network outage and retry behaviour were not tested.

## 10. Learning Reflection

This lab demonstrates the importance of validating
data before and after AI processing.

Pydantic reduces manual validation code and provides
structured feedback when business rules are violated.

Early validation prevents unnecessary API requests,
reduces processing costs and improves reliability.

Batch processing and structured exception handling
allow individual requests to fail without stopping
the entire workflow.

These principles are also relevant to healthcare AI
integration, where valid structure must not be confused
with clinically accurate information.

## 11. Reusable Rule for Future Labs

Always validate incoming data before API processing
and independently validate generated output before
accepting or forwarding it.

Never weaken validation rules simply to accommodate
incorrect AI-generated responses.

Keep API credentials outside version control.

## 12. Development Environment

- Operating system: macOS.
- Development environment: Visual Studio Code.
- Environment manager: Anaconda.
- Conda environment: ai-consulting.
- Python version: 3.11.13.
- Pydantic version: 2.14.4.
- OpenAI SDK version: 3.65.0.
- python-dotenv version: 1.2.4.

The existing environment was inspected before installing
additional packages. All required dependencies were
already available and compatible according to pip check.

No unnecessary package installations were performed.

## 13. Development and Troubleshooting History

| Problem                         | Cause                                                                 | Resolution                                                       |
| ------------------------------- | --------------------------------------------------------------------- | ---------------------------------------------------------------- |
| Python interpreter mismatch     | VS Code selected Python 3.9.6 instead of the active Conda environment | Selected ai-consulting Python 3.11.13                            |
| NameError in SimpleProduct      | Product instance was created inside its class definition              | Corrected Python indentation                                     |
| zsh no matches found            | A Python dictionary expression was entered into the shell             | Distinguished terminal commands from Python expressions          |
| Malformed JSON                  | Intentionally missing comma                                           | Handled JSONDecodeError separately                               |
| ImportError in batch processing | Python code was accidentally pasted into the JSON dataset             | Moved the code into batch_processing.py                          |
| API key not initially loaded    | Credentials were not configured in the new repository                 | Reused the existing key through a protected local .env file      |
| API output validation failure   | Generated description contained only 95 words                         | Improved prompt structure; subsequent output contained 175 words |

## 14. Security and API Cost Management

The repository uses a local .env file for credentials
and a public .env.example containing only a placeholder.

The .gitignore excludes credentials, Python cache files,
local editor settings and virtual environments.

The .env file permissions were restricted.

The API client was configured with:

- Model: gpt-4o-mini.
- Request timeout: 30 seconds.
- Maximum automatic retries: 2.
- Maximum completion tokens: 800 per attempt.

Invalid requests are rejected before reaching the API.

Mock testing was used extensively to avoid unnecessary
API costs.

Actual API charges and token consumption were not
independently measured in this lab.

## 15. Learning Reflection — Six Questions

### 1. Data Validation

Validation prevents incomplete, incorrect or unexpected
data from entering downstream processing. It reduces
unnecessary API requests and improves reliability.

### 2. Pydantic

Pydantic provides declarative validation rules,
automatic type checking, custom validators and
structured error messages.

This reduces repetitive manual validation code.

### 3. Error Handling

Specific validation errors identify which fields failed
and why. Detailed error handling helped identify the
95-word description problem during live testing.

### 4. Type Safety

Python type hints describe expected data types.
Pydantic enforces the declared types and validation
constraints at runtime.

### 5. API Design

Validation improves reliability by rejecting invalid
requests before processing and checking generated
responses before forwarding them.

Consistent response structures also simplify
integration with downstream applications.

### 6. Best Practices

The most useful patterns demonstrated were:

- Validate early.
- Independently validate AI output.
- Separate validation from processing logic.
- Use reusable request handlers.
- Return structured error responses.
- Isolate individual batch failures.
- Use mock tests before live requests.
- Protect credentials.
- Document actual failures and limitations.

## 16. Healthcare AI Consulting Relevance

The same validation architecture can be adapted to
healthcare AI integration workflows, such as anonymous
patient feedback processing and structured clinical
information exchange.

However, JSON schema compliance does not establish
clinical correctness, patient safety or regulatory
compliance.

Additional domain-specific validation, human oversight
and governance would be required.

## 17. Rubric Self-Assessment

| Criterion                          | Supporting evidence               |
| ---------------------------------- | --------------------------------- |
| 1. JSON schema validation          | models.py and JSON test files     |
| 2. Pydantic validation             | pydantic_basics.py                |
| 3. Structured data models          | ProductRequest and ProductListing |
| 4. API request validation          | client_handler.py                 |
| 5. Graceful error handling         | validate_json.py                  |
| 6. API integration                 | generate_listing.py               |
| 7. Complete validation workflow    | run_listing.py                    |
| 8. Product models                  | models.py                         |
| 9. JSON input validation           | validate_json.py                  |
| 10. Validation error handling      | test_models.py                    |
| 11. Validation with API processing | test_api_integration.py           |
| 12. End-to-end processing          | outputs/live_listing.json         |
| 13. Pydantic setup                 | pydantic_basics.py                |
| 14. Product data models            | models.py                         |
| 15. JSON file validation           | data/ and validate_json.py        |
| 16. ChatGPT integration            | generate_listing.py               |
| 17. Multiple requests              | test_batch_processing.py          |
| 18. Client request handler         | test_client_handler.py            |

All 18 core criteria are addressed in this
self-assessment. Official grading remains subject
to the Ironhack review process.

## Post-Submission Iteration: Response to Ironhack Feedback

- **Date:** 30 December 2026
- **Student:** Isata Dionne Koroma
- **Programme:** Ironhack AI Consulting & Integration
- **Lab:** M1.06 – API Calling with JSON

### 1. Purpose of the Second Iteration

After completing and submitting the initial lab,
I reviewed the iteration feedback provided by Ironhack.

The feedback recognised the strengths of the original
implementation and identified additional opportunities
to improve robustness, test coverage, structured error
handling and client-facing reliability.

All five technical feedback areas were addressed
through additional implementation and automated testing.

The original submission history and live API evidence
were preserved.

### 2. Feedback Response Matrix

| Lab Step | Feedback Recommendation                                       | Implemented Response                                    | Status |
| -------- | ------------------------------------------------------------- | ------------------------------------------------------- | ------ |
| Step 2   | Add maximum lengths and test field boundaries                 | Explicit field constraints and boundary tests           | PASS   |
| Step 3   | Return structured validation results and test file failures   | Refactored JSON loader and updated dependent components | PASS   |
| Step 4   | Guard against missing API choices and test runner behaviour   | Defensive response checks and runner-level tests        | PASS   |
| Step 5   | Handle batch-level file failures and invalid array structures | Custom BatchLoadError and automated tests               | PASS   |
| Step 6   | Preserve response consistency and protect provider details    | Defensive client handling and safe error messages       | PASS   |

These statuses represent locally verified implementation
and testing results, not an official Ironhack grade.

### 3. Step 2 – Product Data Model Improvements

**Modified files:**

- [models.py](models.py)
- [test_models.py](test_models.py)

Explicit maximum-length constraints were introduced for
the remaining user-supplied text fields.

| Field           | Maximum Characters | Accepted | Rejected |
| --------------- | -----------------: | -------: | -------: |
| name            |                100 |      100 |      101 |
| category        |                100 |      100 |      101 |
| article_type    |                100 |      100 |      101 |
| colour          |                 50 |       50 |       51 |
| additional_info |               1000 |     1000 |     1001 |

The selected maximum lengths are implementation design
decisions rather than exact values specified by Ironhack.

The existing name constraint was also included in the
boundary tests for consistency.

**Verification result:** 10 additional checks passed.

This demonstrates that configured limits are actually
enforced through automated boundary testing.

### 4. Step 3 – Structured JSON Input Validation

**Modified files:**

- [validate_json.py](validate_json.py)
- [run_listing.py](run_listing.py)
- [test_api_integration.py](test_api_integration.py)

**New test file:**

- [test_json_validation.py](test_json_validation.py)

Previously, the JSON loader printed validation errors
and returned None when validation failed.

The updated implementation returns a consistent
result containing four fields:

- success
- data
- error_type
- errors

A successful result contains a validated Pydantic
ProductRequest model.

A failed validation result contains no product data
and includes structured error information.

Example response:

```json
{
  "success": false,
  "data": null,
  "error_type": "input_validation",
  "errors": [
    {
      "field": "price",
      "message": "Input should be greater than 0"
    }
  ]
}
```

The example illustrates the structured error contract.

Before modifying the shared function, the following
command was used to identify dependent components:

```bash
git grep -n load_and_validate_json -- "*.py"
```

The runner and API integration tests were then adapted
to the updated return contract.

| Automated Test                             | Result |
| ------------------------------------------ | ------ |
| Valid JSON returns a validated model       | PASS   |
| Invalid product returns field-level errors | PASS   |
| Malformed JSON handled                     | PASS   |
| Missing file handled                       | PASS   |
| Invalid UTF-8 encoding handled             | PASS   |
| File read error handled                    | PASS   |

**Verification result:** 6 additional checks passed.

### 5. Step 4 – Defensive API Integration

**Modified files:**

- [generate_listing.py](generate_listing.py)
- [test_api_integration.py](test_api_integration.py)

The original implementation accessed the first
API choice directly.

An empty choices list could therefore cause an
uncaught IndexError.

Defensive response checks were introduced before
extracting and validating the generated content.

| API Response Scenario   | Result |
| ----------------------- | ------ |
| Missing choices         | PASS   |
| Empty choices           | PASS   |
| Missing message         | PASS   |
| Missing content         | PASS   |
| Incorrect content type  | PASS   |
| Incomplete response     | PASS   |
| Whitespace-only content | PASS   |
| Null content            | PASS   |

Unexpected response cases were rejected through
controlled exceptions.

The original four API integration checks also
continued to pass.

**Verification result:** 8 additional checks passed.

The API model, prompt configuration and original
output validation rules were retained.

### 6. Step 4 – Runner-Level Testing

**Modified file:**

- [run_listing.py](run_listing.py)

**New test file:**

- [test_run_listing.py](test_run_listing.py)

The runner was extended with an optional output
destination to support isolated automated testing.

Normal command-line execution retains its original
default output destination:

`outputs/live_listing.json`

Automated tests use temporary directories and
simulated API clients.

| Runner-Level Check                            | Result |
| --------------------------------------------- | ------ |
| Invalid input rejected before client creation | PASS   |
| Validated output saved and revalidated        | PASS   |
| Invalid API output not saved                  | PASS   |
| Malformed API response handled                | PASS   |
| Original live API evidence preserved          | PASS   |

The successful live response from the original
implementation was replayed through a mock client.

This verified the persistence workflow without
making a new live API request.

The original live evidence was compared before
and after testing and remained unchanged.

**Verification result:** 5 additional checks passed.

### 7. Step 5 – Batch Processing Improvements

**Modified files:**

- [batch_processing.py](batch_processing.py)
- [test_batch_processing.py](test_batch_processing.py)

The original batch loader allowed file and JSON
parsing exceptions to propagate directly.

A custom BatchLoadError exception was introduced
with a machine-readable error_type attribute
and a clear error message.

Supported batch error categories:

- file_not_found
- json_syntax
- file_read_error
- invalid_batch_structure

The loader now verifies that the top-level JSON
value is an array.

| Batch-Level Check                     | Result |
| ------------------------------------- | ------ |
| Malformed JSON rejected               | PASS   |
| Non-array JSON rejected               | PASS   |
| Missing batch file handled            | PASS   |
| Invalid encoding handled              | PASS   |
| File read error handled               | PASS   |
| Empty batch handled without API calls | PASS   |

Existing batch functionality was also reverified.

| Scenario              | Total | Successful | Failed |
| --------------------- | ----: | ---------: | -----: |
| Mixed-validity batch  |     4 |          2 |      2 |
| Simulated API failure |     4 |          1 |      3 |

The mixed-validity batch generated only two
simulated API calls.

The resilience test confirmed that failure of
one request did not prevent subsequent requests
from being processed.

**Verification result:** 6 additional checks passed.

### 8. Step 6 – Defensive Client Request Handling

**Modified files:**

- [client_handler.py](client_handler.py)
- [test_client_handler.py](test_client_handler.py)

The client handler retains its consistent
four-field response structure.

Defensive API response checks prevent malformed
response structures from escaping as uncaught
indexing or attribute errors in the tested scenarios.

Client-facing processing error messages were
changed from exception class names to predefined,
understandable messages.

Raw provider exception text is not returned
through these processing error responses.

| Defensive Client Check                 | Result |
| -------------------------------------- | ------ |
| Missing choices handled                | PASS   |
| Empty choices handled                  | PASS   |
| Missing message handled                | PASS   |
| Incorrect content type handled         | PASS   |
| Empty content handled                  | PASS   |
| Sensitive provider details not exposed | PASS   |
| Internal runtime details not exposed   | PASS   |

The security-related tests use fictional sensitive
information rather than actual credentials.

The original five client handler checks also
continued to pass.

**Verification result:** 7 additional checks passed.

Additional evidence:

- [Defensive Client Results](outputs/client_defensive_results.json)

### 9. Troubleshooting During the Second Iteration

Several development and editor issues occurred
while implementing the reviewer recommendations.

These were resolved incrementally rather than
bypassing validation or testing requirements.

| Issue                                                       | Observed Cause                                                   | Resolution                                                              |
| ----------------------------------------------------------- | ---------------------------------------------------------------- | ----------------------------------------------------------------------- |
| VS Code attempted to switch branches or close the workspace | GitHub Pull Requests extension reported revoked fork trust       | Restored trust for my own fork and continued in the existing repository |
| Incorrect indentation in ProductRequest                     | Newly inserted fields were not aligned inside the class          | Corrected field indentation and re-ran existing model tests             |
| NameError: valid_data is not defined                        | Boundary tests were accidentally inserted into models.py         | Moved tests into test_models.py where valid_data is available           |
| Incorrect indentation in run_listing.py                     | Partial code insertion disturbed the function structure          | Restored the complete function structure and verified syntax            |
| IndentationError in client_handler.py                       | The inserted exception block was incorrectly aligned             | Restored consistent indentation                                         |
| TypeError: NoneType object is not subscriptable             | The successful response was not returned correctly after editing | Restored the intended successful return and exception control flow      |

The following syntax checks were successfully performed:

```bash
python -m py_compile run_listing.py
python -m py_compile client_handler.py
```

The original tests and new tests were subsequently
executed to confirm that the corrections did not
break existing functionality.

### 10. Complete Expanded Regression Testing

The following eight scripts were executed:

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

Observed terminal result:

```text
PASS: Complete expanded regression suite
Test suite exit status: 0
```

The chained execution completed successfully,
confirming that all eight scripts exited without
an unexpected execution failure.

### 11. Additional Verified Checks

| Improvement Area                | Additional Passing Checks |
| ------------------------------- | ------------------------: |
| Product model boundary testing  |                        10 |
| Structured JSON validation      |                         6 |
| Defensive API response handling |                         8 |
| Runner-level testing            |                         5 |
| Batch file error handling       |                         6 |
| Defensive client handling       |                         7 |
| **Total**                       |                    **42** |

These 42 checks supplement the original lab tests.

They do not represent a code coverage percentage
or an official assessment score.

### 12. Live API Evidence and Offline Testing

The original successful live API response remains
available in:

[Original Live API Output](outputs/live_listing.json)

Its previously verified structural characteristics:

| Output Characteristic  | Verified Result |
| ---------------------- | --------------: |
| Title length           |   49 characters |
| Description length     |       175 words |
| Number of features     |               7 |
| Number of SEO keywords |              10 |

No additional live API calls were required during
the feedback improvement phase.

The expanded tests use mock clients, synthetic
failure scenarios, temporary files and previously
saved live output.

Mock results must not be interpreted as newly
generated live API results.

### 13. Supporting Evidence

| Evidence                         | File                                                                   |
| -------------------------------- | ---------------------------------------------------------------------- |
| Original live API output         | [live_listing.json](outputs/live_listing.json)                         |
| Mixed-validity batch results     | [batch_mock_results.json](outputs/batch_mock_results.json)             |
| Simulated batch failure results  | [batch_failure_results.json](outputs/batch_failure_results.json)       |
| Client request handler results   | [client_handler_results.json](outputs/client_handler_results.json)     |
| Defensive client handler results | [client_defensive_results.json](outputs/client_defensive_results.json) |
| Model validation tests           | [test_models.py](test_models.py)                                       |
| JSON validation tests            | [test_json_validation.py](test_json_validation.py)                     |
| API integration tests            | [test_api_integration.py](test_api_integration.py)                     |
| Runner-level tests               | [test_run_listing.py](test_run_listing.py)                             |
| Batch processing tests           | [test_batch_processing.py](test_batch_processing.py)                   |
| Client handler tests             | [test_client_handler.py](test_client_handler.py)                       |

### 14. Security and Reliability Considerations

The existing credential management approach
was retained.

API credentials remain separate from application
source code through the local .env configuration.

Defensive processing tests verify that fictional
provider and runtime details are not exposed
in client-facing error responses.

Invalid input is blocked before client creation
in the tested runner scenario.

Temporary test directories prevent automated
persistence tests from overwriting the original
live evidence.

These controls improve the reliability of the
educational implementation but do not constitute
a comprehensive production security audit.

### 15. Remaining Limitations

- Structural validation does not guarantee factual
  correctness of generated product claims.
- The original live listing includes claims about
  softness, breathability and durability that were
  not explicitly confirmed by the supplied input.
- The generated currency representation was not
  independently verified.
- No new live API output was generated after
  the feedback-driven code changes.
- API failures and unexpected response structures
  were simulated rather than induced on a live
  production service.
- Actual API token consumption and financial
  costs were not independently measured.
- Installation in a completely fresh environment
  was not reverified during this iteration.
- Not every possible filesystem, network or
  provider error has been tested.
- The optional bonus challenge was not part
  of this technical improvement iteration.
- Further work would be necessary before
  production deployment.

### 16. Learning Reflection

This second iteration helped me understand
that successful API integration involves more
than generating a valid response.

Reliable integration also requires predictable
data contracts, defensive programming, structured
error handling, automated testing and protection
of sensitive information.

I learned that changing the return structure
of a shared function can affect other
application components.

Searching for dependent functions before making
changes helped me understand these relationships.

Boundary testing demonstrated how to verify
whether configured validation limits actually work.

Mock testing made it possible to reproduce
failure scenarios without repeatedly consuming
API resources.

The troubleshooting process also reinforced
the importance of Python indentation, separation
of application code from test code and ensuring
that every expected control-flow path returns
an appropriate result.

### 17. Relevance to Healthcare AI Consulting

These concepts are directly relevant to my
professional interest in healthcare AI integration.

Clinical and administrative information systems
require reliable data exchange, input validation,
consistent outputs and predictable failure handling.

Structured error responses are particularly useful
when integrating multiple applications and APIs.

The separation of validated data, processing logic
and client-facing responses provides a foundation
for understanding more complex healthcare
interoperability workflows.

However, this lab uses e-commerce product data.
It is an educational example and is not a
clinically validated healthcare application.

Future healthcare implementations would require
additional clinical validation, privacy safeguards,
interoperability standards and appropriate
regulatory assessment.

### 18. Second Iteration Conclusion

All five technical feedback areas identified
by Ironhack were addressed.

The implementation was extended with 42
additional passing checks.

The complete expanded offline regression suite
finished successfully with exit status 0.

The original live API evidence was preserved,
and simulated test evidence was clearly
distinguished from live API results.

The updated implementation is ready for further
review through the existing GitHub pull request.
