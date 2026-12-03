import os
from pathlib import Path

import requests
import streamlit as st

BASE_URL = os.getenv("API_URL", default="http://localhost:8000")

ASSETS_PATH = Path(__file__).resolve().parents[2] / "assets"


def layout():
    st.markdown("# bPrepared")

    col_bot, col_chat = st.columns([1, 2], gap="large")

    with col_bot:
        bot_image = ASSETS_PATH / "bPrepared_bot.png"
        if bot_image.exists():
            st.image(bot_image, use_container_width=True)
        else:
            st.warning(f"Image not found: {bot_image}")

        st.markdown("### bPrepared")
        st.caption("Your digital assistant for civil defence.")

    with col_chat:
        st.markdown("How can I help you today?")

#    with col_chat:    
#        st.markdown("How can I help you today?")
#        text_input = st.text_input(label="Ask a questions")
#
#        if st.button("Send") and text_input.strip() != "":
#            response = requests.post(f"{BASE_URL}/rag/query", json={"prompt": text_input})
#
#            data = response.json()
#
#            st.markdown("## Question:")
#            st.markdown(text_input)
#
#            st.markdown("## Answer:")
#            st.markdown(data["answer"])
#
#            st.markdown("## Source:")
#            st.markdown(data["filepath"])
#
#            st.image(ASSETS_PATH / f"{data['filename'].casefold()}.png")


if __name__ == "__main__":
    layout()