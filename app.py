"""
app.py
------
Application web Flask pour la reconnaissance vocale multilingue,
la traduction et la synthèse vocale (TTS).
"""

from flask import Flask, render_template, request
import os
import subprocess
import imageio_ffmpeg
from services.speech_recognition import speech_to_text
from services.translation import translate_text
from services.language_id import load_models, identify_language
from services.tts import text_to_speech

app = Flask(__name__)

# Chargement unique des modèles GMM au démarrage du serveur (ultra-rapide !)
MODELS = load_models()

LANGUAGES = {
    "Arabic": "ar",
    "English": "en",
    "French": "fr",
    "German": "de",
    "Japanese": "ja"
}

LANG_TO_GOOGLE = {
    "Ar": "ar-EG",
    "En": "en-US",
    "Fr": "fr-FR",
    "Ge": "de-DE",
    "Ja": "ja-JP"
}

CODE_TO_LANG = {
    "Ar": "Arabic",
    "En": "English",
    "Fr": "French",
    "Ge": "German",
    "Ja": "Japanese"
}

def ensure_pcm_wav(input_path):
    base, _ = os.path.splitext(input_path)
    output_path = base + "_pcm.wav"
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    subprocess.run([
        ffmpeg_exe, "-y", "-i", input_path,
        "-ac", "1", "-ar", "16000", "-sample_fmt", "s16",
        output_path
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    return output_path

@app.route("/", methods=["GET", "POST"])
def index():
    result = {}

    if request.method == "POST":
        audio_file = request.files["audio"]
        target_lang = request.form["target_lang"]

        upload_dir = "static/uploads"
        os.makedirs(upload_dir, exist_ok=True)
        raw_path = os.path.join(upload_dir, audio_file.filename)
        audio_file.save(raw_path)

        wav_path = ensure_pcm_wav(raw_path)
        result["original_audio_path"] = wav_path

        # Détection instantanée avec les modèles préchargés
        predicted_lang, lang_scores = identify_language(wav_path, MODELS)
        predicted_lang_name = CODE_TO_LANG.get(predicted_lang, "Unknown")
        result["predicted_lang_name"] = predicted_lang_name
        result["lang_scores"] = lang_scores

        google_lang = LANG_TO_GOOGLE.get(predicted_lang, "en-US")

        # Reconnaissance vocale
        text = speech_to_text(wav_path, google_lang)
        result["original_text"] = text

        # Traduction rapide
        translated = translate_text(text, LANGUAGES[target_lang], predicted_lang)
        result["translated_text"] = translated

        # Synthèse vocale
        output_audio = f"static/outputs/output_{target_lang}.wav"
        os.makedirs(os.path.dirname(output_audio), exist_ok=True)
        text_to_speech(translated, LANGUAGES[target_lang], output_audio)
        result["audio_path"] = output_audio

    return render_template("index.html", languages=LANGUAGES, result=result)

if __name__ == "__main__":
    app.run(debug=True)