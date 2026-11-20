import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

DEFAULT_PROVIDER = os.getenv("LLM_PROVIDER", "ollama").lower()
DEFAULT_OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "gemma4:12b")
DEFAULT_OLLAMA_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

def get_llm(
    provider: Optional[str] = None,
    model: Optional[str] = None,
    temperature: float = 0.2
):
    """
    Returns a configured LangChain ChatModel instance based on provider.
    Defaults to local Ollama (llama3.1:8b).
    Supports: 'ollama', 'gemini'/'google', 'openai', 'anthropic', 'groq'.
    """
    selected_provider = (provider or os.getenv("LLM_PROVIDER", "ollama")).strip().lower()

    if selected_provider in ("google", "gemini"):
        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError(
                "Gemini API key not found. Please set GEMINI_API_KEY or GOOGLE_API_KEY in your .env file."
            )
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            return ChatGoogleGenerativeAI(
                model=model or os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
                temperature=temperature,
                google_api_key=api_key,
            )
        except ImportError:
            raise ImportError(
                "Package 'langchain-google-genai' is required for Gemini. "
                "Install it with: pip install langchain-google-genai"
            )

    elif selected_provider == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError(
                "OpenAI API key not found. Please set OPENAI_API_KEY in your .env file."
            )
        try:
            from langchain_openai import ChatOpenAI
            return ChatOpenAI(
                model=model or os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                temperature=temperature,
                api_key=api_key,
            )
        except ImportError:
            raise ImportError(
                "Package 'langchain-openai' is required for OpenAI. "
                "Install it with: pip install langchain-openai"
            )

    elif selected_provider == "anthropic":
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError(
                "Anthropic API key not found. Please set ANTHROPIC_API_KEY in your .env file."
            )
        try:
            from langchain_anthropic import ChatAnthropic
            return ChatAnthropic(
                model=model or os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-20241022"),
                temperature=temperature,
                api_key=api_key,
            )
        except ImportError:
            raise ImportError(
                "Package 'langchain-anthropic' is required for Anthropic. "
                "Install it with: pip install langchain-anthropic"
            )

    elif selected_provider == "groq":
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError(
                "Groq API key not found. Please set GROQ_API_KEY in your .env file."
            )
        try:
            from langchain_groq import ChatGroq
            return ChatGroq(
                model=model or os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
                temperature=temperature,
                groq_api_key=api_key,
            )
        except ImportError:
            raise ImportError(
                "Package 'langchain-groq' is required for Groq. "
                "Install it with: pip install langchain-groq"
            )

    else:
        # Default: Ollama
        target_model = model or DEFAULT_OLLAMA_MODEL
        base_url = os.getenv("OLLAMA_BASE_URL", DEFAULT_OLLAMA_URL)
        try:
            from langchain_ollama import ChatOllama
            return ChatOllama(
                model=target_model,
                temperature=temperature,
                base_url=base_url,
            )
        except ImportError:
            from langchain_community.chat_models import ChatOllama
            return ChatOllama(
                model=target_model,
                temperature=temperature,
                base_url=base_url,
            )


def get_active_provider_info() -> dict:
    """Returns metadata about the active provider and model."""
    provider = os.getenv("LLM_PROVIDER", "ollama").strip().lower()
    if provider in ("google", "gemini"):
        model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    elif provider == "openai":
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    elif provider == "anthropic":
        model = os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet")
    elif provider == "groq":
        model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    else:
        provider = "ollama"
        model = os.getenv("OLLAMA_MODEL", DEFAULT_OLLAMA_MODEL)
    return {"provider": provider, "model": model}
