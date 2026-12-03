import pytest

from app.runtime.providers import parse_ai_providers


def test_parse_multiple_api_compatible_providers():
    providers = parse_ai_providers(
        '[{"id":"groq","base_url":"https://api.example.com/openai/v1",'
        '"api_key":"secret","models":["model-a","model-b"]},'
        '{"id":"openrouter","base_url":"https://router.example.com/api/v1",'
        '"api_key":"secret-2","models":["model-c"]}]'
    )
    assert [item["id"] for item in providers] == ["groq", "openrouter"]
    assert providers[0]["models"] == ["model-a", "model-b"]


@pytest.mark.parametrize("raw", [
    "not-json",
    "{}",
    '[{"id":"Invalid","base_url":"https://api.example.com","models":["x"]}]',
    '[{"id":"test","base_url":"http://api.example.com","models":["x"]}]',
    '[{"id":"test","base_url":"https://api.example.com","models":[]}]',
    '[{"id":"test","base_url":"https://api.example.com","models":["x"]},'
    '{"id":"test","base_url":"https://api2.example.com","models":["y"]}]',
])
def test_reject_invalid_provider_configuration(raw):
    with pytest.raises(ValueError):
        parse_ai_providers(raw)
