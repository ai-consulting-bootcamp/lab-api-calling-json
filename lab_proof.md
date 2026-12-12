# Lab Proof — API Calling with JSON

## 1. Objective

Extend the product listing generator to accept JSON product data, validate incoming requests using Pydantic, generate product listings through the OpenAI API, and handle errors reliably.

## 2. Files

- `api_json_validation.py` — Main Python script containing Pydantic models, JSON validation, OpenAI API integration, batch processing and client request handling.
- `valid_product.json` — Example of valid product data.
- `invalid_product.json` — Example of invalid product data.
- `batch_products.json` — JSON file containing multiple product requests, including one invalid product.
- `batch_results.json` — Generated results from batch processing.

## 3. Implementation

### Pydantic Models
Created `ProductRequest` to validate incoming product information, including product name, positive price, category, description and optional additional information.

Created `ProductListing` to validate the generated listing fields: title, description, features and keywords.

### JSON Validation
Loaded product data from JSON files and validated it using Pydantic. Invalid data was rejected with validation errors.

### OpenAI API Integration
Connected the validated product data to the OpenAI API using the `gpt-4o-mini` model. Generated JSON product listings and validated the output using `ProductListing`.

### Batch Processing
Implemented batch processing to handle multiple product requests in one run. Successful listings and errors were collected and saved to `batch_results.json`.

### Client Request