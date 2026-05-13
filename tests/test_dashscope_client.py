"""Standalone test script for the DashScope native SDK client.

Tests dashscope_client.py directly with monkeypatched API calls.
No real API key or network access needed.

Run: uv run python tests/test_dashscope_client.py
"""

import os
import sys
from unittest.mock import MagicMock, patch

# Ensure the src/ package directory is on the path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))


# ── Helpers ──────────────────────────────────────────────────────────────────

passed = 0
failed = 0
results = []


def check(test_name, description, condition, detail=""):
    global passed, failed
    if condition:
        results.append(f"[PASS] {test_name} - {description}{detail}")
        passed += 1
    else:
        results.append(f"[FAIL] {test_name} - {description}{detail}")
        failed += 1


def make_gen_response(text, finish_reason="stop", status_code=200):
    """Create a mock Generation.call() response object.

    Matches the GenerationResponse DictMixin structure:
        .status_code, .output.choices[].message.content, .finish_reason
    """
    msg = MagicMock(spec=["content"])
    msg.content = text

    choice = MagicMock(spec=["message", "finish_reason"])
    choice.message = msg
    choice.finish_reason = finish_reason

    output = MagicMock(spec=["choices"])
    output.choices = [choice]

    resp = MagicMock(spec=["status_code", "output", "message", "code"])
    resp.status_code = status_code
    resp.output = output
    resp.message = ""
    resp.code = ""
    return resp


def make_mm_response(content_list, status_code=200):
    """Create a mock MultiModalConversation.call() response.

    Matches the MultiModalConversationResponse structure:
        .status_code, .output.choices[].message.content (list of dicts)
    """
    msg = MagicMock(spec=["content"])
    msg.content = content_list
    msg.get = lambda k, d=None: getattr(msg, k, d)

    choice = MagicMock(spec=["message", "finish_reason"])
    choice.message = msg
    choice.finish_reason = "stop"

    output = MagicMock(spec=["choices"])
    output.choices = [choice]

    resp = MagicMock(spec=["status_code", "output", "message", "code"])
    resp.status_code = status_code
    resp.output = output
    resp.message = ""
    resp.code = ""
    return resp


# ── Import (after helper defs) ──────────────────────────────────────────────

from prompt_template.dashscope_client import (
    get_client,
    generate,
    AVAILABLE_MODELS,
    _IMAGE_MODELS,
    _build_user_content,
    _parse_text_response,
    _parse_image_response,
)


# ── Test 1: get_client() success ─────────────────────────────────────────────

with patch.dict(os.environ, {"API_KEY": "sk-test-key"}, clear=True):
    import dashscope
    # Reset dashscope.api_key so it is set by our call
    dashscope.api_key = None
    result = get_client()
    check(
        "Test 1",
        "get_client success: returns sentinel 'dashscope'",
        result == "dashscope",
        detail=f" | got: {result!r}",
    )
    check(
        "Test 1b",
        "get_client success: dashscope.api_key configured",
        dashscope.api_key == "sk-test-key",
        detail=f" | key={dashscope.api_key!r}",
    )

# ── Test 1c: get_client with BASE_URL ─────────────────────────────────────────

with patch.dict(os.environ, {"API_KEY": "sk-test-key", "BASE_URL": "https://custom.api.com"}, clear=True):
    dashscope.api_key = None
    dashscope.base_http_api_url = None
    get_client()
    check(
        "Test 1c",
        "get_client with BASE_URL: dashscope.base_http_api_url configured",
        dashscope.base_http_api_url == "https://custom.api.com",
        detail=f" | url={dashscope.base_http_api_url!r}",
    )

with patch.dict(os.environ, {"API_KEY": "sk-test-key"}, clear=True):
    dashscope.api_key = None
    dashscope.base_http_api_url = None
    get_client()
    check(
        "Test 1d",
        "get_client without BASE_URL: dashscope.base_http_api_url stays None",
        dashscope.base_http_api_url is None,
        detail=f" | url={dashscope.base_http_api_url!r}",
    )

# ── Test 2: get_client() failure (no API key) ────────────────────────────────

with patch.dict(os.environ, {}, clear=True):
    try:
        get_client()
        check("Test 2", "get_client failure: ValueError raised", False)
    except ValueError as e:
        check(
            "Test 2",
            "get_client failure: ValueError raised with 'API_KEY' message",
            "API_KEY" in str(e),
            detail=f" | got: {type(e).__name__}: {e}",
        )
    except Exception as e:
        check(
            "Test 2",
            "get_client failure: ValueError expected but got " + type(e).__name__,
            False,
            detail=f" | {e}",
        )


# ── Test 3: Text generation success ──────────────────────────────────────────

