import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


def get_llm_client() -> tuple[OpenAI, str]:
    """Return an OpenAI-compatible client and model name based on environment config."""
    provider = os.getenv("LLM_PROVIDER", "openai").lower()

    if provider == "azure":
        from openai import AzureOpenAI

        client = AzureOpenAI(
            api_key=os.environ["AZURE_OPENAI_API_KEY"],
            api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-01"),
            azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
        )
        model = os.environ["AZURE_OPENAI_DEPLOYMENT"]
        return client, model

    if provider == "groq":
        client = OpenAI(
            api_key=os.environ["GROQ_API_KEY"],
            base_url="https://api.groq.com/openai/v1",
        )
        model = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
        return client, model

    if provider == "gemini":
        client = OpenAI(
            api_key=os.environ["GEMINI_API_KEY"],
            base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        )
        model = os.getenv("LLM_MODEL", "gemini-2.5-flash")
        return client, model

    client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
    model = os.getenv("LLM_MODEL", "gpt-4o-mini")
    return client, model


def ask_llm(prompt: str, system_prompt: str = "You are a helpful AI assistant.", temperature: float = 0.0) -> str:
    """Send a prompt to the configured LLM and return the text response."""
    client, model = get_llm_client()
    response = client.chat.completions.create(
        model=model,
        temperature=temperature,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
    )
    return (response.choices[0].message.content or "").strip()