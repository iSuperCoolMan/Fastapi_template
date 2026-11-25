from pydantic import BaseModel, Field


class FilterModel(BaseModel):
    use_empty_fields: bool = Field(default=False, exclude=True)
    get_many: bool = Field(default=False, exclude=True)


class UpdateModel(BaseModel):
    use_empty_fields: bool = Field(default=False, exclude=True)