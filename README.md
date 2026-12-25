# Projet Multilingue : Reconnaissance, Traduction et Synthèse Vocale

![Python](https://img.shields.io/badge/python-3.10+-blue)
![Flask](https://img.shields.io/badge/flask-2.2-green)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

---

## Description

Ce projet est une **application web multilingue** qui combine plusieurs composants d’intelligence artificielle et de traitement du signal :

1. **Identification de la langue parlée** dans un fichier audio à l’aide de modèles **GMM (Gaussian Mixture Models)**.  
2. **Reconnaissance vocale** (Speech-to-Text) via Google Speech Recognition.  
3. **Traduction du texte** dans une langue cible choisie.  
4. **Synthèse vocale** (Text-to-Speech) du texte traduit.

Le projet est structuré pour inclure **l’entraînement et l’évaluation des modèles** ainsi qu’une **interface web interactive**.

---

## Structure du projet

.
├── app.py # Application Flask principale <br>
├── requirements.txt # Dépendances Python <br>
├── services/ # Scripts utilitaires <br>
│ ├── audio_processing.py # Traitement audio et extraction de features (MFCC, silences) <br>
│ ├── gmm_scoring.py # Chargement et scoring des modèles GMM <br>
│ ├── language_id.py # Identification de la langue via GMM <br>
│ ├── speech_recognition.py # Conversion audio → texte <br>
│ ├── translation.py # Traduction du texte <br>
│ └── tts.py # Conversion texte → audio <br>
├── models/ # Modèles pré-entraînés GMM <br>
│ └── langue_models/ <br>
├── entrain_models/ # Notebooks d'entraînement et évaluation <br>
│ ├── speaker_script.ipynb # Notebook pour entraînement des modèles GMM pour les locuteurs <br>
│ └── language_script.ipynb # Notebook pour entraînement et évaluation des modèles de langue <br>
├── static/ <br>
│ ├── uploads/ # Fichiers audio uploadés <br>
│ └── outputs/ # Fichiers audio générés par TTS <br>
├── templates/ <br>
│ └── index.html # Interface web HTML pour Flask <br>
└── README.md <br>




---

## Notebooks d’entraînement et d’évaluation (`entrain_models`)

### `speaker_script.ipynb`
- Préparation des données audio pour chaque locuteur.
- Extraction des **features audio** (MFCC + deltas).
- Entraînement de modèles **GMM** pour identifier les locuteurs.
- Sauvegarde des modèles entraînés pour usage ultérieur.

### `language_script.ipynb`
- Préparation des données audio pour chaque langue.
- Extraction des **features audio** (MFCC + deltas) et suppression des silences.
- Entraînement des modèles **GMM** pour identification de langue.
- Évaluation des modèles sur différentes durées de clips audio (5s, 10s, 15s).
- Génération de **rapports détaillés** et matrices de confusion.

> Ces notebooks permettent de reproduire l’entraînement et la validation des modèles avant de les utiliser dans l’application Flask.

---

## Modules Python (`services/`)

### `audio_processing.py`
- Extraction des **MFCC** et des deltas pour chaque fichier audio.
- Détection et suppression des silences via un mini-GMM.
- Nettoyage des features audio pour un entraînement précis des modèles.

### `gmm_scoring.py`
- Chargement des modèles GMM pré-entraînés.  
- Calcul du score d’un modèle sur un ensemble de features pour la détection de langue ou de locuteur.

### `language_id.py`
- Pipeline d’identification de la langue parlée :  
  1. GMM 64 composants → Top-2 langues candidates.  
  2. GMM 512 composants → Sélection finale avec fusion pondérée.

### `speech_recognition.py`
- Conversion de l’audio en texte via Google Speech Recognition.

### `translation.py`
- Traduction du texte détecté vers une langue cible via **GoogleTranslator**.

### `tts.py`
- Conversion du texte en audio via **gTTS**.
- Génération d’un fichier WAV/MP3 pour écoute.

---

## Application Web (`app.py`)

- Interface Flask pour l’utilisateur :  
  - Upload de fichiers audio.  
  - Détection automatique de la langue.  
  - Reconnaissance vocale en texte.  
  - Traduction vers la langue cible.  
  - Génération d’un fichier audio du texte traduit.
- Convertit automatiquement tous les fichiers audio en **WAV PCM 16kHz mono**.
- Gestion dynamique des modèles GMM pour l’identification de la langue.

---

## Installation

1. **Cloner le dépôt :**

```bash
git clone https://github.com/votre-utilisateur/votre-projet.git
cd votre-projet
```

2. **Créer un environnement virtuel :**

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```


3. **Installer les dépendances :**

```bash
pip install -r requirements.txt
```


4. **Installer FFmpeg pour pydub :** https://ffmpeg.org/download.html

---

## Lancer l’application

```bash
python app.py
```
- Accéder à l’interface web : http://127.0.0.1:5000/
- Upload d’un fichier audio → Choisir la langue cible → Visualiser la transcription, traduction et fichier audio généré.

---

## Méthodologie

1. Prétraitement audio : Conversion WAV PCM, extraction MFCC + deltas.

2. Suppression des silences pour garder uniquement la parole.

3. Identification de langue :

    - GMM 64 composants pour sélectionner les 2 meilleures langues candidates.

    - GMM 512 composants pour validation et fusion pondérée.

4. Reconnaissance vocale via Google Speech Recognition.

5. Traduction du texte détecté vers la langue cible.

6. Synthèse vocale du texte traduit.


---

## Technologies utilisées

- Python 3.10+
- Flask
- pydub
- gTTS
- speech_recognition
- deep_translator
- scikit-learn (GaussianMixture)
- python_speech_features
- NumPy, pandas
- HTML/CSS pour l’interface

---

## Licence

Ce projet est sous licence MIT.

