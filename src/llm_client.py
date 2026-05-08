from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class LLMResponse:
    provider: str
    model: str
    text: str


class LLMConfigurationError(RuntimeError):
    """Raised when no usable provider/key/model configuration is available."""


DEFAULT_MODELS = {
    "openai": "gpt-4o-mini",
    "anthropic": "claude-3-5-sonnet-latest",
    "gemini": "gemini-2.5-flash",
}


def resolve_provider(provider: str = "auto") -> str:
    """Resolve provider from explicit choice or available API keys."""
    provider = (provider or "auto").lower().strip()
    if provider != "auto":
        return provider
    env_provider = os.getenv("TRACEEVAL_PROVIDER", "auto").lower().strip()
    if env_provider != "auto":
        return env_provider
    if os.getenv("OPENAI_API_KEY"):
        return "openai"
    if os.getenv("ANTHROPIC_API_KEY"):
        return "anthropic"
    if os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY"):
        return "gemini"
    raise LLMConfigurationError(
        "No LLM provider is configured. Set OPENAI_API_KEY, ANTHROPIC_API_KEY, "
        "GOOGLE_API_KEY, or GEMINI_API_KEY in your environment or .env file."
    )


def resolve_model(provider: str, model: Optional[str] = None) -> str:
    """Resolve model from explicit argument, env vars, or provider defaults."""
    if model:
        return model
    if os.getenv("TRACEEVAL_MODEL"):
        return os.environ["TRACEEVAL_MODEL"]
    provider_model_env = {
        "openai": "OPENAI_MODEL",
        "anthropic": "ANTHROPIC_MODEL",
        "gemini": "GEMINI_MODEL",
    }.get(provider)
    if provider_model_env and os.getenv(provider_model_env):
        return os.environ[provider_model_env]
    return DEFAULT_MODELS[provider]


def call_llm(
    *,
    provider: str = "auto",
    model: Optional[str] = None,
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.2,
) -> LLMResponse:
    """Call the configured LLM provider and return raw text."""
    resolved_provider = resolve_provider(provider)
    resolved_model = resolve_model(resolved_provider, model)

    if resolved_provider == "openai":
        return _call_openai(resolved_model, system_prompt, user_prompt, temperature)
    if resolved_provider == "anthropic":
        return _call_anthropic(resolved_model, system_prompt, user_prompt, temperature)
    if resolved_provider == "gemini":
        return _call_gemini(resolved_model, system_prompt, user_prompt, temperature)
    raise LLMConfigurationError(f"Unsupported provider: {resolved_provider}")


def _call_openai(model: str, system_prompt: str, user_prompt: str, temperature: float) -> LLMResponse:
    if not os.getenv("OPENAI_API_KEY"):
        raise LLMConfigurationError("OPENAI_API_KEY is not set.")
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise LLMConfigurationError("Install the OpenAI SDK: pip install openai") from exc

    client = OpenAI()
    response = client.chat.completions.create(
        model=model,
        temperature=temperature,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    text = response.choices[0].message.content or "{}"
    return LLMResponse(provider="openai", model=model, text=text)


def _call_anthropic(model: str, system_prompt: str, user_prompt: str, temperature: float) -> LLMResponse:
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise LLMConfigurationError("ANTHROPIC_API_KEY is not set.")
    try:
        from anthropic import Anthropic
    except ImportError as exc:
        raise LLMConfigurationError("Install the Anthropic SDK: pip install anthropic") from exc

    client = Anthropic()
    response = client.messages.create(
        model=model,
        max_tokens=3000,
        temperature=temperature,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    )
    parts = []
    for block in response.content:
        if getattr(block, "type", None) == "text":
            parts.append(block.text)
    return LLMResponse(provider="anthropic", model=model, text="\n".join(parts))


def _call_gemini(model: str, system_prompt: str, user_prompt: str, temperature: float) -> LLMResponse:
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise LLMConfigurationError("GEMINI_API_KEY or GOOGLE_API_KEY is not set.")
    try:
        import google.generativeai as genai
    except ImportError as exc:
        raise LLMConfigurationError("Install the Gemini SDK: pip install google-generativeai") from exc

    genai.configure(api_key=api_key)
    llm = genai.GenerativeModel(model_name=model, system_instruction=system_prompt)
    response = llm.generate_content(
        user_prompt,
        generation_config={
            "temperature": temperature,
            "response_mime_type": "application/json",
        },
    )
    return LLMResponse(provider="gemini", model=model, text=response.text or "{}")
