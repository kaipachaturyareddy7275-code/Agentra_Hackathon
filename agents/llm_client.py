import json
import os
import time
import urllib.error
import urllib.request
from email.utils import parsedate_to_datetime
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


MAX_RATE_LIMIT_RETRIES = 2
MAX_RETRY_WAIT_SECONDS = 60


def _retry_delay(retry_after, attempt):
    """Read Retry-After in seconds or as an HTTP date."""
    if retry_after:
        try:
            return max(0.0, float(retry_after))
        except ValueError:
            try:
                retry_at = parsedate_to_datetime(retry_after)
                return max(0.0, retry_at.timestamp() - time.time())
            except (TypeError, ValueError, OverflowError):
                pass

    # Use a short backoff if the header is missing or invalid.
    return 2 ** (attempt + 1)


def generate_text(
    prompt,
    model=None,
    temperature=0.2,
    max_tokens=1000,
    timeout=180,
    json_mode=False,
    reasoning_effort=None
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

    if reasoning_effort:
        payload["reasoning_effort"] = reasoning_effort

    request = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "AGENTRA/1.0"
        },
        method="POST"
    )

    for attempt in range(MAX_RATE_LIMIT_RETRIES + 1):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                result = json.loads(response.read().decode("utf-8"))
            break

        except urllib.error.HTTPError as error:
            retry_after = error.headers.get("Retry-After") if error.headers else None
            detail = error.read().decode("utf-8", errors="replace")
            error.close()

            if error.code == 429 and attempt < MAX_RATE_LIMIT_RETRIES:
                delay = _retry_delay(retry_after, attempt)

                if delay <= MAX_RETRY_WAIT_SECONDS:
                    print(f"[Groq] Rate limited. Retrying in {delay:.1f}s.")
                    time.sleep(delay)
                    continue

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