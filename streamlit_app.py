import os
import streamlit as st
from backend import generate_response
from streamlit_mic_recorder import mic_recorder
from groq import Groq
from gtts import gTTS
import tempfile

# Init Groq client (for Whisper transcription only)
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Page setup
st.set_page_config(page_title="Groq Chatbot", page_icon="🎤", layout="wide")

# Load custom CSS
with open("styles.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Title
st.markdown("<h1> Chatbot </h1>", unsafe_allow_html=True)

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar - settings
with st.sidebar:
    st.markdown("## ⚙️ Settings")
    temperature = st.slider("Creativity (Temperature)", 0.0, 1.5, 0.7, 0.1)
    max_tokens = st.slider("Max Tokens", 50, 1000, 300, 50)

    st.markdown("---")
    st.markdown("🎤 **Speak to Chatbot**")
    audio = mic_recorder(
        start_prompt="🎙️ Start recording",
        stop_prompt="🛑 Stop recording",
        key="recorder"
    )

    # Handle mic input
    if audio:
        audio_path = "temp_audio.wav"
        with open(audio_path, "wb") as f:
            f.write(audio["bytes"])

        # Transcribe with Whisper-large-v3 (Groq)
        with open(audio_path, "rb") as f:
            transcription = groq_client.audio.transcriptions.create(
                file=f,
                model="whisper-large-v3"
            )
        text_input = transcription.text.strip()
        st.session_state.messages.append({"role": "user", "content": text_input})

# Display chat messages
for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.markdown(f"<div class='user-bubble'>🙋 {msg['content']}</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='assistant-bubble'>🤖 {msg['content']}</div>", unsafe_allow_html=True)

# Text input box
if prompt := st.chat_input("Type your message..."):
    st.session_state.messages.append({"role": "user", "content": prompt})

# Generate response if last message is user
if st.session_state.messages and st.session_state.messages[-1]["role"] == "user":
    prompt = st.session_state.messages[-1]["content"]

    with st.spinner("🤖 Thinking..."):
        response_container = st.empty()
        full_response = ""

        # Stream response from backend
        for chunk in generate_response(prompt, temperature=temperature, max_tokens=max_tokens, stream=True):
            full_response += chunk
            response_container.markdown(
                f"<div class='assistant-bubble'>🤖 {full_response}</div>", 
                unsafe_allow_html=True
            )

        # Save full response in chat history
        st.session_state.messages.append({"role": "assistant", "content": full_response})

        # Convert reply to speech
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmpfile:
                speech_file = tmpfile.name

            tts = gTTS(text=full_response, lang="en")
            tts.save(speech_file)
            st.audio(speech_file, format="audio/mp3")

        except Exception as e:
            st.warning(f"🔇 TTS failed: {e}")
