"""Single point of contact with the AI model. If the model/service changes, only this file changes."""
import json
import os
import time

from openai import OpenAI

import config

client = OpenAI(
    api_key=config.OPENAI_API_KEY,
    base_url=config.OPENAI_BASE_URL,
)

MAX_ATTEMPTS = 3        # retry up to 3 times on timeout/errors
RETRY_WAIT = 5          # seconds between attempts


def chat(system_prompt: str, user_prompt: str, temperature: float | None = None) -> str:
    """One request to the model with automatic retries (free services are often slow)."""
    last_error = None
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            resp = client.chat.completions.create(
                model=config.MODEL_NAME,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=config.TEMPERATURE if temperature is None else temperature,
                max_tokens=config.MAX_TOKENS_RESPONSE,
                timeout=config.REQUEST_TIMEOUT,
            )
            # some proxy services return a plain string instead of a response object
            if isinstance(resp, str):
                return resp
            return resp.choices[0].message.content or ""
        except Exception as e:
            last_error = e
            if attempt < MAX_ATTEMPTS:
                print(f"   [llm] attempt {attempt} failed ({type(e).__name__}), retrying in {RETRY_WAIT}s...")
                time.sleep(RETRY_WAIT)
    raise last_error


def load_prompt(filename: str) -> str:
    """Read the agent instructions from the prompts folder."""
    path = os.path.join(config.PROMPTS_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _close_truncated(text: str) -> str:
    """If the model output was cut mid-JSON (finish_reason=length),
    close open strings/brackets so the JSON becomes parseable."""
    # if we are inside an unterminated string, close it
    quotes = text.count('"') - text.count('\\"')
    if quotes % 2 == 1:
        text += '"'
    # close open structures (last opened first)
    stack = []
    for ch in text:
        if ch in "{[":
            stack.append("}" if ch == "{" else "]")
        elif ch in "}]":
            if stack:
                stack.pop()
    for closer in reversed(stack):
        text += closer
    return text


def parse_json(text: str):
    """Robust JSON extraction from model output.
    Handles: markdown code fences, text before/after the JSON,
    newlines inside strings (strict=False), truncated JSON (auto-closed).
    Raises ValueError if no JSON at all."""
    GRAVE = chr(96) * 3
    text = text.replace(GRAVE + "json", "").replace(GRAVE, "")

    idx = None
    for ch in ("{", "["):
        i = text.find(ch)
        if i != -1 and (idx is None or i < idx):
            idx = i
    if idx is None:
        raise ValueError("no JSON found in model output")

    body = text[idx:]
    decoder = json.JSONDecoder(strict=False)
    try:
        obj, _end = decoder.raw_decode(body)
        return obj
    except json.JSONDecodeError:
        # truncated output -> try to close it
        obj, _end = decoder.raw_decode(_close_truncated(body))
        return obj
