import streamlit as st
import google.generativeai as genai

st.set_page_config(page_title="Gemini 챗봇", page_icon="🤖", layout="centered")

st.title("🤖 Gemini 챗봇")

try:
    api_key = st.secrets["GEMINI_API_KEY"]
except KeyError:
    st.error("API Key가 설정되지 않았습니다. Streamlit Cloud > App settings > Secrets에서 GEMINI_API_KEY를 추가하세요.")
    st.stop()

with st.sidebar:
    st.header("설정")
    model_name = st.selectbox(
        "모델 선택",
        ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash"],
    )
    if st.button("대화 초기화"):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("메시지를 입력하세요...")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(model_name)

        history = [
            {"role": "user" if m["role"] == "user" else "model", "parts": m["content"]}
            for m in st.session_state.messages[:-1]
        ]
        chat = model.start_chat(history=history)

        with st.chat_message("assistant"):
            with st.spinner("생각 중..."):
                response = chat.send_message(prompt)
                reply = response.text
            st.markdown(reply)

        st.session_state.messages.append({"role": "assistant", "content": reply})

    except Exception as e:
        st.error(f"오류 발생: {e}")
