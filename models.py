from pydantic import BaseModel, Field, ConfigDict, field_validator


class ProductRequest(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        str_strip_whitespace=True,
        allow_inf_nan=False
    )

    name: str = Field(min_length=1, max_length=100)
    price: float = Field(gt=0)
    category: str = Field(min_length=1, max_length=100)
    article_type: str = Field(min_length=1, max_length=100)
    colour: str = Field(min_length=1, max_length=50)
    additional_info: str | None = Field(
        default=None,
        max_length=1000
    )
    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        if not any(char.isalpha() for char in value):
            raise ValueError("Product name must contain letters")
        return value

class ProductListing(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        str_strip_whitespace=True
    )

    title: str = Field(min_length=1, max_length=60)
    description: str = Field(min_length=1)
    features: list[str] = Field(min_length=5, max_length=7)
    keywords: str = Field(min_length=1)

    @field_validator("description")
    @classmethod
    def validate_description(cls, value):
        word_count = len(value.split())

        if not 150 <= word_count <= 200:
            raise ValueError(
                "Description must contain 150-200 words"
            )

        return value

    @field_validator("features")
    @classmethod
    def validate_features(cls, value):
        if any(not feature.strip() for feature in value):
            raise ValueError("Features must not be empty")

        return value

    @field_validator("keywords")
    @classmethod
    def validate_keywords(cls, value):
        keywords = [word.strip() for word in value.split(",")]

        if not 10 <= len(keywords) <= 15:
            raise ValueError("Provide 10-15 SEO keywords")

        if any(not word for word in keywords):
            raise ValueError("Keywords must not be empty")

        return value