"""Gemini API client wrapper for prompt-template.

Provides:
- get_client(): Returns a configured genai.Client
- AVAILABLE_MODELS: List of supported Gemini models
- generate(): Generate content with text, image, and file inputs
"""
import mimetypes
import os
import sys
from pathlib import Path

import dotenv
from PIL import Image
from google import genai
from google.genai import types

dotenv.load_dotenv()

AVAILABLE_MODELS = [
    # Stable production models
    {"id": "gemini-2.5-pro",       "label": "Gemini 2.5 Pro — most advanced, complex reasoning (Stable)"},
    {"id": "gemini-2.5-flash",     "label": "Gemini 2.5 Flash — best price-performance (Stable)"},
    {"id": "gemini-2.5-flash-lite","label": "Gemini 2.5 Flash-Lite — fastest, cheapest (Stable)"},
    {"id": "gemini-3.1-flash-lite","label": "Gemini 3.1 Flash-Lite — next-gen budget (Stable)"},
    # Preview models
    {"id": "gemini-3.1-pro-preview","label": "Gemini 3.1 Pro Preview — next-gen advanced reasoning"},
    {"id": "gemini-3-flash-preview","label": "Gemini 3 Flash Preview — next-gen frontier performance"},
]


def get_client():
    """Create and return a Gemini API client.

    Reads GEMINI_API_KEY from environment (via python-dotenv).

    Returns:
        genai.Client: Configured Gemini client.

    Raises:
        ValueError: If GEMINI_API_KEY is not set.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY not found. Create a .env file with:\n"
            "GEMINI_API_KEY=your_api_key_here\n"
            "Get a key at: https://aistudio.google.com/apikey"
        )
    return genai.Client(api_key=api_key)


def generate(system_prompt, user_prompt, model, temperature, files=None):
    """Generate content using the Gemini API.

    Supports text prompts, image uploads (via PIL), and arbitrary file types
    (via bytes with MIME type detection).

    Args:
        system_prompt: System-level instruction for the model.
        user_prompt: User message text.
        model: Model ID string (from AVAILABLE_MODELS).
        temperature: Sampling temperature (0.0-2.0).
        files: Optional list of file paths (strings or Path objects).

    Returns:
        dict with keys:
            - text: Generated response text.
            - type: Response content type ("text", "image", or "video").
            - response_data: MIME type if image/video, else "".
            - candidates: Raw response candidates from the API.

    Raises:
        ValueError: If GEMINI_API_KEY is not set.
        RuntimeError: If the API call fails.
    """
    client = get_client()

    # Build contents as a flat list — SDK auto-wraps into Content/Part objects.
    # Do NOT manually construct types.Content() — that requires strict Part types.
    contents = [user_prompt]

    if files:
        for file_path in files:
            file_path = str(file_path)
            if file_path.lower().endswith(
                (".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp")
            ):
                img = Image.open(file_path)
                contents.append(img)
            else:
                mime_type, _ = mimetypes.guess_type(file_path)
                if not mime_type:
                    mime_type = "application/octet-stream"
                with open(file_path, "rb") as f:
                    contents.append(
                        types.Part.from_bytes(
                            data=f.read(),
                            mime_type=mime_type,
                        )
                    )

    try:
        response = client.models.generate_content(
            model=model,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=temperature,
            ),
        )
    except Exception as e:
        raise RuntimeError(f"Gemini API call failed: {e}") from e

    response_type = "text"
    response_data = ""

    if response.candidates and response.candidates[0].content.parts:
        for part in response.candidates[0].content.parts:
            if part.inline_data and part.inline_data.mime_type:
                if part.inline_data.mime_type.startswith("image/"):
                    response_type = "image"
                    response_data = part.inline_data.mime_type
                    break
                elif part.inline_data.mime_type.startswith("video/"):
                    response_type = "video"
                    response_data = part.inline_data.mime_type
                    break

    return {
        "text": response.text,
        "type": response_type,
        "response_data": response_data,
        "candidates": response.candidates,
    }
