import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from types import SimpleNamespace

from app.runtime.registry import list_models
from app.connectors.ms_digital_network import sign_payload


def test_model_registry_marks_unconfigured_media_nodes():
    settings = SimpleNamespace(
        local_text_model="llama3.2:3b",
        local_text_base_url="http://ollama:11434",
        cloud_text_model="cloud-model",
        cloud_text_base_url="",
        local_image_base_url="",
        local_audio_base_url="",
        video_api_url="",
        ai_providers_json="[]",
    )
    models = list_models(settings)
    assert any(item["id"] == "llama3.2:3b" and item["configured"] for item in models)
    assert any(item["id"] == "nexus-image-local" and not item["configured"] for item in models)
    assert any(item["id"] == "nexus-audio-local" and not item["configured"] for item in models)
    assert any(item["id"] == "nexus-video-local" and not item["configured"] for item in models)


def test_ms_digital_network_signature_is_deterministic():
    payload = {"event": "profile.created", "data": {"user_id": "demo"}}
    headers, body = sign_payload(payload, "test-secret", timestamp=1700000000)
    assert headers["X-MS-Timestamp"] == "1700000000"
    assert headers["X-MS-Signature"].startswith("sha256=")
    assert b"profile.created" in body
