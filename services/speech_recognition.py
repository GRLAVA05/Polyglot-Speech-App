"""
speech_recognition.py
-------------------

Module de conversion audio → texte à partir de fichiers WAV.

Utilisation :
-------------
- Fonction principale : speech_to_text(wav_path, lang)
- Paramètres :
    - wav_path : chemin du fichier audio au format WAV
    - lang : code de langue ISO (ex : 'fr-FR' pour français, 'en-US' pour anglais)
- Retour :
    - Chaîne de caractères contenant le texte reconnu
    - Message d'erreur si audio non compris ou problème API

Dépendances :
-------------
- speech_recognition : pip install SpeechRecognition
- Google Web Speech API (via internet)
"""

# ======================================================
# Importation des bibliothèques
# ======================================================

import speech_recognition as sr


# ======================================================
# Fonction principale : Conversion audio → texte
# ======================================================

def speech_to_text(wav_path, lang='en-US'):
    """
    Convertit un fichier audio WAV en texte.

    Étapes :
    --------
    1. Charger le fichier WAV
    2. Extraire l'audio avec la bibliothèque speech_recognition
    3. Appeler l'API Google Speech Recognition
    4. Retourner le texte reconnu ou un message d'erreur

    Paramètres
    ----------
    wav_path : str
        Chemin vers le fichier WAV
    lang : str
        Code langue pour l'API Google (par défaut 'en-US')

    Retour
    ------
    str
        Texte reconnu ou message d'erreur
    """

    # Création d’un objet Recognizer
    r = sr.Recognizer()

    # Charger le fichier audio
    with sr.AudioFile(wav_path) as source:
        audio = r.record(source)  # Lire l'intégralité de l'audio

    # Tenter de reconnaître la parole via Google Speech API
    try:
        text = r.recognize_google(audio, language=lang)
        return text

    # Cas où la parole n'est pas reconnue
    except sr.UnknownValueError:
        return "[Audio non reconnu]"

    # Cas où l'API rencontre un problème (connexion, quota, etc.)
    except sr.RequestError as e:
        return f"[Erreur API: {e}]"
