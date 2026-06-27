from app.providers.http_provider import HTTPArchitectureProvider


class OpenAIImageProvider(HTTPArchitectureProvider):
    name = "gpt_image"
    display_name = "GPT Image"

