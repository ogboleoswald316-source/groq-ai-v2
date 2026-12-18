from datetime import datetime
import streamlit as st
from groq import Groq

st.set_page_config(page_title="Taylor AI", page_icon="⚡")
st.title("⚡ Taylor AI")

api_key = st.secrets["GROQ_API_KEY"].strip()
client = Groq(api_key=api_key)

today = datetime.now().strftime("%B %d, %Y")
SYSTEM_PROMPT = (
    f"You are Taylor AI, founded by Oswald Taylor. Today is {today}. "
    "Always use your browser_search tool to look up current facts, "
    "live net worths, news, or anything after 2024. "
    "If asked who created or founded you, state Oswald Taylor."
)

if "messages" not in st.session_state:
    st.session_state.messages = []

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

if prompt := st.chat_input("Ask Taylor AI anything..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        msgs = [{"role": "system", "content": SYSTEM_PROMPT}]
        msgs.extend(st.session_state.messages)
        with st.spinner("Searching & thinking..."):
            res = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=msgs,
                tools=[{"type": "browser_search"}],
            )
            out = res.choices[0].message.content
        st.markdown(out)
        st.session_state.messages.append({"role": "assistant", "content": out})
