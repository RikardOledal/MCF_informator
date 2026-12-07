import os
from pathlib import Path

import requests
import streamlit as st

BASE_URL = os.getenv("API_URL", default="http://localhost:8000")

ASSETS_PATH = Path(__file__).resolve().parents[2] / "assets"
BOT_IMAGE = ASSETS_PATH / "bPrepared_bot.png"


def ask_backend(question: str, history: list[dict]) -> dict:
    """Sends the question and earlier messages to the backend and returns answer and sources."""
    response = requests.post(
        f"{BASE_URL}/rag/query",
        json={"prompt": question, "history": history},
        timeout=120,  # the agent can take a while when it calls several tools
    )
    response.raise_for_status()
    return response.json()


def bot_avatar() -> str | None:
    return str(BOT_IMAGE) if BOT_IMAGE.exists() else None


def show_message(message: dict) -> None:
    """Shows one chat message, with sources under the bot's answers."""
    avatar = bot_avatar() if message["role"] == "assistant" else None
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])
        if message.get("sources"):
            with st.expander("Sources"):
                for url in message["sources"]:
                    st.markdown(f"- {url}")


def chat() -> None:
    """Chat with history kept in session_state, so it survives Streamlit reruns."""
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # messages go in a container created before the input, so they always show above it
    messages_box = st.container()
    question = st.chat_input("Ask a question about crisis preparedness...")

    with messages_box:
        for message in st.session_state.messages:
            show_message(message)

    if not question:
        return

    # history is everything before the new question, without sources
    history = [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages]

    with messages_box:
        user_message = {"role": "user", "content": question}
        st.session_state.messages.append(user_message)
        show_message(user_message)

        with st.spinner("Thinking..."):
            try:
                data = ask_backend(question, history)
            except requests.RequestException:
                st.session_state.messages.pop()
                st.error("Could not reach the assistant right now. Please try again in a moment.")
                return

        bot_message = {
            "role": "assistant",
            "content": data["answer"],
            "sources": data.get("sources", []),
        }
        st.session_state.messages.append(bot_message)
        show_message(bot_message)


def layout():
    st.markdown("# bPrepared bot")

    col_bot, col_chat = st.columns([1, 2], gap="large")

    with col_bot:
        if BOT_IMAGE.exists():
            st.image(BOT_IMAGE, use_container_width=True)
        else:
            st.warning(f"Image not found: {BOT_IMAGE}")

        st.markdown("### bPrepared")
        st.caption("Your digital assistant for civil defence.")

    with col_chat:
        st.markdown("How can I help you today?")
        chat()


if __name__ == "__main__":
    layout()
