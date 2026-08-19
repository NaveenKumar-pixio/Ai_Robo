# server.py  — Voice assistant backend for ESP32-S3-Zero project

from flask import Flask, request, send_file, jsonify
import io
import wave
import logging
import tempfile
import os

# ────────────────────────────────────────────────
# Import with helpful messages
try:
    from faster_whisper import WhisperModel
except ImportError:
    print("\nERROR: faster-whisper is not installed")
    print("      Run →  pip install faster-whisper\n")
    exit(1)

try:
    from langchain_ollama import OllamaLLM
except ImportError:
    print("\nERROR: langchain-ollama is not installed")
    print("      Run →  pip install langchain-ollama\n")
    exit(1)

import pyttsx3

# ────────────────────────────────────────────────
app = Flask(__name__)

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

# Global variables (loaded lazily)
whisper_model = None
llm = None
tts_engine = None

def lazy_load():
    global whisper_model, llm, tts_engine

    if whisper_model is None:
        logger.info("Loading faster-whisper (tiny model)...")
        whisper_model = WhisperModel(
            "tiny",                     # ← change to "base" or "small" if you want better accuracy
            device="cpu",               # "mps" on Apple Silicon if supported in your version
            compute_type="int8"
        )

    if llm is None:
        logger.info("Connecting to Ollama...")
        try:
            llm = OllamaLLM(model="llama3.1")   # ← CHANGE HERE to match what you ran: llama3, llama3.1, phi3, etc.
        except Exception as e:
            logger.error(f"Ollama connection failed: {e}")
            logger.error("→ Make sure Ollama is running:  ollama run llama3.1")
            raise

    if tts_engine is None:
        logger.info("Initializing pyttsx3 TTS...")
        tts_engine = pyttsx3.init()
        # Try nicer Mac voice
        voices = tts_engine.getProperty('voices')
        for v in voices:
            if "en" in v.id.lower() and "samantha" in v.id.lower():
                tts_engine.setProperty('voice', v.id)
                break
        tts_engine.setProperty('rate', 160)

lazy_load()  # Try to load once at startup

# ────────────────────────────────────────────────
def get_silence_wav(seconds=1.5):
    buffer = io.BytesIO()
    with wave.open(buffer, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(16000)
        w.writeframes(b'\x00\x00' * int(16000 * seconds))
    buffer.seek(0)
    return buffer

# ────────────────────────────────────────────────
@app.route('/process_audio', methods=['POST'])
def process_audio():
    if not request.data:
        return jsonify({"error": "Empty audio"}), 400

    pcm_data = request.data
    logger.info(f"Received {len(pcm_data)} bytes PCM")

    # PCM → WAV
    wav_io = io.BytesIO()
    with wave.open(wav_io, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(16000)
        wf.writeframes(pcm_data)
    wav_io.seek(0)

    # STT
    try:
        segments, _ = whisper_model.transcribe(
            wav_io,
            beam_size=5,
            language="en",
            vad_filter=True
        )
        query = " ".join(s.text.strip() for s in segments if s.text.strip()).strip()
        if not query:
            logger.info("No speech detected")
            return send_file(get_silence_wav(), mimetype='audio/wav')
        logger.info(f"→ Query: {query}")
    except Exception as e:
        logger.error(f"STT error: {e}")
        return send_file(get_silence_wav(2), mimetype='audio/wav')

    # LLM
    try:
        answer = llm.invoke(
            f"You are a friendly voice assistant. Answer concisely and naturally.\nUser: {query}"
        ).strip()
        logger.info(f"← Answer: {answer}")
        if not answer:
            answer = "Sorry, I don't know what to say."
    except Exception as e:
        logger.error(f"LLM error: {e}")
        answer = "Something went wrong on my side."

    # TTS → WAV file
    try:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tts_engine.save_to_file(answer, tmp.name)
            tts_engine.runAndWait()
            tmp_path = tmp.name

        response = send_file(tmp_path, mimetype='audio/wav', as_attachment=True)
        # Clean up after sending
        @response.call_on_close
        def cleanup():
            try:
                os.unlink(tmp_path)
            except:
                pass
        return response

    except Exception as e:
        logger.error(f"TTS error: {e}")
        return send_file(get_silence_wav(2), mimetype='audio/wav')


if __name__ == '__main__':
    logger.info("Starting server on http://0.0.0.0:5000")
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)