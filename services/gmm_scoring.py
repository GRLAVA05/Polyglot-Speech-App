"""
gmm_scoring.py
-------------------

Ce module gère le chargement des modèles GMM entraînés
et le calcul des scores de vraisemblance sur des caractéristiques audio.

Il est utilisé durant la phase de test pour :
- charger un modèle de langue
- évaluer un segment audio
- comparer plusieurs modèles entre eux
"""

# ======================================================
# Importation des bibliothèques nécessaires
# ======================================================

import joblib
import numpy as np


# ======================================================
# Chargement des modèles GMM
# ======================================================

def load_gmm(path):
    """
    Charge un modèle GMM sauvegardé sur le disque.

    Paramètre
    ---------
    path : str
        Chemin vers le fichier du modèle GMM (.gmm ou .joblib)

    Retour
    ------
    GaussianMixture
        Modèle GMM chargé en mémoire
    """
    return joblib.load(path)


# ======================================================
# Calcul du score de vraisemblance
# ======================================================

def score_model(gmm, features):
    """
    Calcule le score de vraisemblance moyenne d'un segment audio
    à partir d'un modèle GMM donné.

    Le score correspond à la log-vraisemblance moyenne
    des caractéristiques MFCC du segment.

    Paramètres
    ----------
    gmm : GaussianMixture
        Modèle GMM entraîné pour une langue donnée
    features : np.ndarray
        Matrice des caractéristiques audio (MFCC + delta)

    Retour
    ------
    float
        Score de vraisemblance (plus le score est élevé,
        plus le segment est compatible avec le modèle)
    """
    return gmm.score(features)
