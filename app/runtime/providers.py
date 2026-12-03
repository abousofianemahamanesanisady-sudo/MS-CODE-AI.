from __future__ import annotations

import json
import re
from urllib.parse import urlparse

import httpx
from fastapi import HTTPException

PROVIDER_ID = re.compile(r"^[a-z][a-z0-9_-]{0,31}$")


def parse_ai_providers(raw: str) -> list[dict]:
    try:
        entries = json.loads(raw or "[]")
    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError("AI_PROVIDERS_JSON doit être un tableau JSON valide.") from exc

    if not isinstance(entries, list) or len(entries) > 20:
        raise ValueError("AI_PROVIDERS_JSON doit contenir au maximum 20 fournisseurs.")

    providers = []
    seen = set()
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("Chaque fournisseur doit être un objet JSON.")
        provider_id = entry.get("id")
        base_url = entry.get("base_url")
        api_key = entry.get("api_key", "")
        models = entry.get("models", [])

        if not isinstance(provider_id, str) or not PROVIDER_ID.fullmatch(provider_id):
            raise ValueError("Chaque fournisseur doit avoir un id minuscule valide.")
        if provider_id in seen:
            raise ValueError("Les identifiants de fournisseurs doivent être uniques.")
        if not isinstance(base_url, str):
            raise ValueError("Chaque fournisseur doit avoir une base_url HTTPS.")
        parsed = urlparse(base_url)
        if parsed.scheme != "https" or not parsed.netloc or parsed.username or parsed.password:
            raise ValueError("Les fournisseurs distants doivent utiliser une URL HTTPS valide.")
        if parsed.query or parsed.fragment:
            raise ValueError("La base_url ne doit pas contenir de paramètres ni de fragment.")
        if not isinstance(api_key, str) or len(api_key) > 4096:
            raise ValueError("La clé API d'un fournisseur est invalide.")
        if not isinstance(models, list) or not models or len(models) > 100:
            raise ValueError("Chaque fournisseur doit déclarer entre 1 et 100 modèles.")
        if any(not isinstance(model, str) or not model.strip() or len(model) > 180 for model in models):
            raise ValueError("Identifiant de modèle invalide.")
        if len(set(models)) != len(models):
            raise ValueError("Les modèles d'un fournisseur ne doivent pas être dupliqués.")

        seen.add(provider_id)
        providers.append({
            "id": provider_id,
            "base_url": base_url.rstrip("/"),
            "api_key": api_key,
            "models": models
        })
    return providers


def configured_providers(settings) -> list[dict]:
    try:
        return parse_ai_providers(settings.ai_providers_json)
    except ValueError as exc:
        raise HTTPException(500, str(exc)) from exc


async def route_compatible_chat(payload: dict, settings):
    requested_model = payload.get("model", "default")
    if not isinstance(requested_model, str) or "/" not in requested_model:
        return None

    provider_id, model_id = requested_model.split("/", 1)
    provider = next((p for p in configured_providers(settings) if p["id"] == provider_id), None)
    if provider is None:
        return None
    if model_id not in provider["models"]:
        raise HTTPException(400, "Ce modèle n'est pas déclaré pour ce fournisseur.")

    body = dict(payload)
    body["model"] = model_id
    headers = {"Content-Type": "application/json"}
    if provider["api_key"]:
        headers["Authorization"] = f"Bearer {provider['api_key']}"

    try:
        async with httpx.AsyncClient(timeout=settings.ai_timeout_seconds) as client:
            response = await client.post(
                provider["base_url"] + "/chat/completions",
                headers=headers,
                json=body
            )
            response.raise_for_status()
            result = response.json()
    except httpx.HTTPStatusError as exc:
        raise HTTPException(502, f"Le fournisseur {provider_id} a répondu avec le statut {exc.response.status_code}.") from exc
    except httpx.RequestError as exc:
        raise HTTPException(503, f"Le fournisseur {provider_id} est inaccessible.") from exc
    except ValueError as exc:
        raise HTTPException(502, f"Le fournisseur {provider_id} a renvoyé une réponse JSON invalide.") from exc

    if not isinstance(result, dict):
        raise HTTPException(502, f"Le fournisseur {provider_id} a renvoyé une réponse inattendue.")
    result["runtime"] = "api-compatible:" + provider_id
    return result
