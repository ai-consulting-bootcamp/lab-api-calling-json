# Lab Proof — API Calling with JSON (Lab M1.06)

**Author:** Sajesh Sankaranarayanan
**Date:** 2026-12-03
**Builds on:** Lab M1.05 (product listing generator with the OpenAI vision API)

## 1. Goal and artifacts

**Goal:** Clients send product data as JSON. Validate every request with Pydantic **before** it reaches the OpenAI API, validate the model's listing **after** it comes back, and return the same response shape for every request, success or failure.

**Files in this PR:**

| File | What it is |
|---|---|
| [`json_validation_lab.ipynb`](./json_validation_lab.ipynb) | Notebook: Pydantic basics, models, JSON loading, API integration, batch, handler |
| [`data/valid_product.json`](./data/valid_product.json) | One valid request |
| [`data/invalid_products.json`](./data/invalid_products.json) | One invalid request per rule (see section 2) |
| [`data/malformed.json`](./data/malformed.json) | Broken JSON, to test the file-reading error |
| [`data/batch_requests.json`](./data/batch_requests.json) | Mixed valid and invalid requests for Step 5 |
| [`outputs/batch_results.json`](./outputs/batch_results.json) | Handler responses for the batch run |
| `product_images/` | The images from Lab M1.05 that the requests reference |
| `.gitignore` | Excludes `.env`, so the API key is never committed |

**Setup:** Pydantic 2.14.4 (v2 syntax: `field_validator`, `model_dump`), model `gpt-4o`. The API key is loaded from `.env`.

### Pipeline

```
payload (dict / JSON)
  → json.loads            (malformed JSON → error, nothing else runs)
  → ProductRequest        (input validation → error, NO API call)
  → generate_listing()    (OpenAI vision call, from Lab M1.05)
  → ProductListing        (output validation → error if the model broke the format)
  → {"status", "data", "errors"}   (same shape every time)
```

### Validation rules

**Input: `ProductRequest`**

| Field | Rule | Why |
|---|---|---|
| `name` | required, 1–100 characters, not just spaces | An empty name gives the model nothing to write about |
| `price` | required, `> 0`, `strict=True` (a string like `"12.5"` is rejected) | Pydantic converts strings to numbers by default, and the scenario treats a string price as a client error |
| `category` | required, must be one of the 36 categories in the Lab M1.05 data (custom `field_validator`) | Catches typos such as `Shirtz` |
| `image_path` | required, must be an existing `.jpg`/`.jpeg` inside `product_images/` (custom `field_validator`) | Catches a bad path before paying for an API call, and stops a client from making us send a private file such as `.env` to OpenAI |
| `colour`, `gender`, `usage` | optional (`Optional[str] = None`) | Extra context; the listing works without them |
| extra fields | rejected (`extra="forbid"`) | Catches misspelled field names such as `prise` |

**Output: `ProductListing`**

| Field | Rule |
|---|---|
| `title` | 1–60 characters |
| `description` | 80–200 words; under 150 is accepted with a warning |
| `features` | list of 5–7 strings |
| `keywords` | comma-separated string from the model, stored as a list |

## 2. One run: input and evidence

### Step 1: Checkpoint: Verify that Pydantic is installed and basic validation works.

```
Pydantic version: 2.14.4
Valid: Widget - $10.99
{'name': 'Widget', 'price': 10.99, 'quantity': 5}
Validation error (expected):
1 validation error for SimpleProduct
price
  Value error, Price must be positive [type=value_error, input_value=-10.99, input_type=float]
    For further information visit https://errors.pydantic.dev/2.14/v/value_error
Accepted: 12.5 float
```

The last line shows that Pydantic turns the text `"12.5"` into a number by default. Step 2 blocks this with `strict=True`.

### Step 2: Checkpoint: Verify that:
* Valid data passes validation
* Invalid data raises appropriate errors
* Required fields are enforced
* Custom validators work correctly

**Valid data passes** (with all fields, then with only the required fields):

