"""
llm_client.py
-------------
One place that knows how to talk to the LLM. Every agent imports
`get_structured_response()` instead of calling Groq directly.

Why centralise this?
  - If we swap Groq for another host later, only this file changes.
  - Structured-output parsing (JSON -> Pydantic) and retry logic are
    written once instead of copy-pasted into three agents.
"""

import os
import json
import time
from typing import Type, TypeVar

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from pydantic import BaseModel, ValidationError

load_dotenv()

T = TypeVar("T", bound=BaseModel)

DEFAULT_MODEL = os.getenv("GROQ_MODEL", "moonshotai/kimi-k2-instruct")


def _build_llm(temperature: float = 0.2) -> ChatGroq:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY is not set. Copy .env.example to .env and add your key."
        )
    return ChatGroq(model=DEFAULT_MODEL, api_key=api_key, temperature=temperature)


def get_structured_response(
    system_prompt: str,
    user_prompt: str,
    schema: Type[T],
    max_retries: int = 2,
    temperature: float = 0.2,
) -> T:
    """
    Calls the LLM and forces its reply into `schema` (a Pydantic model).

    LLMs occasionally return near-JSON (trailing commas, stray text before
    the '{'). We retry with a stricter reminder instead of crashing the
    whole pipeline on the first bad token.
    """
    llm = _build_llm(temperature=temperature)
    format_instructions = (
        f"\n\nRespond with ONLY valid JSON matching this schema, no prose, "
        f"no markdown fences:\n{schema.model_json_schema()}"
    )

    last_error = None
    for attempt in range(max_retries + 1):
        messages = [
            ("system", system_prompt + format_instructions),
            ("human", user_prompt if attempt == 0 else
             f"{user_prompt}\n\nYour previous reply was invalid JSON "
             f"({last_error}). Return ONLY the corrected JSON object."),
        ]
        raw = llm.invoke(messages).content.strip()
        raw = _strip_markdown_fence(raw)
        try:
            data = json.loads(raw)
            return schema.model_validate(data)
        except (json.JSONDecodeError, ValidationError) as exc:
            last_error = str(exc)
            time.sleep(0.5)

    raise RuntimeError(
        f"LLM failed to return valid '{schema.__name__}' JSON after "
        f"{max_retries + 1} attempts. Last error: {last_error}"
    )


def _strip_markdown_fence(text: str) -> str:
    """Removes ```json ... ``` wrappers some models add despite instructions."""
    if text.startswith("```"):
        lines = text.splitlines()
        lines = lines[1:]
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines)
    return text.strip()
