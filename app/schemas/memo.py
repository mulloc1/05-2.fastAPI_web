from pydantic import BaseModel, ConfigDict, Field, field_validator


class _MemoBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=120)
    body: str = Field(min_length=1)

    @field_validator("title", "body")
    @classmethod
    def not_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("must not be empty")
        return stripped


class MemoCreate(_MemoBase):
    pass


class MemoUpdate(_MemoBase):
    pass
