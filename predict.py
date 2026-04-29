"""
predict.py — Brain Tumor Analysis Inference
============================================
Loads a model trained by train.py and runs it on new images.

Usage
-----
# Classify a single image:
    python predict.py --model models/checkpoints/brain_tumor_classify_final.keras \
                      --input path/to/image.jpg

# Classify a whole folder:
    python predict.py --model models/checkpoints/brain_tumor_classify_final.keras \
                      --input data/raw/kaggle_brain_tumor/glioma_tumor/

# Segment (U-Net) a single MRI image:
    python predict.py --model models/checkpoints/brain_tumor_segment_final.keras \
                      --input path/to/slice.jpg

# Override class names (if you didn't save them during training):
    python predict.py --model ... --input ... \
        --class-names glioma_tumor meningioma_tumor no_tumor pituitary_tumor
"""

import os, sys, json, argparse, warnings
from pathlib import Path

warnings.filterwarnings("ignore")
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ── Re-export custom objects so app.py can import them from one place ──
try:
    from train import (
        combined_loss, focal_dice_loss,
        dice_metric, iou_metric,
        sensitivity_metric, specificity_metric,
    )
except Exception:
    combined_loss = focal_dice_loss = None
    dice_metric = iou_metric = None
    sensitivity_metric = specificity_metric = None


# ══════════════════════════════════════════════════════════════════════════════
#  CLI
# ══════════════════════════════════════════════════════════════════════════════

def parse_args():
    p = argparse.ArgumentParser(description="Brain Tumor — Inference")
    p.add_argument("--model",       required=True, help="Path to .keras model")
    p.add_argument("--input",       required=True,
                   help="Image file or folder")
    p.add_argument("--output",      default="results",
                   help="Output folder (default: results/)")
    p.add_argument("--mode",        default="auto",
                   choices=["auto", "classify", "segment"],
                   help="Inference mode (default: auto)")
    p.add_argument("--img-size",    type=int, default=128,
                   help="Must match training img-size (default: 128)")
    p.add_argument("--threshold",   type=float, default=0.5,
                   help="Segmentation threshold (default: 0.5)")
    p.add_argument("--class-names", nargs="+", default=None,
                   help="Override class names for classifier output")
    return p.parse_args()


# ══════════════════════════════════════════════════════════════════════════════
#  HELPERS
# ══════════════════════════════════════════════════════════════════════════════

IMG_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}


def collect_images(input_path: str) -> list:
    p = Path(input_path)
    if p.is_file():
        if p.suffix.lower() in IMG_EXTS:
            return [p]
        sys.exit(f"\n❌  Not a supported image file: {p}\n"
                 f"   Supported: {IMG_EXTS}\n")
    if p.is_dir():
        paths = sorted(f for f in p.rglob("*") if f.suffix.lower() in IMG_EXTS)
        if not paths:
            sys.exit(f"\n❌  No images found in: {p}\n")
        return paths
    sys.exit(f"\n❌  Input not found: {p}\n")


def load_rgb(path: Path, size: int) -> np.ndarray:
    from PIL import Image
    img = Image.open(str(path)).convert("RGB").resize((size, size), Image.BILINEAR)
    return np.array(img, dtype=np.float32) / 255.0


def load_gray(path: Path, size: int) -> np.ndarray:
    from PIL import Image
    img = Image.open(str(path)).convert("L").resize((size, size), Image.BILINEAR)
    return (np.array(img, dtype=np.float32) / 255.0)[..., np.newaxis]


def infer_mode(model) -> str:
    """Rank-4 output → segmentation, rank-2 → classification."""
    return "segment" if len(model.output_shape) == 4 else "classify"


def load_class_names(model_path: str, override: list) -> list:
    """Try to load saved class names from training; fall back to generic names."""
    if override:
        return override

    # look for a JSON sitting next to the model
    model_dir  = Path(model_path).parent
    model_stem = Path(model_path).stem.replace("_classify_final", "").replace("_best", "")
    json_path  = model_dir / f"{model_stem}_class_names.json"

    if json_path.exists():
        with open(json_path) as f:
            names = json.load(f)
        print(f"  Class names loaded from: {json_path}")
        return names

    # common Kaggle 4-class names as a reasonable default
    default = ["glioma_tumor", "meningioma_tumor", "no_tumor", "pituitary_tumor"]
    print("  ⚠ Class names not found — using default Kaggle names.")
    print(f"     {default}")
    print("     Pass --class-names to override.")
    return default