@patch("prompt_template.dashscope_client.Generation.call")
def test_text_generation_success(mock_gen):
    with patch.dict(os.environ, {"API_KEY": "sk-test"}, clear=True):
        mock_gen.return_value = make_gen_response(
            "Hello from Qwen!", finish_reason="stop", status_code=200
        )
        result = generate(
            system_prompt="Be helpful",
            user_prompt="Say hi",
            model="qwen-plus",
            temperature=0.7,
        )
        check(
            "Test 3",
            "Text generation success: returns text response",
            result["text"] == "Hello from Qwen!",
            detail=f" | text={result['text']!r}",
        )
        check(
            "Test 3b",
            "Text generation success: type is 'text'",
            result["type"] == "text",
        )
        check(
            "Test 3c",
            "Text generation success: response_data is empty",
            result["response_data"] == "",
        )
        # Verify the call was made with the right model
        args, kwargs = mock_gen.call_args
        check(
            "Test 3d",
            "Text generation success: model passed to Generation.call",
            kwargs["model"] == "qwen-plus",
            detail=f" | model={kwargs.get('model')!r}",
        )


test_text_generation_success()


# ── Test 4: Text generation truncated (finish_reason="length") ───────────────

@patch("prompt_template.dashscope_client.Generation.call")
def test_text_generation_truncated(mock_gen):
    with patch.dict(os.environ, {"API_KEY": "sk-test"}, clear=True):
        mock_gen.return_value = make_gen_response(
            "Partial response", finish_reason="length", status_code=200
        )
        result = generate(
            system_prompt="", user_prompt="Long story", model="qwen-turbo", temperature=0.5
        )
        check(
            "Test 4",
            "Text generation truncated: includes truncation warning",
            "[Response truncated due to token limit]" in result["text"],
            detail=f" | text={result['text']!r}",
        )


test_text_generation_truncated()


# ── Test 5: Text generation empty choices ────────────────────────────────────

@patch("prompt_template.dashscope_client.Generation.call")
def test_text_generation_empty_choices(mock_gen):
    with patch.dict(os.environ, {"API_KEY": "sk-test"}, clear=True):
        resp = make_gen_response("", status_code=200)
        resp.output.choices = []
        mock_gen.return_value = resp
        result = generate("s", "u", model="qwen-max", temperature=0.5)
        check(
            "Test 5",
            "Text generation empty choices: returns error message",
            "no choices" in result["text"].lower(),
            detail=f" | text={result['text']!r}",
        )


test_text_generation_empty_choices()


# ── Test 6: Text generation null content ─────────────────────────────────────

@patch("prompt_template.dashscope_client.Generation.call")
def test_text_generation_null_content(mock_gen):
    with patch.dict(os.environ, {"API_KEY": "sk-test"}, clear=True):
        resp = make_gen_response(None, status_code=200)
        mock_gen.return_value = resp
        result = generate("s", "u", model="qwen-max", temperature=0.5)
        check(
            "Test 6",
            "Text generation null content: returns error message",
            "null content" in result["text"].lower(),
            detail=f" | text={result['text']!r}",
        )


test_text_generation_null_content()


# ── Test 7: Image generation success (image URL returned) ────────────────────

@patch("prompt_template.dashscope_client.MultiModalConversation.call")
def test_image_generation_success(mock_mm):
    with patch.dict(os.environ, {"API_KEY": "sk-test"}, clear=True):
        image_url = "https://dashscope.oss-cn-hangzhou.aliyuncs.com/test/image.png"
        mock_mm.return_value = make_mm_response(
            [{"image": image_url}], status_code=200
        )
        result = generate(
            system_prompt="", user_prompt="A cat", model="qwen-image-2.0", temperature=0.5
        )
        check(
            "Test 7",
            "Image generation success: type is 'image'",
            result["type"] == "image",
            detail=f" | type={result['type']!r}",
        )
        check(
            "Test 7b",
            "Image generation success: response_data is image URL",
            result["response_data"] == image_url,
            detail=f" | url={result['response_data']!r}",
        )
        check(
            "Test 7c",
            "Image generation success: text contains 'Generated image'",
            "Generated image" in result["text"],
            detail=f" | text={result['text']!r}",
        )


test_image_generation_success()


# ── Test 8: Image generation returns text (no image in response) ─────────────

@patch("prompt_template.dashscope_client.MultiModalConversation.call")
def test_image_generation_text_response(mock_mm):
    with patch.dict(os.environ, {"API_KEY": "sk-test"}, clear=True):
        mock_mm.return_value = make_mm_response(
            [{"text": "I cannot generate images with this model."}], status_code=200
        )
        result = generate(
            system_prompt="", user_prompt="Draw", model="qwen-image-2.0", temperature=0.5
        )
        check(
            "Test 8",
            "Image generation text response: type is 'text'",
            result["type"] == "text",
            detail=f" | type={result['type']!r}",
        )
        check(
            "Test 8b",
            "Image generation text response: returns text content",
            "cannot generate" in result["text"],
            detail=f" | text={result['text']!r}",
        )


test_image_generation_text_response()


# ── Test 9: Image generation empty choices ───────────────────────────────────

@patch("prompt_template.dashscope_client.MultiModalConversation.call")
def test_image_generation_empty_choices(mock_mm):
    with patch.dict(os.environ, {"API_KEY": "sk-test"}, clear=True):
        resp = make_mm_response([], status_code=200)
        resp.output.choices = []
        mock_mm.return_value = resp
        result = generate("", "Draw", model="qwen-image-2.0", temperature=0.5)
        check(
            "Test 9",
            "Image generation empty choices: returns error message",
            "no choices" in result["text"].lower(),
            detail=f" | text={result['text']!r}",
        )