```
{'name': 'Turtle Check Men Navy Blue Shirt', 'price': 29.99, 'category': 'Shirts', 'image_path': 'product_images/product_00001.jpg', 'colour': 'Navy Blue', 'gender': 'Men', 'usage': 'Casual'}
{'name': 'Turtle Check Men Navy Blue Shirt', 'price': 29.99, 'category': 'Shirts', 'image_path': 'product_images/product_00001.jpg', 'colour': None, 'gender': None, 'usage': None}
```

**Invalid data is rejected** (test, field, error type, message):

```
missing name           name        missing            Field required
missing price          price       missing            Field required
missing category       category    missing            Field required
missing image_path     image_path  missing            Field required
blank name             name        string_too_short   String should have at least 1 character
name over 100 chars    name        string_too_long    String should have at most 100 characters
price as text          price       float_type         Input should be a valid number
negative price         price       greater_than       Input should be greater than 0
unknown category       category    value_error        Value error, Unknown category: 'Shirtz'
image not found        image_path  value_error        Value error, Image not found: product_images/nope.jpg
image outside folder   image_path  value_error        Value error, Image must be inside product_images/
image wrong file type  image_path  value_error        Value error, Image must be a .jpg or .jpeg file
extra field (typo)     prise       extra_forbidden    Extra inputs are not permitted
```

### Step 3: Checkpoint: Verify that validation works for valid and invalid JSON.

`load_and_validate(path)` was run on four paths. A bad request did not stop the ones after it.

```
data/valid_product.json
  1. ok     Turtle Check Men Navy Blue Shirt

data/invalid_products.json
  1. error  name: missing: Field required
  2. error  price: float_type: Input should be a valid number
  3. error  price: greater_than: Input should be greater than 0
  4. error  name: string_too_short: String should have at least 1 character
  5. error  name: string_too_long: String should have at most 100 characters
  6. error  category: value_error: Value error, Unknown category: 'Shirtz'
  7. error  image_path: value_error: Value error, Image not found: product_images/nope.jpg
  8. error  image_path: value_error: Value error, Image must be inside product_images/
  9. error  image_path: value_error: Value error, Image must be a .jpg or .jpeg file
  10. error  prise: extra_forbidden: Extra inputs are not permitted

data/malformed.json
  1. error  file: json_invalid: Not valid JSON: Expecting property name enclosed in double quotes: line 1 column 19 (char 18)

data/does_not_exist.json
  1. error  file: file_unreadable: Cannot read file: [Errno 2] No such file or directory: 'data/does_not_exist.json'
```

### Step 4: Checkpoint: Verify that:
* Invalid data is rejected before API calls
* Valid data is processed successfully
* Errors are handled gracefully

**Invalid data is rejected before API calls.** The notebook counts every API call:

```
Bad requests: 10 | Rejected: 10 | API calls: 0
```

**Valid data is processed successfully** (one real call to `gpt-4o`):

```
{
  "status": "ok",
  "data": {
    "listing": {
      "title": "Stylish Navy Blue Checkered Men's Casual Shirt",
      "description": "Elevate your casual wardrobe with the Turtle Check Men Navy Blue Shirt, the perfect blend of style and comfort. Crafted with premium-quality fabric, this shirt features a striking navy blue check pattern that adds a touch of elegance to your everyday look. The shirt's tailored fit and soft material ensure you stay comfortable all day, whether you're heading to a relaxed afternoon outing or a laid-back evening event. Designed specifically for the modern man, this versatile piece pairs seamlessly with jeans or chinos, making it a must-have addition to your collection. Easy to care for and wear, the Turtle Check shirt will quickly become a favorite staple in your fashion arsenal.",
      "features": [
        "Striking navy blue check pattern",
        "Premium-quality fabric for ultimate comfort",
        "Perfect for casual wear, versatile styling",
        "Tailored fit for a modern look",
        "Soft and breathable material",
        "Easy to care for and maintain",
        "Ideal for pairing with jeans or chinos"
      ],
      "keywords": [
        "Navy Blue Shirt",
        "Men's Casual Shirt",
        "Checkered Shirt",
        "Stylish Men's Shirt",
        "Turtle Check Shirt",
        "Comfortable Men's Shirt",
        "Casual Fashion",
        "Modern Men's Clothing",
        "Men's Tailored Shirt",
        "Casual Outfit",
        "Men's Style",
        "Fashionable Shirt",
        "Easy-care Shirt",
        "Men's Wardrobe",
        "Essential Shirt"
      ]
    },
    "warnings": [
      "Description has 111 words, 150-200 were requested"
    ],
    "attempts": 1,
    "tokens": 790
  },
  "errors": []
}
API calls: 1
```

