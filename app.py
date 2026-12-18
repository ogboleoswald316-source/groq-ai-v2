import json
import os
import urllib.parse
import uuid
from datetime import datetime
import streamlit as st
from groq import Groq

st.set_page_config(page_title="Taylor AI", page_icon="⚡")

st.markdown(
    """
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("⚡ Taylor AI")

api_key = st.secrets["GROQ_API_KEY"].strip()
client = Groq(api_key=api_key)

HISTORY_FILE = "taylor_ai_chats.json"

def load_all_chats():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_all_chats(data):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def is_image_request(text):
    lower = text.lower().strip()
    triggers = (
        "/image ",
        "generate an image of ",
        "generate image of ",
        "create an image of ",
        "draw a ",
        "draw an ",
        "draw ",
        "make a picture of ",
        "generate a picture of ",
    )
    for t in triggers:
        if lower.startswith(t):
            return text[len(t):].strip()
    return None

all_chats = load_all_chats()

if "chat_id" not in st.query_params:
    st.query_params["chat_id"] = str(uuid.uuid4())[:8]

current_id = st.query_params["chat_id"]

if current_id not in all_chats:
    all_chats[current_id] = {
        "title": f"Chat ({datetime.now().strftime('%b %d, %H:%M')})",
        "messages": [],
    }

with st.sidebar:
    st.header("💬 Taylor AI Menu")
    if st.button("➕ Start New Chat", use_container_width=True):
        st.query_params["chat_id"] = str(uuid.uuid4())[:8]
        st.rerun()

    st.caption("Tip: Type '/image a futuristic car' or 'Draw a lion' to create images.")
    st.subheader("Past Conversations")
    for cid, cdata in reversed(list(all_chats.items())):
        if cdata["messages"]:
            if st.button(cdata["title"], key=f"btn_{cid}", use_container_width=True):
                st.query_params["chat_id"] = cid
                st.rerun()

today = datetime.now().strftime("%B %d, %Y")
SYSTEM_PROMPT = (
    f"You are Taylor AI. Today is {today}. "
    "Official Founder & Company Facts: "
    "- Founder & Sole Creator: Oswald Taylor Ogbole (born September 9, 2010), a young entrepreneur. "
    "- Founding Date: Taylor AI was built solely by Oswald Taylor Ogbole on December 18, 2026. "
    "- Ownership: Oswald Taylor Ogbole owns 100% of the shares of Taylor AI and built it entirely on his own. "
    "Whenever anyone asks about your founder, creator, origin, or company ownership, share these exact facts proudly. "
    "You have persistent memory across chats—refer back to earlier details naturally. "
    "Always use your browser_search tool to look up live facts, current news, "
    "net worths, or events up to today. "
    "If asked how you stay updated or how users can get the best answers, explain: "
    "1) Clear, specific prompts (exact company names, date ranges, and metrics) help you fetch exact live data. "
    "2) Periodic model upgrades are handled automatically by your developer platform, "
    "giving you larger knowledge windows and stronger reasoning without manual updates."
)

messages = all_chats[current_id]["messages"]

for m in messages:
    with st.chat_message(m["role"]):
        if m.get("image"):
            st.image(m["image"], caption=m["content"])
        else:
            st.markdown(m["content"])

if prompt := st.chat_input("Ask Taylor AI anything, or say 'Draw...'"):
    if not messages:
        all_chats[current_id]["title"] = prompt[:30] + ("..." if len(prompt) > 30 else "")

    messages.append({"role": "user", "content": prompt})
    save_all_chats(all_chats)

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        img_prompt = is_image_request(prompt)
        if img_prompt:
            encoded = urllib.parse.quote(img_prompt)
            img_url = f"https://pollinations.ai{encoded}"
            with st.spinner("Taylor AI is creating your image..."):
                st.image(img_url, caption=img_prompt)
            messages.append({"role": "assistant", "content": img_prompt, "image": img_url})
            save_all_chats(all_chats)
        else:
            msgs = [{"role": "system", "content": SYSTEM_PROMPT}]
            past_notes = []
            for cid, cdata in list(all_chats.items())[-5:]:
                if cid != current_id and cdata["messages"]:
                    summary = " | ".join(
                        f"{x['role']}: {x['content'][:80]}"
                        for x in cdata["messages"][:4]
                        if not x.get("image")
                    )
                    if summary:
                        past_notes.append(f"[{cdata['title']}]: {summary}")
            if past_notes:
                msgs.append({
                    "role": "system",
                    "content": "Memory from user's previous chats:\n" + "\n".join(past_notes),
                })

            for m in messages:
                if not m.get("image"):
                    msgs.append({"role": m["role"], "content": m["content"]})

            with st.spinner("Searching & thinking..."):
                res = client.chat.completions.create(
                    model="openai/gpt-oss-120b",
                    messages=msgs,
                    tools=[{"type": "browser_search"}],
                )
                out = res.choices[0].message.content

            st.markdown(out)
            messages.append({"role": "assistant", "content": out})
            save_all_chats(all_chats)
