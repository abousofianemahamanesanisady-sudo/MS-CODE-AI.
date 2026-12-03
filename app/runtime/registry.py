from __future__ import annotations

from dataclasses import asdict, dataclass

from .providers import configured_providers


@dataclass(frozen=True)
class ModelCard:
    id: str
    modality: str
    runtime: str
    description: str
    configured: bool


def list_models(settings) -> list[dict]:
    """Return only models backed by a configured runtime or provider."""
    cards = [
        ModelCard(
            settings.local_text_model, "text", "ollama-edge",
            "Modèle exécuté sur le nœud Ollama configuré.", bool(settings.local_text_base_url)
        ),
        ModelCard(
            settings.cloud_text_model, "text", "self-hosted-cloud",
            "Modèle servi par le nœud cloud auto-hébergé.", bool(settings.cloud_text_base_url)
        ),
        ModelCard(
            "nexus-image-local", "image", "self-hosted-image-node",
            "Génération via un nœud de diffusion auto-hébergé.", bool(settings.local_image_base_url)
        ),
        ModelCard(
            "nexus-audio-local", "audio", "self-hosted-audio-node",
            "Synthèse audio via un nœud auto-hébergé.", bool(settings.local_audio_base_url)
        ),
        ModelCard(
            "nexus-video-local", "video", "self-hosted-video-node",
            "Génération vidéo via un worker auto-hébergé.", bool(settings.video_api_url)
        ),
    ]
    result = [asdict(card) for card in cards]
    for provider in configured_providers(settings):
        for model in provider["models"]:
            result.append(asdict(ModelCard(
                provider["id"] + "/" + model,
                "text",
                "api-compatible:" + provider["id"],
                "Modèle distant compatible avec l'API de chat OpenAI.",
                True
            )))
    return result
