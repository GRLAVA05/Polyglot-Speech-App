"""
audio_processing.py
-------------------

Ce module contient toutes les fonctions liées au traitement du signal audio
dans le cadre du projet d'identification automatique de la langue.

Fonctionnalités principales :
- Extraction des caractéristiques MFCC
- Calcul des coefficients delta
- Détection et suppression automatique du silence
- Nettoyage des caractéristiques avant l'apprentissage et le test

Ce module est utilisé à la fois pour :
- l'entraînement des modèles GMM
- la phase de test sur des segments audio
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

# ======================================================
# Paramètres de suppression du silence
# ======================================================

# Seuil de confiance pour considérer une frame comme parole
CONFIDENCE_THRESHOLD = 0.99

# Nombre minimum de frames consécutives pour valider un segment de parole
MIN_SPEECH_FRAMES = 10


# ======================================================
# Fonctions utilitaires
# ======================================================

def filter_short_bursts(binary_mask, min_length):
    """
    Supprime les segments très courts (bruit) dans un masque binaire.

    Cette fonction permet d'éliminer les petites impulsions isolées
    qui peuvent apparaître lors de la détection de la parole.

    Paramètres
    ----------
    binary_mask : np.array (bool)
        Masque indiquant les frames de parole (True) et de silence (False)
    min_length : int
        Longueur minimale (en nombre de frames) pour qu'un segment soit conservé

    Retour
    ------
    np.array (bool)
        Masque binaire nettoyé
    """

    # Ajout de zéros au début et à la fin pour détecter les transitions
    padded = np.concatenate(([0], binary_mask, [0]))

    # Détection des changements parole / silence
    changes = np.abs(np.diff(padded))

    # Récupération des indices des segments continus
    ranges = np.where(changes == 1)[0].reshape(-1, 2)

    clean_mask = binary_mask.copy()

    # Suppression des segments trop courts
    for start, end in ranges:
        if (end - start) < min_length:
            clean_mask[start:end] = False

    return clean_mask


# ======================================================
# Traitement principal du signal audio
# ======================================================

def process_audio_data(samples, sr):
    """
    Pipeline principal de traitement audio.

    Étapes :
    1. Extraction des coefficients MFCC
    2. Calcul des coefficients delta
    3. Détection automatique du silence à l'aide d'un GMM à 2 composantes
    4. Nettoyage des caractéristiques finales

    Cette fonction est utilisée aussi bien pour :
    - l'apprentissage des modèles (fichiers complets)
    - le test (segments audio)

    Paramètres
    ----------
    samples : np.array
        Signal audio normalisé (mono)
    sr : int
        Fréquence d'échantillonnage du signal

    Retour
    ------
    np.ndarray ou None
        Matrice des caractéristiques MFCC + delta nettoyées
    """

    try:
        # Ignorer les signaux trop courts (moins de 0.5 seconde)
        if len(samples) < sr * 0.5:
            return None

        # Choix de la taille FFT selon la fréquence d'échantillonnage
        n_fft = 1024 if sr <= 16000 else 2048

        # --------------------------------------------------
        # Extraction des MFCC
        # --------------------------------------------------
        mfccs = psf.mfcc(
            samples,
            sr,
            numcep=13,
            nfft=n_fft,
            winfunc=np.hamming,
            appendEnergy=True
        )

        # Calcul des coefficients delta (variation temporelle)
        deltas = psf.delta(mfccs, 2)

        # Énergie logarithmique (utilisée pour détecter le silence)
        log_energy = mfccs[:, 0].reshape(-1, 1)

        # --------------------------------------------------
        # Détection du silence via un mini-GMM
        # --------------------------------------------------
        gmm_clean = GaussianMixture(
            n_components=2,        # parole / non-parole
            random_state=42,
            n_init=1
        )
        gmm_clean.fit(log_energy)

        # Identification de la composante correspondant à la parole
        speech_idx = np.argmax(gmm_clean.means_.ravel())

        # Probabilités d'appartenance à la classe "parole"
        probs = gmm_clean.predict_proba(log_energy)

        # Création du masque parole / silence
        mask = probs[:, speech_idx] > CONFIDENCE_THRESHOLD

        # Nettoyage du masque pour supprimer les segments trop courts
        clean_mask = filter_short_bursts(mask, MIN_SPEECH_FRAMES)

        # --------------------------------------------------
        # Construction des caractéristiques finales
        # --------------------------------------------------
        features_full = np.hstack((mfccs, deltas))
        features_cleaned = features_full[clean_mask]

        # Sécurité : si trop peu de frames après nettoyage
        if features_cleaned.shape[0] < 5:
            return features_full

        return features_cleaned

    except Exception:
        # En cas d'erreur, retourner None pour ignorer l'échantillon
        return None