**Errors are handled.** The broken listing and the non-JSON reply are fake replies. The invalid key was a real call.

```
Broken listing:
   {'field': 'output.title', 'type': 'string_too_long', 'message': 'String should have at most 60 characters'}
   {'field': 'output.description', 'type': 'value_error', 'message': 'Value error, Description has 2 words, expected 80-200'}
   {'field': 'output.features', 'type': 'too_short', 'message': 'List should have at least 5 items after validation, not 1'}
Reply is not JSON:
   [{'field': 'output', 'type': 'json_invalid', 'message': 'Expecting value: line 1 column 1 (char 0)'}]
Invalid API key (real call):
   [{'field': 'api', 'type': 'AuthenticationError', 'message': 'The OpenAI call failed'}]
```

### Step 5: Checkpoint: Verify that your batch run handles mixed valid/invalid requests without stopping the full pipeline.

`data/batch_requests.json` has 5 good and 5 bad requests. Each bad one breaks a different rule.

```
[ 1/10] ok     Peter England Men Party Blue Jeans     Description has 102 words, 150-200 were requested
[ 2/10] ok     Titan Women Silver Watch               Description has 97 words, 150-200 were requested
[ 3/10] ok     Puma Men Grey T-shirt                  Description has 114 words, 150-200 were requested
[ 4/10] ok     Fabindia Men Striped Green Shirt       Description has 115 words, 150-200 were requested
[ 5/10] ok     Murcia Women Blue Handbag              Description has 110 words, 150-200 were requested
[ 6/10] error  Skagen Men Black Watch                 price: missing
[ 7/10] error  Puma Men Pack of 3 Socks               price: float_type
[ 8/10] error  Fossil Women Black Huarache Weave Belt price: greater_than
[ 9/10] error  Fila Men Cush Flex Black Slippers      category: value_error
[10/10] error  (not an object)                        request: model_type

requests: 10 | succeeded: 5 | rejected_at_input: 5 | rejected_at_output: 0 | api_errors: 0 | api_calls: 5 | seconds: 15.2
Saved and reloaded 10 responses from outputs/batch_results.json
```

### Step 6: Checkpoint: Verify the handler returns predictable JSON for both valid and invalid payloads.

`handle_client_request(payload)` was called with 4 payloads: 1 valid and 3 invalid. The valid response is shown in full under "Valid input, processed end to end" below. The invalid ones:

```
--- missing name
{
  "status": "error",
  "data": null,
  "errors": [
    {
      "field": "name",
      "type": "missing",
      "message": "Field required"
    }
  ]
}
--- price as text
{
  "status": "error",
  "data": null,
  "errors": [
    {
      "field": "price",
      "type": "float_type",
      "message": "Input should be a valid number"
    }
  ]
}
--- not an object
{
  "status": "error",
  "data": null,
  "errors": [
    {
      "field": "request",
      "type": "model_type",
      "message": "Input should be a valid dictionary or instance of ProductRequest"
    }
  ]
}

API calls: 1
Same keys every time: True
```

### Invalid input, rejected before any API call

Each rule is tested once (Tip 2: one failure per rule):

| Test | Payload change | Pydantic error | API called? |
|---|---|---|---|
| Missing field | no `name` | `missing`: Field required | No |
| Wrong type | `"price": "29.99"` | `float_type`: Input should be a valid number | No |
| Invalid value | `"price": -5` | `greater_than`: Input should be greater than 0 | No |
| Custom rule | `image_path` to a file that doesn't exist | `value_error`: Image not found | No |
| Malformed JSON | `{"name": "Shirt", }` | `JSONDecodeError`, reported as `json_invalid` | No |