# ══════════════════════════════════════════════════════════════════════════════
#  CLASSIFICATION INFERENCE
# ══════════════════════════════════════════════════════════════════════════════

def predict_classify(model, image_paths: list, img_size: int,
                     class_names: list, out_path: Path):

    is_binary  = (model.output_shape[-1] == 1)
    n_classes  = len(class_names)
    results    = []

    print(f"\n  Running classification on {len(image_paths)} image(s) …\n")

    for img_path in image_paths:
        arr  = load_rgb(img_path, img_size)
        raw  = model.predict(arr[np.newaxis], verbose=0)[0]

        if is_binary:
            prob_pos = float(raw[0])
            probs    = [round(1 - prob_pos, 4), round(prob_pos, 4)]
            pred_idx = int(prob_pos > 0.5)
        else:
            probs    = [round(float(v), 4) for v in raw]
            pred_idx = int(np.argmax(probs))

        label = class_names[pred_idx] if pred_idx < len(class_names) else f"Class_{pred_idx}"
        conf  = probs[pred_idx]

        result = {
            "file":            img_path.name,
            "predicted_class": label,
            "confidence":      conf,
            "probabilities":   {
                class_names[i] if i < len(class_names) else f"Class_{i}": probs[i]
                for i in range(min(len(probs), len(class_names)))
            }
        }
        results.append(result)

        # terminal output
        conf_bar = "█" * int(conf * 20)
        print(f"  {img_path.name:<40}  →  {label}  ({conf:.1%})  {conf_bar}")

        # ── save bar chart ──
        fig, axes = plt.subplots(1, 2, figsize=(11, 4))
        axes[0].imshow(arr); axes[0].axis("off")
        axes[0].set_title(img_path.name, fontsize=9)

        bar_labels = [class_names[i] if i < len(class_names) else f"C{i}"
                      for i in range(len(probs))]
        colors = ["#e74c3c" if i == pred_idx else "#3498db"
                  for i in range(len(probs))]
        axes[1].barh(bar_labels, probs, color=colors)
        axes[1].set_xlim(0, 1)
        axes[1].set_xlabel("Confidence")
        axes[1].set_title(f"Prediction: {label}  ({conf:.1%})")
        axes[1].grid(axis="x", alpha=0.3)
        for i, v in enumerate(probs):
            axes[1].text(v + 0.01, i, f"{v:.3f}", va="center", fontsize=9)

        plt.tight_layout()
        out_file = out_path / f"{img_path.stem}_result.png"
        plt.savefig(out_file, dpi=150, bbox_inches="tight"); plt.close()

    # ── JSON summary ──
    summary = out_path / "classification_results.json"
    with open(summary, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\n  Results saved → {out_path}/")
    print(f"  JSON summary  → {summary}")
    return results


# ══════════════════════════════════════════════════════════════════════════════
#  SEGMENTATION INFERENCE
# ══════════════════════════════════════════════════════════════════════════════

def predict_segment(model, image_paths: list, img_size: int,
                    threshold: float, out_path: Path):
    from PIL import Image as PILImage

    results = []
    print(f"\n  Running segmentation on {len(image_paths)} image(s) …\n")

    for img_path in image_paths:
        arr  = load_gray(img_path, img_size)                   # (H, W, 1)
        pred = model.predict(arr[np.newaxis], verbose=0)[0, ..., 0]  # (H, W)
        mask = (pred > threshold).astype(np.uint8)

        tumor_px  = int(mask.sum())
        total_px  = mask.size
        tumor_pct = round(100.0 * tumor_px / total_px, 3)

        result = {
            "file":               img_path.name,
            "tumor_pixels":       tumor_px,
            "total_pixels":       total_px,
            "tumor_coverage_pct": tumor_pct,
            "has_tumor":          tumor_px > 0,
            "mean_confidence":    round(float(pred[mask == 1].mean())
                                        if tumor_px > 0 else 0.0, 4),
        }
        results.append(result)

        status = f"⚠ TUMOR  {tumor_pct:.2f}%" if tumor_px > 0 else "✓ Clear"
        print(f"  {img_path.name:<40}  →  {status}")

        # ── 3-panel overlay ──
        fig, axes = plt.subplots(1, 3, figsize=(13, 4))

        axes[0].imshow(arr[..., 0], cmap="gray")
        axes[0].set_title("Input MRI"); axes[0].axis("off")

        axes[1].imshow(pred, cmap="hot", vmin=0, vmax=1)
        axes[1].set_title(f"Raw Prediction\n(max={pred.max():.2f})")
        axes[1].axis("off")

        axes[2].imshow(arr[..., 0], cmap="gray")
        axes[2].imshow(mask, cmap="Reds", alpha=0.55, vmin=0, vmax=1)
        axes[2].set_title(
            f"Overlay — {tumor_pct:.2f}% tumor" if tumor_px > 0 else "Overlay — No tumor"
        )
        axes[2].axis("off")

        fig.suptitle(img_path.name, fontsize=9, y=1.01)
        plt.tight_layout()
        out_file = out_path / f"{img_path.stem}_overlay.png"
        plt.savefig(out_file, dpi=150, bbox_inches="tight"); plt.close()

        # binary mask PNG
        PILImage.fromarray(mask * 255).save(
            out_path / f"{img_path.stem}_mask.png"
        )

    # ── JSON summary ──
    summary = out_path / "segmentation_results.json"
    with open(summary, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\n  Results saved → {out_path}/")
    print(f"  JSON summary  → {summary}")
    return results


# ══════════════════════════════════════════════════════════════════════════════
#  SINGLE-IMAGE INFERENCE (used by app.py)
# ══════════════════════════════════════════════════════════════════════════════

def predict_single(model, arr: np.ndarray, class_names: list) -> dict:
    """
    arr: float32 ndarray shape (H, W, 3), values in [0, 1].
    Returns dict with predicted_class, confidence, all_confidences.
    """
    raw = model.predict(arr[np.newaxis], verbose=0)[0]
    pred_idx = int(np.argmax(raw))
    predicted = (class_names[pred_idx]
                 if pred_idx < len(class_names) else f"Class_{pred_idx}")
    confidence = float(raw[pred_idx])
    all_conf = {
        (class_names[i] if i < len(class_names) else f"Class_{i}"): float(raw[i])
        for i in range(len(raw))
    }
    return {
        "predicted_class": predicted,
        "confidence": confidence,
        "all_confidences": all_conf,
    }


# ══════════════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════

def main():
    args = parse_args()

    print("\n" + "═"*60)
    print("  Brain Tumor Analysis — predict.py")
    print("═"*60)

    # ── load model ──
    if not Path(args.model).exists():
        sys.exit(f"\n❌  Model not found: {args.model}\n"
                 "   Train first with:  python train.py\n")

    import tensorflow as tf

    # register custom objects
    custom_objects = {}
    try:
        from train import (
            combined_loss, dice_metric, iou_metric,
            sensitivity_metric, specificity_metric,
        )
        custom_objects = {
            "combined_loss":      combined_loss,
            "focal_dice_loss":    combined_loss,
            "dice_metric":        dice_metric,
            "iou_metric":         iou_metric,
            "sensitivity_metric": sensitivity_metric,
            "specificity_metric": specificity_metric,
        }
    except Exception:
        print("  ℹ  train.py not importable — loading model without custom objects")

    print(f"\n  Loading model: {args.model}")
    model = tf.keras.models.load_model(
        args.model, custom_objects=custom_objects, compile=False
    )
    print(f"  Input  shape : {model.input_shape}")
    print(f"  Output shape : {model.output_shape}")

    # ── mode ──
    mode = args.mode if args.mode != "auto" else infer_mode(model)
    print(f"  Mode         : {mode}")

    # ── output folder ──
    out_path = Path(args.output); out_path.mkdir(parents=True, exist_ok=True)

    # ── collect images ──
    image_paths = collect_images(args.input)
    print(f"  Images found : {len(image_paths)}")

    # ── run ──
    if mode == "segment":
        predict_segment(model, image_paths, args.img_size,
                        args.threshold, out_path)
    else:
        class_names = load_class_names(args.model, args.class_names)
        predict_classify(model, image_paths, args.img_size,
                         class_names, out_path)

    print(f"\n  ✅  Done. All results in: {out_path}/\n")


if __name__ == "__main__":
    main()