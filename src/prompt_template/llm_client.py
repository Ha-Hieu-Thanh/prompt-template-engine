"""Unified LLM client facade — routes to google-genai, dashscope, or openai based on model provider tag.

Usage:
    from prompt_template.llm_client import generate, AVAILABLE_MODELS

    result = generate(system_prompt="...", user_prompt="...", model="...", temperature=0.7)
"""
import os

import dotenv

dotenv.load_dotenv()

SDK_GOOGLE = "google-genai"
SDK_OPENAI = "openai"
SDK_DASHSCOPE = "dashscope"

_VALID_SDKS = {SDK_GOOGLE, SDK_OPENAI, SDK_DASHSCOPE}

# ── Merged model list from all providers ──────────────────────────────────
from prompt_template.gemini_client import AVAILABLE_MODELS as _GEMINI_MODELS
from prompt_template.dashscope_client import AVAILABLE_MODELS as _DASHSCOPE_MODELS
from prompt_template.openai_client import AVAILABLE_MODELS as _OPENAI_MODELS


def _tag_models(models, provider):
    return [{**m, "provider": provider} for m in models]


AVAILABLE_MODELS = (
    _tag_models(_GEMINI_MODELS, SDK_GOOGLE)
    + _tag_models(_DASHSCOPE_MODELS, SDK_DASHSCOPE)
    + _tag_models(_OPENAI_MODELS, SDK_OPENAI)
)


def _get_provider(model_id):
    """Look up the provider tag for a model ID from the merged model list."""
    for m in AVAILABLE_MODELS:
        if m["id"] == model_id:
            return m.get("provider")
    return None


def _resolve_sdk():
    sdk = os.getenv("SDK", SDK_GOOGLE).strip().lower()
    if sdk not in _VALID_SDKS:
        raise ValueError(
            f"Invalid SDK '{sdk}' in .env. Must be one of: {', '.join(sorted(_VALID_SDKS))}"
        )
    return sdk


def get_client(model=None):
    """Return a configured client for the active SDK or a specific model's provider.

    If *model* is given and found in the merged list, the provider's client is returned.
    Otherwise falls back to the ``SDK`` env var (backward compat).
    """
    provider = _get_provider(model) if model else None
    if not provider:
        provider = _resolve_sdk()
    if provider == SDK_OPENAI:
        from prompt_template.openai_client import get_client as _get_client

        return _get_client()
    if provider == SDK_DASHSCOPE:
        from prompt_template.dashscope_client import get_client as _get_client

        return _get_client()
    from prompt_template.gemini_client import get_client as _get_client

    return _get_client()


def generate(
    system_prompt,
    user_prompt,
    model,
    temperature,
    files=None,
    size="1280*720",
    duration=5,
    **kwargs,
):
    """Generate content using the appropriate provider based on the model.

    Args, return value, and exceptions match the individual client modules.

        size: Output video size (width*height). Only used for video models.
              Defaults to "1280*720".
        duration: Video duration in seconds. Only used for video models.
                  Defaults to 5.
        **kwargs: Additional arguments forwarded to the provider's generate()
                  (e.g. voice, language for TTS models).

    Returns:
        dict with keys: text, type, response_data, candidates.

    Raises:
        ValueError: If the required API key is not set.
        RuntimeError: If the API call fails.
    """
    provider = _get_provider(model)
    if not provider:
        provider = _resolve_sdk()

    if provider == SDK_OPENAI:
        from prompt_template.openai_client import generate as _generate

        return _generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            model=model,
            temperature=temperature,
            files=files,
            size=size,
            duration=duration,
            **kwargs,
        )
    if provider == SDK_DASHSCOPE:
        from prompt_template.dashscope_client import generate as _generate

        return _generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            model=model,
            temperature=temperature,
            files=files,
            size=size,
            duration=duration,
            **kwargs,
        )
    from prompt_template.gemini_client import generate as _generate

    return _generate(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        model=model,
        temperature=temperature,
        files=files,
        size=size,
        duration=duration,
        **kwargs,
    )


def get_output_type(model_id):
    """Detect the output content type (text/audio/image/video) from a model ID."""
    mid = model_id.lower()
    if "tts" in mid:
        return "audio"
    if "image" in mid or mid.startswith("wan2.7-image"):
        return "image"
    if mid.startswith(("veo", "wan")) and any(
        x in mid for x in ("t2v", "i2v", "generate")
    ):
        return "video"
    return "text"
