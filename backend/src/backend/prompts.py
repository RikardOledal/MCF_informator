from functools import cache

import logfire

FALLBACK_PROMPT = (
    "You answer questions about crisis preparedness in Sweden based on MCF's advice. "
    "Answer in Swedish. If you don't know, say so."
)


@cache
def _prompt_variable(name: str, default: str):
    """Creates the managed variable once per name and reuses it on later calls."""
    return logfire.var(name=f"prompt__{name}", type=str, default=default)


def get_prompt(name: str, default: str = FALLBACK_PROMPT, label: str = "production") -> str:
    """
    Fetches the latest version of a prompt from Logfire for the given label.
    Falls back to the default if Logfire has no value for that label.
    """
    prompt = _prompt_variable(name, default)
    prompt.refresh_sync(force=True)
    resolved = prompt.get(label=label)
    logfire.info(
        "Resolved prompt {name} version {version} label {label}",
        name=name,
        version=resolved.version,
        label=resolved.label,
    )
    return resolved.value


if __name__ == "__main__":
    from dotenv import load_dotenv

    from backend.observability import setup_logfire

    load_dotenv()
    setup_logfire()
    print(get_prompt("mcf_agent_instructions"))
