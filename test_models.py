from models import ProductRequest, ProductListing
from pydantic import ValidationError


product = ProductRequest(
    name="Cotton T-shirt",
    price=19.99,
    category="Clothing",
    article_type="T-shirt",
    colour="Blue"
)

print("Valid product:")
print(product.model_dump_json(indent=2))

print("\nTesting invalid product data:")

valid_data = product.model_dump()

missing_field = valid_data.copy()
missing_field.pop("category")

invalid_cases = {
    "Missing category": missing_field,
    "Wrong price type": {**valid_data, "price": "19.99"},
    "Negative price": {**valid_data, "price": -19.99},
    "Empty name": {**valid_data, "name": ""},
    "Numeric name": {**valid_data, "name": "12345"},
    "Unexpected field": {**valid_data, "unknown": "test"}
}

for test_name, data in invalid_cases.items():
    try:
        ProductRequest.model_validate(data)
    except ValidationError as error:
        print(f"PASS: {test_name}")
        print(error.errors()[0]["msg"])
    else:
        raise AssertionError(f"FAIL: {test_name}")
print("\nTesting valid listing output:")

listing_data = {
    "title": "Blue Cotton T-shirt",
    "description": "A comfortable blue cotton T-shirt for everyday wear. " * 20,
    "features": [
        "Cotton fabric",
        "Blue colour",
        "Casual style",
        "Everyday wear",
        "Simple design"
    ],
    "keywords": "cotton, shirt, blue, casual, clothing, fashion, basic, everyday, top, tshirt"
}

listing = ProductListing.model_validate(listing_data)

print("PASS: Valid listing accepted")

print("\nTesting invalid listing output:")

invalid_listings = {
    "Title too long": {**listing_data, "title": "A" * 61},
    "Description too short": {**listing_data, "description": "Blue shirt"},
    "Too few features": {**listing_data, "features": ["Cotton"]},
    "Empty feature": {**listing_data, "features": ["", "Blue", "Cotton", "Casual", "Simple"]},
    "Too few keywords": {**listing_data, "keywords": "blue, cotton"},
    "Empty keyword": {**listing_data, "keywords": listing_data["keywords"] + ","}
}

for test_name, data in invalid_listings.items():
    try:
        ProductListing.model_validate(data)
    except ValidationError as error:
        print(f"PASS: {test_name}")
        print(error.errors()[0]["msg"])
    else:
        raise AssertionError(f"FAIL: {test_name}")


print("\nTesting input field length boundaries:")

field_limits = {
    "name": 100,
    "category": 100,
    "article_type": 100,
    "colour": 50,
    "additional_info": 1000
}

for field, limit in field_limits.items():
    ProductRequest.model_validate(
        {**valid_data, field: "A" * limit}
    )
    print(f"PASS: {field} accepts {limit} characters")

    try:
        ProductRequest.model_validate(
            {**valid_data, field: "A" * (limit + 1)}
        )
    except ValidationError as error:
        assert error.errors()[0]["type"] == "string_too_long"
        assert error.errors()[0]["loc"] == (field,)
        print(f"PASS: {field} rejects {limit + 1} characters")
    else:
        raise AssertionError(f"FAIL: {field} length limit")