# NeuroScan AI — Brain Tumour Detection & Segmentation

A final-year university project web application for AI-assisted brain tumour classification from MRI scans.

## Quick Start

```bash
# 1. Install dependencies (inside your virtual environment)
pip install -r requirements.txt

# 2. Train the classification model
python train.py --mode classify \
    --data-dir data/raw/kaggle_brain_tumor \
    --epochs 50

# 3. Run the Flask web application
python app.py
# → Open http://127.0.0.1:5000 in your browser
```

## Project Structure

```
brain-tumor-segmentation/
├── app.py                  # Flask web application
├── train.py                # Training pipeline (classify + segment)
├── predict.py              # Inference script
├── auth.py                 # Auth helpers (login_required, hash_password)
├── models_db.py            # SQLite database layer
├── requirements.txt
├── data/
│   └── raw/
│       ├── kaggle_brain_tumor/   # Classification dataset
│       └── BraTS2023/            # Segmentation dataset (.nii.gz)
├── models/
│   └── checkpoints/              # Saved .keras models
├── results/
│   └── uploads/                  # Uploaded MRI images
├── instance/
│   └── brain_tumor.db            # SQLite database
├── templates/                    # Jinja2 HTML templates
└── static/                       # CSS and JavaScript
```

## Classification Classes

| Class | Description |
|-------|-------------|
| `glioma` | Glioma tumour |
| `meningioma` | Meningioma tumour |
| `pituitary` | Pituitary tumour |
| `no_tumor` | No tumour detected |

## Features

- User registration & login with session management
- Drag-and-drop MRI upload with client-side validation
- AI classification via MobileNetV2 (two-phase transfer learning)
- U-Net segmentation for BraTS data
- Confidence ring + class probability bars on result page
- Full analysis history with filtering and pagination
- JSON result download
- Demo mode when model is not yet trained

## Dataset

- **Classification**: [Kaggle Brain Tumour MRI Dataset](https://www.kaggle.com/datasets/masoudnickparvar/brain-tumor-mri-dataset)
- **Segmentation**: [BraTS 2023](https://www.synapse.org/#!Synapse:syn51156910/wiki/622343)

## Disclaimer

This tool is for **educational purposes only**. It is not a certified medical device and must not be used for clinical diagnosis or any medical decision-making. Always consult a qualified medical professional.
