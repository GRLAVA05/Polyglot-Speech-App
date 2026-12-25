"""
tts.py
-------------------


Module de synthèse vocale utilisant l'API Google Text-to-Speech (gTTS).

Fonctionnalité :
----------------
- Convertit un texte en audio (fichier .mp3 ou .wav selon l'extension du fichier de sortie)
- Permet de spécifier la langue du texte

Dépendances :
-------------
- gTTS : pip install gTTS
- Connexion Internet requise pour utiliser le service Google TTS
"""

# ======================================================
# Importation des bibliothèques
# ======================================================
import os
from gtts import gTTS


# ======================================================
# Fonction principale : Conversion texte → audio
# ======================================================

def text_to_speech(text, lang, output_path):
    """
    Convertit un texte en fichier audio (TTS) et le sauvegarde.

    Paramètres
    ----------
    text : str
        Texte à convertir en audio.
    lang : str
        Code de langue pour la synthèse vocale (ex: 'fr' pour français, 'en' pour anglais).
    output_path : str
        Chemin complet du fichier audio de sortie (ex: "outputs/audio.mp3").

    Comportement
    ------------
    - Crée automatiquement le dossier de sortie si nécessaire.
    - Utilise gTTS pour générer le fichier audio.
    """

    # --- Crée le dossier de sortie si inexistant ---
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # --- Génération de l'audio avec gTTS ---
    tts = gTTS(text=text, lang=lang)

    # --- Sauvegarde du fichier audio ---
    tts.save(output_path)
