"""Unified LLM client facade — routes to google-genai, dashscope, or openai based on model provider tag.

Usage:
    from prompt_template.llm_client import generate, AVAILABLE_MODELS

    result = generate(system_prompt="...", user_prompt="...", model="...", temperature=0.7)
"""
import dotenv

dotenv.load_dotenv()

SDK_GOOGLE = "google-genai"
SDK_OPENAI = "openai"
SDK_DASHSCOPE = "dashscope"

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


def get_client(model):
    """Return a configured client for a model's provider.

    The model is looked up in the merged model list to determine the provider,
    then the corresponding provider's client is returned.

    Raises:
        ValueError: If *model* is not found in the merged model list.
    """
    provider = _get_provider(model)
    if not provider:
        raise ValueError(f"Unknown model: {model}. Cannot determine provider.")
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

    The model is looked up in the merged model list to determine the provider,
    then routed to the corresponding provider's ``generate()``.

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
        ValueError: If *model* is not found in the merged model list,
                    or if the required API key is not set.
        RuntimeError: If the API call fails.
    """
    provider = _get_provider(model)
    if not provider:
        raise ValueError(f"Unknown model: {model}. Cannot determine provider.")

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
    if "image" in mid or mid.startswith("wan2.7-image") or mid.startswith("dall-e"):
        return "image"
    if mid.startswith("sora"):
        return "video"
    if mid.startswith(("veo", "wan")) and any(
        x in mid for x in ("t2v", "i2v", "generate")
    ):
        return "video"
    return "text"
