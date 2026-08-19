# 🤖 AI Robo Backend (Flask + Ollama)

## 📝 Overview
✨ **AI Generated** ✨

The **AI Robo** project is a powerful Voice Assistant backend designed specifically to serve an ESP32-S3-Zero hardware client. It acts as the "brain" of the robot, receiving raw audio streams and returning intelligent spoken responses.

Built with Python and Flask, this server orchestrates a complete offline AI pipeline:
1. **Speech-to-Text (STT):** Uses `faster-whisper` to accurately transcribe incoming PCM audio.
2. **Local LLM Inference:** Integrates with `langchain-ollama` (defaulting to Llama 3.1) to generate conversational responses without relying on cloud APIs.
3. **Text-to-Speech (TTS):** Uses `pyttsx3` to synthesize the LLM's text response back into a playable WAV audio file for the robot.

## 🛠️ Tech Stack
- **Type:** Python Backend Server / AI Orchestration
- **Key Components:** `server.py`
- **Integrations:** Flask, `faster-whisper`, `langchain-ollama`, `pyttsx3`

## ⚙️ Setup & Usage
- Ensure Python 3 is installed.
- Install the required dependencies: `pip install flask faster-whisper langchain-ollama pyttsx3`.
- ⚠️ **Ollama Setup:** Ensure [Ollama](https://ollama.com) is installed and the model is running (`ollama run llama3.1`).
- Run the server: `python server.py`. The backend will start on `http://0.0.0.0:5000`.
- The ESP32-S3-Zero client should be configured to POST PCM audio to the `/process_audio` endpoint.

---
<div align="center">
  <h3>Developed by <b>Pixio Innovation</b></h3>
  <p><i>Coded By Navii</i></p>
</div>
