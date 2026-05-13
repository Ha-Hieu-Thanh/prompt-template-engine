"""DashScope native SDK client wrapper for prompt-template.

Provides:
- get_client(): Validates the API key is configured
- AVAILABLE_MODELS: List of supported DashScope models (text + image)
- generate(): Generate content using text or image models

Text models (qwen-max, qwen-plus, etc.) use dashscope.Generation.call().
Image models (qwen-image-2.0, qwen-image-2.0-pro) use
dashscope.MultiModalConversation.call() because the visual-generation
endpoint uses a messages-based chat format rather than the simpler
ImageSynthesis prompt API.
"""

import os
import time
from http import HTTPStatus

import dashscope
import dotenv
from dashscope import Generation, MultiModalConversation

from prompt_template.logger import get_api_logger

dotenv.load_dotenv()

AVAILABLE_MODELS = [
    # Latest generation
    {"id": "qwen3.6-plus",  "label": "Qwen 3.6 Plus — latest generation flagship"},
    {"id": "qwen3.6-flash", "label": "Qwen 3.6 Flash — latest, fast & efficient"},
    # Stable generation
    {"id": "qwen-max",      "label": "Qwen Max — most capable stable model"},
    {"id": "qwen-plus",     "label": "Qwen Plus — balanced quality and speed"},
    {"id": "qwen-flash",    "label": "Qwen Flash — fast, cost-efficient"},
    {"id": "qwen-turbo",    "label": "Qwen Turbo — fastest inference"},
    {"id": "qwq-plus",      "label": "QWQ Plus — reasoning model"},
    # Image generation models
    {"id": "qwen-image-2.0",     "label": "Qwen Image 2.0 — text-to-image generation"},
    {"id": "qwen-image-2.0-pro", "label": "Qwen Image 2.0 Pro — enhanced quality"},
]

_IMAGE_MODELS = frozenset({"qwen-image-2.0", "qwen-image-2.0-pro"})


def get_client():
    """Configure the DashScope global API key.

    Reads API_KEY from environment (via python-dotenv).
    DashScope authenticates with the same sk-... key used for the
    OpenAI-compatible endpoint.

    Returns:
        str: "dashscope" sentinel value.

    Raises:
        ValueError: If API_KEY is not set.
    """
    api_key = os.getenv("API_KEY")
    if not api_key:
        raise ValueError(
            "API_KEY not found. Create a .env file with:\n"
            "API_KEY=your_api_key_here\n\n"
            "Set SDK=dashscope in .env to use the DashScope native SDK."
        )
    dashscope.api_key = api_key
    base_url = os.getenv("BASE_URL")
    if base_url:
        dashscope.base_http_api_url = base_url.rstrip("/")
    return "dashscope"


def _build_user_content(user_prompt, files=None):
    """Embed file contents directly into the user prompt string.

    DashScope Generation.call() uses a simple string content field,
    so files are inlined as text rather than sent via content parts.

    Args:
        user_prompt: The original user message text.
        files: Optional list of file paths (strings or Path objects).

    Returns:
        str: User prompt with file contents appended.
    """
    if not files:
        return user_prompt

    parts = [user_prompt]
    for file_path in files:
        file_path = str(file_path)
        try:
            with open(file_path, "rb") as f:
                raw = f.read()
            text = raw.decode("utf-8")
            parts.append(
                f"\n\n[Attached file: {os.path.basename(file_path)}]\n"
                f"```\n{text}\n```"
            )
        except UnicodeDecodeError:
            parts.append(
                f"\n\n[Attached file: {os.path.basename(file_path)}"
                f" (binary, could not embed as text)]"
            )

    return "\n".join(parts)


def _parse_text_response(response):
    """Extract text from a DashScope Generation.call() response.

    Args:
        response: DashScope Generation response object.

    Returns:
        str: Extracted text, or an error/diagnostic message.
    """
    try:
        choices = response.output.choices
        if not choices:
            return "[Model returned no choices]"

        choice = choices[0]
        content = getattr(choice, "message", None)
        if content is None:
            return "[Model returned a response without message content]"

        text = getattr(content, "content", None)
        if text is None:
            return "[Model returned null content]"

        finish_reason = getattr(choice, "finish_reason", None)
        if finish_reason == "length":
            text += "\n\n[Response truncated due to token limit]"

        return str(text) if text is not None else ""

    except (AttributeError, IndexError, TypeError) as e:
        return f"[Failed to parse text response: {e}]"