test_image_generation_empty_choices()


# ── Test 10: API error (non-200 status) ──────────────────────────────────────

@patch("prompt_template.dashscope_client.Generation.call")
def test_api_error(mock_gen):
    with patch.dict(os.environ, {"API_KEY": "sk-test"}, clear=True):
        mock_gen.return_value = make_gen_response(
            "", status_code=400, finish_reason="stop"
        )
        mock_gen.return_value.message = "Bad Request"
        result = generate("s", "u", model="qwen-plus", temperature=0.5)
        check(
            "Test 10",
            "API error: returns error message with status info",
            "DashScope API error" in result["text"],
            detail=f" | text={result['text']!r}",
        )


test_api_error()


# ── Test 11: API call exception (network error) ─────────────────────────────

@patch("prompt_template.dashscope_client.Generation.call")
def test_api_exception(mock_gen):
    with patch.dict(os.environ, {"API_KEY": "sk-test"}, clear=True):
        mock_gen.side_effect = ConnectionError("Connection refused")
        try:
            generate("s", "u", model="qwen-plus", temperature=0.5)
            check("Test 11", "API exception: RuntimeError raised", False)
        except RuntimeError as e:
            check(
                "Test 11",
                "API exception: RuntimeError raised with connection info",
                "Connection refused" in str(e) or "failed" in str(e).lower(),
                detail=f" | got: {type(e).__name__}: {e}",
            )
        except Exception as e:
            check(
                "Test 11",
                "API exception: RuntimeError expected but got " + type(e).__name__,
                False,
                detail=f" | {e}",
            )


test_api_exception()


# ── Test 12: Text generation with files ──────────────────────────────────────

@patch("prompt_template.dashscope_client.Generation.call")
def test_text_generation_with_files(mock_gen):
    with patch.dict(os.environ, {"API_KEY": "sk-test"}, clear=True):
        mock_gen.return_value = make_gen_response(
            "File content processed", finish_reason="stop", status_code=200
        )

        import tempfile
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("hello from temp file")
            tmp_path = f.name

        try:
            result = generate(
                system_prompt="Analyze",
                user_prompt="What is in the file?",
                model="qwen-plus",
                temperature=0.5,
                files=[tmp_path],
            )
            check(
                "Test 12",
                "Text generation with files: returns response text",
                "File content processed" in result["text"],
                detail=f" | text={result['text']!r}",
            )
            # Verify file content was included in the call
            args, kwargs = mock_gen.call_args
            user_msg = kwargs["messages"][1]["content"]
            check(
                "Test 12b",
                "Text generation with files: file content embedded in user message",
                "hello from temp file" in user_msg,
                detail=f" | content excerpt: {user_msg[-60:]!r}",
            )
        finally:
            os.unlink(tmp_path)


test_text_generation_with_files()


# ── Test 13: Model list includes image and text models ───────────────────────

model_ids = {m["id"] for m in AVAILABLE_MODELS}
check(
    "Test 13",
    "Model list: contains qwen-plus (text)",
    "qwen-plus" in model_ids,
)
check(
    "Test 13b",
    "Model list: contains qwen-image-2.0 (image)",
    "qwen-image-2.0" in model_ids,
)
check(
    "Test 13c",
    "Model list: contains qwen-image-2.0-pro (image)",
    "qwen-image-2.0-pro" in model_ids,
)
check(
    "Test 13d",
    "Model list: _IMAGE_MODELS matches image model ids",
    _IMAGE_MODELS == {"qwen-image-2.0", "qwen-image-2.0-pro"},
)


# ── Test 14: _build_user_content with no files returns original ──────────────

original = "Just a simple prompt"
result = _build_user_content(original, None)
check(
    "Test 14",
    "_build_user_content(no files): returns original",
    result == original,
)
result2 = _build_user_content(original, [])
check(
    "Test 14b",
    "_build_user_content(empty files): returns original",
    result2 == original,
)


# ── Test 15: _parse_text_response with missing message field ─────────────────

bad_resp = MagicMock()
bad_resp.output.choices = [MagicMock(message=None)]
text = _parse_text_response(bad_resp)
check(
    "Test 15",
    "_parse_text_response missing message: returns error",
    "without message" in text,
    detail=f" | text={text!r}",
)


# ── Summary ──────────────────────────────────────────────────────────────────

total = passed + failed
result_lines = list(results)
result_lines.insert(0, "=== DashScope Client Tests ===")
result_lines.append("")
result_lines.append("---")
result_lines.append(f"Total: {total} | Passed: {passed} | Failed: {failed}")

output = "\n".join(result_lines)
print(output)

# ── Save evidence ────────────────────────────────────────────────────────────

evidence_dir = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".sisyphus", "evidence"
)
os.makedirs(evidence_dir, exist_ok=True)
evidence_path = os.path.join(evidence_dir, "task-dashscope-client.txt")
with open(evidence_path, "w") as f:
    f.write(output)
print(f"\nEvidence saved to {evidence_path}")

sys.exit(0 if failed == 0 else 1)