### Valid input, processed end to end

**Request (`data/valid_product.json`):**

```json
{
  "name": "Turtle Check Men Navy Blue Shirt",
  "price": 29.99,
  "category": "Shirts",
  "image_path": "product_images/product_00001.jpg",
  "colour": "Navy Blue",
  "gender": "Men",
  "usage": "Casual"
}
```

**Handler response:**

```json
{
  "status": "ok",
  "data": {
    "listing": {
      "title": "Stylish Turtle Check Navy Blue Men's Shirt",
      "description": "Elevate your casual wardrobe with the Turtle Check Men Navy Blue Shirt, a perfect blend of style and comfort. Crafted from lightweight, breathable fabric, this shirt promises to keep you cool and at ease all day long. The timeless navy blue color, accentuated by a modern check pattern, makes it versatile enough to transition effortlessly from day to night. Designed for the modern man, its tailored fit complements any body type, while the soft collar and sleek button-down design add an extra touch of sophistication. Perfect for brunch with friends or casual Fridays at work, this shirt pairs seamlessly with jeans or chinos. Experience unmatched quality and fashion-forward design with the Turtle Check Navy Blue Men's Shirt and redefine your casual looks with ease.",
      "features": [
        "Classic navy blue check pattern",
        "Lightweight and breathable fabric",
        "Tailored fit for a modern silhouette",
        "Soft, stylish collar design",
        "Versatile for day-to-night wear",
        "Easy-to-style with both jeans and chinos",
        "Durable stitching for lasting wear"
      ],
      "keywords": [
        "men's shirt",
        "navy blue shirt",
        "casual men's shirt",
        "check pattern shirt",
        "Turtle Check shirt",
        "fashion men's clothing",
        "stylish men's shirt",
        "summer men's shirt",
        "button-down shirt",
        "breathable fabric shirt",
        "comfortable men's clothing",
        "versatile men's shirt",
        "men's casual wear"
      ]
    },
    "warnings": [
      "Description has 124 words, 150-200 were requested"
    ],
    "attempts": 1,
    "tokens": 798
  },
  "errors": []
}
```

## 3. Final output (batch run, Step 5)

```
requests: 10 | succeeded: 5 | rejected_at_input: 5 | rejected_at_output: 0 | api_errors: 0 | api_calls: 5 | seconds: 15.2
```

**Example rejected request from `outputs/batch_results.json`:**

```json
{
  "request": 7,
  "status": "error",
  "data": null,
  "errors": [
    {
      "field": "price",
      "type": "float_type",
      "message": "Input should be a valid number"
    }
  ]
}
```

A success has the same keys: `request`, `status`, `data` and `errors`. In a success, `errors` is `[]`; in an error, `data` is `null`.

The batch ran the whole file without stopping: **yes**. All 10 requests were processed, and the 5 bad ones made no API calls.

## 4. Failure or limitation

**Validating the output catches the model breaking its own format.** Here is what happened with the description length:

- In Lab M1.05 the description came back shorter than the 150–200 words requested. In this lab it happened again: all 7 real descriptions had 97–124 words. With a strict 150–200 rule, `ProductListing` would have rejected **7 of 7**.
- What I chose: accept 80–200 words, and add a warning under 150. Rejecting every listing would make the service useless, but the client should still know the text is short. Other broken rules (title too long, wrong number of features) get one retry, then an error.
- **The checks test the format, not the truth.** The model called the Lab M1.05 shirt "soft" and "easy to care for". The tiny image can't show that, and the request didn't say it. Pydantic can't catch this.

**Also note:** the template uses Pydantic v1 syntax (`@validator`, `.dict()`, `Config.extra`). It still runs on Pydantic v2 but prints deprecation warnings, so I used the v2 equivalents.

## 5. Reusable rule for my next lab

**Validate at both edges.** Check what comes *in* before spending an API call, and check what comes *out* before trusting it. The model is an untrusted source too.

`TODO (optional): replace this with your own rule if a different lesson stood out`
