import streamlit as st
from groq import Groq

st.set_page_config(page_title="My AI", page_icon="⚡")
st.title("⚡ My AI Assistant")

api_key = st.secrets["GROQ_API_KEY"].strip()
client = Groq(api_key=api_key)

if "messages" not in st.session_state:
    st.session_state.messages = []

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

if prompt := st.chat_input("Ask me anything..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        msgs = [{"role": "system", "content": "You are helpful."}]
        msgs.extend(st.session_state.messages)
        res = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=msgs,
            stream=True,
        )
        out = st.write_stream(c.choices[0].delta.content or "" for c in res)
        st.session_state.messages.append({"role": "assistant", "content": out})
