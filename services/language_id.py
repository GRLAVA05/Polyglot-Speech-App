"""
language_id.py
-------------------

Ce module implémente la reconnaissance automatique de langue
à partir d’un fichier audio WAV.

Principe général :
1. Charger des modèles GMM entraînés pour différentes langues
2. Extraire les caractéristiques audio (MFCC + deltas)
3. Effectuer une identification en deux étapes :
   - GMM 64 composantes (pré-sélection)
   - GMM 512 composantes (raffinement)
4. Fusionner les scores pour prendre la décision finale
"""

# ======================================================
# Importation des bibliothèques nécessaires
# ======================================================

import os
import joblib
import numpy as np
from sklearn.mixture import GaussianMixture
import python_speech_features as psf
from pydub import AudioSegment

# Fonctions de prétraitement audio (MFCC, suppression du silence, etc.)
from services.audio_processing import *


# ======================================================
# Définition des chemins du projet
# ======================================================

# Chemin absolu du dossier contenant ce fichier
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Dossier racine des modèles de langue
MODELS_BASE = os.path.join(
    BASE_DIR,
    "..",
    "models",
    "langue_models"
)


# ======================================================
# Chargement des modèles GMM
# ======================================================

def load_models(components=(64, 512)):
    """
    Charge les modèles GMM de langues pour différentes tailles
    de mélanges (ex : 64 et 512 composantes).

    Paramètres
    ----------
    components : tuple
        Liste des nombres de composantes GMM à charger

    Retour
    ------
    dict
        Dictionnaire structuré comme suit :
        {
            64:  { "French": GMM, "German": GMM, ... },
            512: { "French": GMM, "German": GMM, ... }
        }
    """
    models = {}

    for comp in components:
        comp_dir = os.path.join(MODELS_BASE, f"{comp}_GMM")

        # Vérification de l’existence du dossier
        if not os.path.exists(comp_dir):
            raise FileNotFoundError(f"Missing model directory: {comp_dir}")

        models[comp] = {}

        # Chargement des modèles .gmm
        for file in os.listdir(comp_dir):
            if file.endswith(".gmm"):
                lang = file.split("_")[0]  # Nom de la langue
                models[comp][lang] = joblib.load(
                    os.path.join(comp_dir, file)
                )

    return models


# ======================================================
# Identification de la langue d’un fichier audio
# ======================================================

def identify_language(wav_path, models):
    """
    Identifie la langue parlée dans un fichier audio WAV.

    La décision est réalisée en deux étapes :
    - Étape 1 : évaluation avec GMM 64 composantes (rapide)
    - Étape 2 : raffinement avec GMM 512 composantes (précis)
    - Fusion pondérée des scores

    Paramètres
    ----------
    wav_path : str
        Chemin vers le fichier audio WAV
    models : dict
        Modèles GMM chargés via la fonction load_models()

    Retour
    ------
    predicted_language : str
        Langue prédite
    final_scores : dict
        Scores finaux des langues candidates
    """

    # --------------------------------------------------
    # Chargement et normalisation de l’audio
    # --------------------------------------------------

    audio = AudioSegment.from_wav(wav_path)

    # Conversion en mono si nécessaire
    if audio.channels > 1:
        audio = audio.set_channels(1)

    # Conversion en tableau numpy
    samples = np.array(audio.get_array_of_samples())

    # Normalisation selon la profondeur des échantillons
    if audio.sample_width == 2:
        samples = samples / 32768.0
    elif audio.sample_width == 4:
        samples = samples / 2147483648.0

    # --------------------------------------------------
    # Extraction des caractéristiques audio
    # --------------------------------------------------

    features = process_audio_data(samples, audio.frame_rate)

    if features is None:
        return None, {}

    # --------------------------------------------------
    # Étape 1 : Scoring avec GMM 64 composantes
    # --------------------------------------------------

    scores_64 = {
        lang: model.score(features)
        for lang, model in models[64].items()
    }

    # Sélection des 2 langues les plus probables
    top_langs = sorted(
        scores_64,
        key=scores_64.get,
        reverse=True
    )[:2]

    # --------------------------------------------------
    # Étape 2 : Raffinement avec GMM 512 composantes
    # --------------------------------------------------

    scores_512 = {}

    for lang in top_langs:
        if lang in models[512]:
            scores_512[lang] = models[512][lang].score(features)
        else:
            # Sécurité si un modèle est manquant
            scores_512[lang] = -np.inf

    # --------------------------------------------------
    # Fusion pondérée des scores
    # --------------------------------------------------

    final_scores = {
        lang: 0.4 * scores_64[lang] + 0.6 * scores_512[lang]
        for lang in top_langs
    }

    # Décision finale
    predicted = max(final_scores, key=final_scores.get)

    return predicted, final_scores
