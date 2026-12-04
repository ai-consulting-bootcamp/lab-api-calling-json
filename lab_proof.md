# Lab Proof: API Calling with JSON (Pydantic Validation) – Extra

**Author:** Armand de Beer · **Date:** 4 Dec 2026 · **Notebook:** [`json_validation_lab.ipynb`](./json_validation_lab.ipynb) · **Data:** [`data/`](./data/)

## 1. Goal and artifacts
**Goal:** put Pydantic validation in front of and behind my ChatGPT product-listing generator from Lab M1.05, so bad client data never reaches the API and ChatGPT's reply is checked before I use it.

**Artifacts:**
- `json_validation_lab.ipynb`: all code and outputs, Steps 1–6.
- `data/valid_product.json`, `data/invalid_product.json` and `data/broken.json`: Step 3 test inputs.
- `data/batch_requests.json` (input) and `data/batch_results.json` (output): the Step 5 batch.
- `.env` holds `OPENAI_API_KEY` and is git-ignored. No key is in the notebook or the repo.

**Environment:** conda env `Day_1`, Pydantic 2.14.4, openai 3.63.0, model `gpt-4o-mini`.

## 2. Workflow and validation rules
1. **Pydantic basics:** `SimpleProduct` with a `Field(min_length=1)` and a custom `@field_validator` (price > 0). I used Pydantic v2 syntax because the template's `@validator` is the old v1 API.
2. **Models.** The input model is `ProductRequest`:

   | Field | Rule |
   |---|---|
   | `id` | int, > 0 |
   | `name` | str, 3–120 characters, stripped and title-cased by a custom validator |
   | `category` | one of `Apparel`, `Accessories`, `Footwear`, `Personal Care` (`Literal`) |
   | `article_type` | str, at least 2 characters |
   | `colour` | str, not blank, title-cased |
   | `price` | float, > 0 and < 10,000 |
   | `additional_info` | optional |

   The output model is `ListingOutput`: `title` (≥ 5 characters), `description` (≥ 20 characters), `features` (a list with ≥ 2 items) and `seo_keywords` (a list with ≥ 3 items).
3. **`load_and_validate(path)`:** catches broken JSON (`JSONDecodeError`) separately from rule violations (`ValidationError`) and returns `(product, errors)`.
4. **`generate_listing(product: ProductRequest) -> ListingOutput`:** only accepts a validated model. ChatGPT's JSON reply is parsed and validated with `ListingOutput`.
5. **`process_batch(path)`:** validates each request, skips invalid ones with a structured error, catches API errors, and returns a summary.
6. **`handle_client_request(payload, model)`:** one entry point that always returns `{"status": "success", ...}` or `{"status": "error", "stage": "validation" | "api" | "output", "errors": [...]}`.

## 3. One run with evidence
**Input:** `data/batch_requests.json`, 5 requests.

**Output:**
```
Total: 5 | OK: 3 | Failed: 2
  OK   1 Puma Men Black Running Shoes
  OK   2 Titan Women Silver Watch
  OK   5 Levi's Men Blue Jeans - Classic Style & Comfort
  FAIL 3 validation ['price: Input should be greater than 0']
  FAIL 4 validation ["category: Input should be 'Apparel', 'Accessories', 'Footwear' or 'Personal Care'"]
```
The two bad requests were stopped **before** any API call. Only 3 calls were made and paid for.

**One failure per rule (Step 2):**
- Missing field gives `article_type -> Field required`.
- Wrong type gives `price -> Input should be a valid number`.
- Invalid values give `category` not allowed **and** `price` greater than 0, so 2 errors are reported at once.

**Request error (Step 6):** `handle_client_request(good, model="gpt-does-not-exist")` returned `{"status": "error", "stage": "api", "errors": [{"field": "api", "error": "NotFoundError"}]}` instead of crashing.

## 4. Final output
A validated end-to-end pipeline. For example, `valid_product.json` produced this checked `ListingOutput`:
- **Title:** "Turtle Check Men Navy Blue Shirt"
- **Features:** 3
- **SEO keywords:** 5

Every request, good or bad, now gets a predictable JSON response that a future FastAPI endpoint could return directly.

## 5. Failure, limitation and open question
- **Version mismatch:** the lab template uses Pydantic v1 (`@validator`, `.dict()`, `.json()`), but v2.14 is installed. These are deprecated, so I used `@field_validator`, `model_dump()` and `model_dump_json()`.
- **Limitation:** `ListingOutput` checks the reply's *shape* (fields, lengths, list sizes), not its *truth*. ChatGPT invented "high-quality, breathable fabric" for the shirt, and validation can't catch made-up claims.
- **Limitation:** the category list is hard-coded to 4 values, so a real client with a new category ("Home") would be rejected until the model is updated.
- **Open question:** should the price be validated with a currency, and should the listing be allowed to mention the price?

## 6. Reusable rule
**Validate at both edges:** check client input before the API call (it's free and fails fast) and check the model's output after (never trust its JSON blindly). Always return one consistent response shape with a `stage` that says where it broke.

## 7. Reflection
- **Why validate first?** Bad data is stopped before it costs an API call or produces garbage listings.
- **Pydantic vs manual checks:** one class replaces dozens of `if` statements, and it reports *every* error at once with the field name.
- **Error messages:** `e.errors()` gives field plus reason, which I turned into client-friendly JSON.
- **Type safety:** type hints (`price: float`) *are* the rules. Pydantic enforces them at runtime and converts where it safely can.
- **API reliability:** the `stage` field (validation, api or output) makes debugging immediate.
