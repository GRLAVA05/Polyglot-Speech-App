import os
import glob
import warnings
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.io import wavfile
from joblib import Parallel, delayed
from sklearn.mixture import GaussianMixture
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

from services.audio_processing import process_audio_data
from services.language_id import load_models, identify_language

warnings.filterwarnings("ignore")

LANGUAGES = ['Arabic', 'French', 'English', 'German', 'Japanese']
BASE_DIR = 'dataset'
MODELS_ROOT = os.path.join('models', 'langue_models')
COMPONENTS_LIST = [64, 512]
SEED = 42
N_JOBS = 4

def extract_features_from_file(filepath):
    try:
        sr, samples = wavfile.read(filepath)
        if samples.ndim > 1:
            samples = samples[:, 0]
        if samples.dtype == np.int16:
            samples = samples.astype(np.float64) / 32768.0
        elif samples.dtype == np.int32:
            samples = samples.astype(np.float64) / 2147483648.0
        return process_audio_data(samples, sr)
    except Exception:
        return None

if __name__ == "__main__":
    print("==================================================")
    print("   ENTRAÎNEMENT DES MODÈLES GMM (64 & 512)        ")
    print("==================================================")

    train_data = {}
    test_data = {}

    # 1. Préparation Train (80%) / Test (20%)
    for lang in LANGUAGES:
        files = sorted(glob.glob(os.path.join(BASE_DIR, lang, "*.wav")))
        train_files, test_files = train_test_split(files, test_size=0.2, random_state=SEED)
        
        print(f"\n[{lang}] Extraction MFCC sur {len(train_files)} fichiers train...")
        feats = Parallel(n_jobs=N_JOBS)(delayed(extract_features_from_file)(f) for f in train_files)
        valid_feats = [f for f in feats if f is not None]
        train_data[lang] = np.vstack(valid_feats)
        test_data[lang] = test_files

    # 2. Entraînement des GMM 64 et GMM 512
    for n_comp in COMPONENTS_LIST:
        comp_dir = os.path.join(MODELS_ROOT, f"{n_comp}_GMM")
        os.makedirs(comp_dir, exist_ok=True)
        print(f"\n--- Entraînement GMM-{n_comp} ---")

        for lang in LANGUAGES:
            abbr = lang[:2]  # Ar, Fr, En, Ge, Ja
            model_path = os.path.join(comp_dir, f"{abbr}_{n_comp}.gmm")
            
            gmm = GaussianMixture(n_components=n_comp, covariance_type='diag', random_state=SEED, n_init=2)
            gmm.fit(train_data[lang])
            joblib.dump(gmm, model_path)
            print(f"   [+] Modèle sauvegardé : {model_path}")

    # 3. Évaluation et Matrice de Confusion
    print("\n--- Évaluation sur les fichiers de Test (100 fichiers) ---")
    models = load_models(components=(64, 512))

    y_true, y_pred = [], []
    for lang in LANGUAGES:
        expected_abbr = lang[:2]
        for f in test_data[lang]:
            pred_abbr, _ = identify_language(f, models)
            y_true.append(expected_abbr)
            y_pred.append(pred_abbr)

    abbrs = [l[:2] for l in LANGUAGES]
    print("\nRapport de Classification :")
    print(classification_report(y_true, y_pred, target_names=LANGUAGES))

    os.makedirs("Experiment_Results", exist_ok=True)
    cm = confusion_matrix(y_true, y_pred, labels=abbrs)
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=LANGUAGES, yticklabels=LANGUAGES)
    plt.title('Matrice de Confusion - Identification de Langue (GMM 64 + 512)')
    plt.ylabel('Vraie Langue')
    plt.xlabel('Langue Prédite')
    plt.savefig("Experiment_Results/Confusion_Matrix.png", bbox_inches='tight', dpi=300)
    print("\n[+] TERMINÉ ! Matrice de confusion sauvegardée dans : Experiment_Results/Confusion_Matrix.png")