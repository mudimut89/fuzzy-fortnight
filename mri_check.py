"""
mri_check.py — Quick MRI vs Non-MRI check on a single image.

Usage:
  python mri_check.py --image path/to/image.jpg
  python mri_check.py --image path/to/image.jpg --weights models/checkpoints/mri_classifier.keras
"""

import argparse
import numpy as np
import cv2
import os

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument('--image',   required=True, help='Path to image file')
    p.add_argument('--weights', default='models/checkpoints/mri_classifier.keras', help='Classifier weights')
    return p.parse_args()

def heuristic_mri_check(img_path):
    """Fast heuristic check before running the neural model."""
    img = cv2.imread(img_path, cv2.IMREAD_COLOR)
    if img is None:
        return False, 0.0

    b, g, r = cv2.split(img)
    rg_diff  = np.mean(np.abs(r.astype(int) - g.astype(int)))
    rb_diff  = np.mean(np.abs(r.astype(int) - b.astype(int)))
    is_gray  = (rg_diff < 15) and (rb_diff < 15)
    mean_val = np.mean(img)
    is_dark  = mean_val < 160

    score = 0.0
    if is_gray: score += 0.5
    if is_dark: score += 0.3
    if mean_val < 100: score += 0.2

    return (score >= 0.5), round(score, 2)

def preprocess(img_path, size=128):
    img = cv2.imread(img_path, cv2.IMREAD_COLOR)
    if img is None:
        raise FileNotFoundError(f"Cannot read: {img_path}")
    img = cv2.resize(img, (size, size))
    return img.astype(np.float32) / 255.0

if __name__ == '__main__':
    args = parse_args()

    print(f"\n  Checking: {args.image}")

    # Step 1: heuristic
    likely_mri, h_score = heuristic_mri_check(args.image)
    print(f"  Heuristic score: {h_score}  →  {'Likely MRI' if likely_mri else 'Unlikely MRI'}")

    # Step 2: neural classifier (if weights exist)
    if os.path.exists(args.weights):
        import tensorflow as tf
        model = tf.keras.models.load_model(args.weights, compile=False)
        img   = preprocess(args.image)
        prob  = float(model.predict(np.expand_dims(img, 0), verbose=0)[0][0])
        label = 'MRI scan' if prob > 0.5 else 'Not an MRI scan'
        print(f"  Neural confidence: {prob:.4f}  →  {label}")
    else:
        print(f"  No weights found at {args.weights} — skipping neural check.")
        print(f"  Train first: python train.py --data-dir data/raw")

    print()
