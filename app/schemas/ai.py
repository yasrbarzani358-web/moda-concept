from pydantic import BaseModel, Field


class ProviderRequest(BaseModel):
    project_id: int | None = None
    idea: str
    prompt: str | None = None
    style: str | None = None
    references: list[str] = Field(default_factory=list)
    diagram_types: list[str] = Field(default_factory=list)


class ProviderResult(BaseModel):
    provider: str
    output_type: str
    title: str
    content: str | None = None
    asset_url: str | None = None
    payload: dict = Field(default_factory=dict)

