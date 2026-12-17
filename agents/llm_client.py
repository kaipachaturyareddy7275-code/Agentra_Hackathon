import json
import os
import urllib.error
import urllib.request


def generate_text(
    prompt,
    model=None,
    temperature=0.2,
    max_tokens=1000,
    timeout=180,
    json_mode=False
):
    """Generate text through Groq's OpenAI-compatible chat API."""

    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY environment variable is not configured")

    model = model or os.getenv("AGENTRA_MODEL", "openai/gpt-oss-20b")
    base_url = os.getenv(
        "GROQ_API_BASE_URL",
        "https://api.groq.com/openai/v1"
    ).rstrip("/")

    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": temperature,
        "max_completion_tokens": max_tokens
    }

    if json_mode:
        payload["response_format"] = {"type": "json_object"}

    request = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"Groq API returned HTTP {error.code}: {detail[:1000]}"
        ) from error
    except urllib.error.URLError as error:
        raise RuntimeError(f"Could not reach Groq API: {error.reason}") from error
    except TimeoutError as error:
        raise RuntimeError("Groq API request timed out") from error

    try:
        choice = result["choices"][0]
        content = choice["message"]["content"]
        finish_reason = choice.get("finish_reason")
    except (KeyError, IndexError, TypeError) as error:
        raise RuntimeError("Groq API returned an unexpected response format") from error

    if finish_reason == "length":
        raise RuntimeError("Groq response reached the output token limit and may be truncated")

    if not isinstance(content, str) or not content.strip():
        raise RuntimeError("Groq API returned an empty response")

    return content.strip()