def _parse_image_response(response):
    """Extract image URL from a DashScope MultiModalConversation response.

    Args:
        response: DashScope MultiModalConversation response object.

    Returns:
        tuple: (display_text, response_type, response_data)
            - display_text: Human-readable message
            - response_type: "image"
            - response_data: Image URL string
    """
    try:
        output = response.output
        if isinstance(output, dict):
            choices = output.get("choices", [])
        else:
            choices = getattr(output, "choices", [])

        if not choices:
            return "[Image model returned no choices]", "text", ""

        choice = choices[0]
        if isinstance(choice, dict):
            msg = choice.get("message", {})
            content_list = msg.get("content", [])
        else:
            msg = getattr(choice, "message", None)
            if msg is None:
                return "[Image model response missing message]", "text", ""
            content_list = (
                msg.get("content", [])
                if isinstance(msg, dict)
                else getattr(msg, "content", [])
            )

        if not isinstance(content_list, list):
            content_list = [content_list]

        for item in content_list:
            if isinstance(item, dict):
                if "image" in item:
                    img_url = item["image"]
                    if img_url:
                        display = f"[Generated image: {img_url[:80]}...]"
                        return display, "image", img_url
                if "text" in item and item["text"]:
                    return item["text"], "text", ""

        return str(content_list), "text", ""

    except (AttributeError, KeyError, TypeError, IndexError) as e:
        return f"[Failed to parse image response: {e}]", "text", ""


def generate(system_prompt, user_prompt, model, temperature, files=None):
    """Generate content using the DashScope native SDK.

    Routes to Generation.call() for text models and
    MultiModalConversation.call() for image generation models.

    Args:
        system_prompt: System-level instruction for the model.
        user_prompt: User message text.
        model: Model ID string (from AVAILABLE_MODELS).
        temperature: Sampling temperature (0.0-2.0).
        files: Optional list of file paths (strings or Path objects).

    Returns:
        dict with keys:
            - text: Generated response text (or display message).
            - type: Response content type ("text" or "image").
            - response_data: Image URL if type is "image", else "".
            - candidates: Raw response output from the API.

    Raises:
        ValueError: If API_KEY is not set.
        RuntimeError: If the API call fails.
    """
    get_client()

    log = get_api_logger()
    file_count = len(files) if files else 0
    log.info(
        "DashScope generate() | model=%s | temp=%s | prompt_len=%s | files=%s",
        model, temperature, len(user_prompt), file_count,
    )

    is_image = model in _IMAGE_MODELS
    t0 = time.time()

    try:
        if is_image:
            # Image APIs don't support a system role; merge into user message
            combined = (
                f"{system_prompt}\n\n---\n\n{user_prompt}"
                if system_prompt
                else user_prompt
            )
            messages = [
                {
                    "role": "user",
                    "content": [{"text": combined}],
                }
            ]
            response = MultiModalConversation.call(
                api_key=os.getenv("API_KEY"),
                model=model,
                messages=messages,
            )
        else:
            user_content = _build_user_content(user_prompt, files)
            messages = [
                {
                    "role": "system",
                    "content": system_prompt or "You are a helpful assistant.",
                },
                {
                    "role": "user",
                    "content": user_content,
                },
            ]
            response = Generation.call(
                model=model,
                messages=messages,
                result_format="message",
                temperature=temperature,
            )
    except Exception as e:
        elapsed = time.time() - t0
        log.error(
            "DashScope generate() FAILED | model=%s | elapsed=%.2fs | error=%s",
            model, elapsed, e,
        )
        raise RuntimeError(f"DashScope API call failed: {e}") from e

    elapsed = time.time() - t0

    response_text = ""
    response_type = "text"
    response_data = ""
    log.info(f"Response = {response}")
    if response.status_code != HTTPStatus.OK:
        error_msg = (
            getattr(response, "message", None)
            or getattr(response, "code", "Unknown error")
        )
        response_text = f"[DashScope API error: {error_msg}]"
        log.error(
            "DashScope API error | model=%s | status=%s | message=%s",
            model, response.status_code, error_msg,
        )
    else:
        if is_image:
            response_text, response_type, response_data = _parse_image_response(response)
        else:
            response_text = _parse_text_response(response)

    log.info(
        "DashScope generate() OK | model=%s | elapsed=%.2fs | "
        "response_len=%s | type=%s",
        model, elapsed, len(response_text), response_type,
    )
    log.debug("DashScope full response:\n%s", response_text)

    return {
        "text": response_text,
        "type": response_type,
        "response_data": response_data,
        "candidates": getattr(response, "output", {}),
    }
