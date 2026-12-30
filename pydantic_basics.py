from pydantic import BaseModel, Field, ValidationError


class SimpleProduct(BaseModel):
    name: str = Field(min_length=1)
    price: float = Field(gt=0, strict=True)
    quantity: int = Field(default=1, gt=0, strict=True)

product = SimpleProduct(
    name="Surgical scissors",
    price=29.99,
    quantity=5
)

print(product.model_dump_json(indent=2))



print("\nTesting invalid product data:")

try:
    invalid_product = SimpleProduct(
        name="Surgical scissors",
        price=-29.99,
        quantity=5
    )

except ValidationError as error:
    print("Validation failed as expected.")
    print(error)