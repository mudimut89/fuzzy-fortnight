"""
train.py — Brain Tumor Segmentation & Classification
=====================================================
Targets this exact project structure:

    data/
      raw/
        BraTS2023/              ← segmentation (NIfTI .nii.gz)
        kaggle_brain_tumor/     ← classification (JPG/PNG, 4 class sub-folders)
      BraTS-GLI/                ← extra BraTS variant (also usable)
      BraTS-MEN/
      BraTS-MET/
      BraTS-PED/
      BraTS-SSA/

Usage
-----
# Auto-detect from data/raw (tries Kaggle first, then BraTS):
    python train.py

# Explicit classification on Kaggle images:
    python train.py --mode classify --data-dir data/raw/kaggle_brain_tumor

# Explicit segmentation on BraTS2023:
    python train.py --mode segment --data-dir data/raw/BraTS2023

# Use one of the other BraTS variants (e.g. glioma):
    python train.py --mode segment --data-dir data/BraTS-GLI

# Quick debug (small run to verify everything works):
    python train.py --mode classify --data-dir data/raw/kaggle_brain_tumor \
                    --epochs 3 --limit 40 --img-size 64
"""

import os, sys, json, argparse, warnings
from pathlib import Path

warnings.filterwarnings("ignore")
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# ══════════════════════════════════════════════════════════════════════════════
#  CLI
# ══════════════════════════════════════════════════════════════════════════════

def parse_args():
    p = argparse.ArgumentParser(
        description="Brain Tumor Trainer  (classify | segment)"
    )
    # ── paths ──
    p.add_argument("--data-dir",   type=str,   default=None,
        help="Data directory. Default: auto-resolved from project root.")
    p.add_argument("--output-dir", type=str,   default="models/checkpoints",
        help="Where to save model & plots (default: models/checkpoints)")
    p.add_argument("--model-name", type=str,   default="brain_tumor",
        help="Prefix for saved files (default: brain_tumor)")

    # ── pipeline ──
    p.add_argument("--mode",       type=str,   default="auto",
        choices=["auto", "classify", "segment"],
        help="Pipeline mode (default: auto)")

    # ── image / training ──
    p.add_argument("--img-size",   type=int,   default=128)
    p.add_argument("--epochs",     type=int,   default=50)
    p.add_argument("--batch-size", type=int,   default=16)
    p.add_argument("--lr",         type=float, default=1e-4)
    p.add_argument("--dropout",    type=float, default=0.3)
    p.add_argument("--val-split",  type=float, default=0.15)
    p.add_argument("--test-split", type=float, default=0.15)
    p.add_argument("--patience",   type=int,   default=10)
    p.add_argument("--augment",    action="store_true", default=True)

    # ── BraTS specific ──
    p.add_argument("--modalities", type=str,   nargs="+", default=["t1c"],
        help="BraTS modalities to load, e.g. t1c t2 flair  (default: t1c)")

    # ── debug ──
    p.add_argument("--limit",      type=int,   default=None,
        help="Cap number of samples (handy for quick tests)")

    return p.parse_args()


# ══════════════════════════════════════════════════════════════════════════════
#  AUTO-RESOLVE DATA DIRECTORY
# ══════════════════════════════════════════════════════════════════════════════

# Known sub-paths inside the project, ordered by preference
_KAGGLE_CANDIDATES = [
    "data/raw/kaggle_brain_tumor",
    "data/raw/kaggle_brain_tumor_mri",
    "data/raw/Brain_Tumor_MRI_Dataset",
]
_BRATS_CANDIDATES = [
    "data/raw/BraTS2023",
    "data/BraTS-GLI",
    "data/BraTS-MEN",
    "data/BraTS-MET",
    "data/BraTS-PED",
    "data/BraTS-SSA",
]


def _find_project_root() -> Path:
    """Walk up from script location until we find a 'data' folder."""
    here = Path(__file__).resolve().parent
    for candidate in [here, here.parent, here.parent.parent]:
        if (candidate / "data").is_dir():
            return candidate
    return here   # fallback


def resolve_data_dir(requested: str | None, mode: str) -> tuple[str, str]:
    """
    Returns (data_dir, resolved_mode).
    If requested is None, scan the project to find a valid directory.
    """
    root = _find_project_root()

    if requested:
        p = Path(requested)
        if not p.exists():
            sys.exit(
                f"\n❌  Data directory not found: {requested}\n"
                f"   Check the path and try again.\n"
            )
        # auto-detect mode from content if still 'auto'
        if mode == "auto":
            mode = _sniff_mode(p)
        return str(p), mode

    # ── no path given → scan project ──────────────────────────────
    if mode in ("auto", "classify"):
        for rel in _KAGGLE_CANDIDATES:
            p = root / rel
            if p.exists() and _has_images(p):
                print(f"  Auto-found Kaggle dataset: {p}")
                return str(p), "classify"

    if mode in ("auto", "segment"):
        for rel in _BRATS_CANDIDATES:
            p = root / rel
            if p.exists() and _has_nifti(p):
                print(f"  Auto-found BraTS dataset: {p}")
                return str(p), "segment"

    sys.exit(
        "\n❌  Could not find a dataset automatically.\n"
        "   Please pass --data-dir explicitly, e.g.:\n"
        "     python train.py --data-dir data/raw/kaggle_brain_tumor\n"
        "     python train.py --data-dir data/raw/BraTS2023\n"
    )


def _has_images(p: Path) -> bool:
    return any(p.rglob("*.jpg")) or any(p.rglob("*.png"))

def _has_nifti(p: Path) -> bool:
    return any(p.rglob("*.nii*"))

def _sniff_mode(p: Path) -> str:
    if _has_nifti(p):
        return "segment"
    if _has_images(p):
        return "classify"
    sys.exit(f"\n❌  No recognisable files (.jpg/.png or .nii.gz) in: {p}\n")


# ══════════════════════════════════════════════════════════════════════════════
#  CLASSIFICATION PIPELINE
# ══════════════════════════════════════════════════════════════════════════════

def _find_leaf_class_dirs(root: Path) -> list[Path]:
    """Find leaf directories that contain images (skip intermediate folders like Training/Testing)."""
    leafs = []
    for d in sorted(root.rglob("*")):
        if d.is_dir() and _has_images(d):
            # skip intermediate folders whose children also contain images
            has_img_child = any((c.is_dir() and _has_images(c)) for c in d.iterdir())
            if not has_img_child:
                leafs.append(d)
    return leafs


def load_kaggle_dataset(data_dir: str, img_size: int, limit=None):
    """
    Load images from sub-folders (each sub-folder = one class).
    Handles the standard Kaggle 4-class layout:
        glioma_tumor/  meningioma_tumor/  no_tumor/  pituitary_tumor/
    as well as nested layouts (Training/glioma_tumor/, Testing/glioma_tumor/)
    where same-named folders from different splits are merged into one class.
    """
    from PIL import Image
    from collections import defaultdict

    root = Path(data_dir)
    class_dirs = _find_leaf_class_dirs(root)

    if not class_dirs:
        # Images might be directly in root
        if _has_images(root):
            class_dirs = [root]
        else:
            sys.exit(
                f"\n❌  No image sub-folders found in: {data_dir}\n"
                "   Expected layout:\n"
                "     data/raw/kaggle_brain_tumor/glioma_tumor/*.jpg\n"
                "     data/raw/kaggle_brain_tumor/meningioma_tumor/*.jpg\n"
                "     data/raw/kaggle_brain_tumor/no_tumor/*.jpg\n"
                "     data/raw/kaggle_brain_tumor/pituitary_tumor/*.jpg\n"
                "   Or nested:\n"
                "     data/raw/kaggle_brain_tumor/Training/glioma_tumor/*.jpg\n"
            )

    # Group directories by class name so that Training/glioma + Testing/glioma
    # become one class rather than two separate 8-class outputs.
    name_to_dirs = defaultdict(list)
    for d in class_dirs:
        name_to_dirs[d.name].append(d)

    class_names = sorted(name_to_dirs.keys())
    print(f"  Classes ({len(class_names)}): {class_names}")

    images, labels = [], []

    for idx, cls_name in enumerate(class_names):
        dirs = name_to_dirs[cls_name]
        all_paths = []
        for cls_dir in dirs:
            all_paths += (
                list(cls_dir.rglob("*.jpg")) +
                list(cls_dir.rglob("*.jpeg")) +
                list(cls_dir.rglob("*.png"))
            )
        if limit:
            per_class = max(1, limit // len(class_names))
            all_paths = all_paths[:per_class]

        for p in all_paths:
            try:
                img = (Image.open(p).convert("RGB")
                       .resize((img_size, img_size), Image.BILINEAR))
                images.append(np.array(img, dtype=np.float32) / 255.0)
                labels.append(idx)
            except Exception as e:
                print(f"  ⚠ Skipping {p.name}: {e}")

        src = f"{len(dirs)} folder(s)" if len(dirs) > 1 else dirs[0].name
        print(f"    {cls_name}: {len(all_paths)} images loaded  ({src})")

    if not images:
        sys.exit(f"\n❌  Loaded 0 images from {data_dir}. Check your files.\n")

    X = np.array(images, dtype=np.float32)
    y = np.array(labels, dtype=np.int32)
    print(f"  Total: {len(X)} images  shape={X.shape}")
    return X, y, class_names


def build_cnn(img_size: int, num_classes: int, dropout: float):
    """MobileNetV2 transfer-learning classifier (returns model, base_model)."""
    import tensorflow as tf
    from tensorflow.keras import layers

    base = tf.keras.applications.MobileNetV2(
        input_shape=(img_size, img_size, 3),
        include_top=False,
        weights="imagenet",
    )
    base.trainable = False  # Phase 1: frozen

    inp = layers.Input(shape=(img_size, img_size, 3))
    # MobileNetV2 expects inputs in [-1, 1]
    x = layers.Rescaling(scale=2.0, offset=-1.0)(inp)
    x = base(x, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dense(256, activation="relu")(x)
    x = layers.Dropout(dropout)(x)

    if num_classes == 2:
        out = layers.Dense(1, activation="sigmoid")(x)
    else:
        out = layers.Dense(num_classes, activation="softmax")(x)

    return tf.keras.Model(inp, out, name="brain_tumor_mobilenet"), base


def train_classifier(args, data_dir: str):
    import tensorflow as tf

    print("\n" + "═"*60)
    print("  PIPELINE: Classification")
    print("═"*60)

    X, y, class_names = load_kaggle_dataset(data_dir, args.img_size, args.limit)
    num_classes = len(class_names)

    # ── split ──
    n       = len(X)
    n_test  = max(1, int(n * args.test_split))
    n_val   = max(1, int(n * args.val_split))
    n_train = n - n_val - n_test

    rng = np.random.default_rng(42)
    idx = rng.permutation(n)
    X_tr, y_tr = X[idx[:n_train]],            y[idx[:n_train]]
    X_va, y_va = X[idx[n_train:n_train+n_val]], y[idx[n_train:n_train+n_val]]
    X_te, y_te = X[idx[n_train+n_val:]],      y[idx[n_train+n_val:]]
    print(f"\n  Split → Train {len(X_tr)}  Val {len(X_va)}  Test {len(X_te)}")

    # ── datasets ──
    AUTOTUNE = tf.data.AUTOTUNE

    if args.augment:
        aug = tf.keras.Sequential([
            tf.keras.layers.RandomFlip("horizontal"),
            tf.keras.layers.RandomFlip("vertical"),
            tf.keras.layers.RandomRotation(0.15),
            tf.keras.layers.RandomZoom(0.1),
            tf.keras.layers.RandomContrast(0.15),
            tf.keras.layers.RandomBrightness(0.15),
            tf.keras.layers.RandomTranslation(0.1, 0.1),
        ], name="aug")
        @tf.function
        def augment_fn(x, y):
            return aug(x, training=True), y
        train_ds = (tf.data.Dataset.from_tensor_slices((X_tr, y_tr))
                    .shuffle(2000).batch(args.batch_size)
                    .map(augment_fn, num_parallel_calls=AUTOTUNE)
                    .prefetch(AUTOTUNE))
    else:
        train_ds = (tf.data.Dataset.from_tensor_slices((X_tr, y_tr))
                    .shuffle(2000).batch(args.batch_size).prefetch(AUTOTUNE))

    val_ds = (tf.data.Dataset.from_tensor_slices((X_va, y_va))
              .batch(args.batch_size).prefetch(AUTOTUNE))

    # ── class weights to handle imbalance ──
    from sklearn.utils.class_weight import compute_class_weight
    cw_arr = compute_class_weight("balanced", classes=np.unique(y_tr), y=y_tr)
    class_weight = dict(enumerate(cw_arr))
    print(f"  Class weights: {class_weight}")

    # ── model ──
    model, base_model = build_cnn(args.img_size, num_classes, args.dropout)
    model.summary()

    loss = ("binary_crossentropy" if num_classes == 2
            else "sparse_categorical_crossentropy")

    out_path = Path(args.output_dir); out_path.mkdir(parents=True, exist_ok=True)

    # ── Phase 1: frozen base, train classifier head ──
    model.compile(
        optimizer=tf.keras.optimizers.Adam(args.lr),
        loss=loss, metrics=["accuracy"]
    )
    cbs_p1 = _make_callbacks(out_path, args.model_name, 6,
                              monitor="val_accuracy", mode="max")
    print("\n  Phase 1: training classifier head (base frozen) …")
    h1 = model.fit(train_ds, validation_data=val_ds,
                   epochs=args.epochs, callbacks=cbs_p1,
                   class_weight=class_weight, verbose=1)

    # ── Phase 2: unfreeze last 30 layers, fine-tune ──
    base_model.trainable = True
    for layer in base_model.layers[:-30]:
        layer.trainable = False
    model.compile(
        optimizer=tf.keras.optimizers.Adam(5e-6),
        loss=loss, metrics=["accuracy"]
    )
    cbs_p2 = _make_callbacks(out_path, args.model_name + "_ft", 12,
                              monitor="val_accuracy", mode="max")
    print("\n  Phase 2: fine-tuning last 30 layers …")
    h2 = model.fit(train_ds, validation_data=val_ds,
                   epochs=args.epochs, callbacks=cbs_p2,
                   class_weight=class_weight, verbose=1)

    # merge histories for plotting
    class _MergedHist:
        def __init__(self, h1, h2):
            self.history = {}
            for k in h1.history:
                self.history[k] = h1.history[k] + h2.history.get(k, [])
    history = _MergedHist(h1, h2)

    # ── evaluate ──
    print("\n  Evaluating on test set …")
    preds_raw = model.predict(X_te, verbose=0)
    if num_classes == 2:
        y_pred = (preds_raw.ravel() > 0.5).astype(int)
    else:
        y_pred = np.argmax(preds_raw, axis=1)

    _eval_classifier(y_te, y_pred, class_names, out_path, args.model_name)
    _plot_history(history, out_path, args.model_name, metric="accuracy")

    # ── save ──
    final = out_path / f"{args.model_name}_classify_final.keras"
    model.save(final)
    print(f"\n  ✅  Model saved → {final}")

    # save class names for predict.py and app.py
    with open(out_path / f"{args.model_name}_class_names.json", "w") as f:
        json.dump(class_names, f)


# ══════════════════════════════════════════════════════════════════════════════
#  SEGMENTATION PIPELINE
# ══════════════════════════════════════════════════════════════════════════════

def load_brats_dataset(data_dir: str, img_size: int,
                        modalities: list, limit=None):
    """
    Load BraTS NIfTI slices.
    Handles both flat structure (all .nii.gz in one folder)
    and nested structure (one sub-folder per patient).
    """
    try:
        import nibabel as nib
    except ImportError:
        sys.exit(
            "\n❌  nibabel is required for BraTS data.\n"
            "   Install it:  pip install nibabel\n"
        )
    from PIL import Image as PILImage

    root  = Path(data_dir)

    # collect patient case directories (folders that contain .nii.gz files)
    case_dirs = [root] if any(root.glob("*.nii*")) else []
    for d in sorted(root.rglob("*")):
        if d.is_dir() and any(d.glob("*.nii*")):
            case_dirs.append(d)

    # de-duplicate, remove root if children also present
    seen = set()
    unique_cases = []
    for d in case_dirs:
        key = str(d.resolve())
        if key not in seen:
            seen.add(key)
            unique_cases.append(d)

    if not unique_cases:
        sys.exit(
            f"\n❌  No NIfTI files found in: {data_dir}\n"
            "   Expected .nii or .nii.gz files inside patient sub-folders.\n"
        )

    if limit:
        unique_cases = unique_cases[:limit]

    print(f"  Found {len(unique_cases)} BraTS case(s) to process")

    images_list, masks_list = [], []

    for i, case_dir in enumerate(unique_cases):
        nii_files = {}
        for f in case_dir.glob("*.nii*"):
            # key = last part of stem before extension, lowercase
            stem = f.name.replace(".nii.gz", "").replace(".nii", "")
            key  = stem.split("-")[-1].lower()
            nii_files[key] = f

        # ── pick image modality ──
        img_path = None
        for mod in modalities:
            if mod in nii_files:
                img_path = nii_files[mod]
                break
        if img_path is None and nii_files:
            # fall back to whichever isn't the seg file
            non_seg = {k: v for k, v in nii_files.items() if "seg" not in k}
            img_path = next(iter((non_seg or nii_files).values()))

        # ── pick segmentation mask ──
        mask_path = nii_files.get("seg") or nii_files.get("mask")
        if mask_path is None:
            segs = list(case_dir.glob("*seg*")) + list(case_dir.glob("*mask*"))
            mask_path = segs[0] if segs else None

        if img_path is None or mask_path is None:
            print(f"  ⚠ Skipping {case_dir.name} — missing image or mask")
            continue

        img_vol  = nib.load(str(img_path)).get_fdata()
        mask_vol = nib.load(str(mask_path)).get_fdata()

        n_slices = img_vol.shape[-1]
        sl_start = n_slices // 5          # skip blank peripheral slices
        sl_end   = 4 * n_slices // 5

        for sl in range(sl_start, sl_end):
            img_sl  = img_vol[..., sl].copy()
            mask_sl = mask_vol[..., sl].copy()

            if img_sl.max() < 1e-6:       # empty slice
                continue
            # Skip slices with no tumor to reduce extreme class imbalance,
            # but keep ~20% of clear slices as negative examples.
            if mask_sl.max() < 1e-6 and np.random.rand() > 0.20:
                continue

            # normalise
            mn, mx = img_sl.min(), img_sl.max()
            if mx > mn:
                img_sl = (img_sl - mn) / (mx - mn)

            # resize
            img_sl = np.array(
                PILImage.fromarray((img_sl * 255).astype(np.uint8))
                        .resize((img_size, img_size), PILImage.BILINEAR),
                dtype=np.float32
            ) / 255.0

            mask_sl = np.array(
                PILImage.fromarray(mask_sl.astype(np.uint8))
                        .resize((img_size, img_size), PILImage.NEAREST),
                dtype=np.float32
            )
            mask_sl = (mask_sl > 0).astype(np.float32)   # binary

            images_list.append(img_sl[..., np.newaxis])
            masks_list.append(mask_sl[..., np.newaxis])

        if (i + 1) % 5 == 0 or (i + 1) == len(unique_cases):
            print(f"  Processed {i+1}/{len(unique_cases)} cases "
                  f"— {len(images_list)} slices so far")

    if not images_list:
        sys.exit("\n❌  No valid slices loaded. Check your BraTS data.\n")

    images = np.array(images_list, dtype=np.float32)
    masks  = np.array(masks_list,  dtype=np.float32)
    print(f"  Dataset ready: {images.shape[0]} slices, "
          f"image {images.shape[1:3]}, mask {masks.shape[1:3]}")
    return images, masks


def build_unet(img_size: int, in_channels: int = 1, dropout: float = 0.3):
    import tensorflow as tf
    from tensorflow.keras import layers, models

    def conv_block(x, f, drop=0.0):
        x = layers.Conv2D(f, 3, padding="same", activation="relu",
                          kernel_initializer="he_normal")(x)
        x = layers.BatchNormalization()(x)
        x = layers.Conv2D(f, 3, padding="same", activation="relu",
                          kernel_initializer="he_normal")(x)
        x = layers.BatchNormalization()(x)
        if drop > 0:
            x = layers.SpatialDropout2D(drop)(x)
        return x

    inp = layers.Input(shape=(img_size, img_size, in_channels))

    # encoder (64-1024 like standard U-Net)
    c1 = conv_block(inp,  64);  p1 = layers.MaxPooling2D()(c1)
    c2 = conv_block(p1,  128);  p2 = layers.MaxPooling2D()(c2)
    c3 = conv_block(p2,  256);  p3 = layers.MaxPooling2D()(c3)
    c4 = conv_block(p3,  512);  p4 = layers.MaxPooling2D()(c4)

    # bottleneck
    c5 = conv_block(p4, 1024, drop=dropout)

    # decoder
    def up(x, skip, f):
        x = layers.Conv2DTranspose(f, 2, strides=2, padding="same")(x)
        x = layers.Concatenate()([x, skip])
        return conv_block(x, f)

    c6 = up(c5, c4, 512)
    c7 = up(c6, c3, 256)
    c8 = up(c7, c2, 128)
    c9 = up(c8, c1,  64)

    out = layers.Conv2D(1, 1, activation="sigmoid")(c9)
    return models.Model(inp, out, name="unet_segmentation")


# ── custom losses / metrics (defined as module-level for easy loading) ──

def dice_loss(y_true, y_pred, smooth=1e-6):
    import tensorflow as tf
    yt = tf.reshape(tf.cast(y_true, tf.float32), [-1])
    yp = tf.reshape(tf.cast(y_pred, tf.float32), [-1])
    num = 2.0 * tf.reduce_sum(yt * yp) + smooth
    den = tf.reduce_sum(yt) + tf.reduce_sum(yp) + smooth
    return 1.0 - num / den

def focal_loss(y_true, y_pred, gamma=2.0, alpha=0.25):
    import tensorflow as tf
    y_true = tf.cast(y_true, tf.float32)
    y_pred = tf.clip_by_value(y_pred, tf.keras.backend.epsilon(), 1.0 - tf.keras.backend.epsilon())
    bce = tf.keras.losses.binary_crossentropy(y_true, y_pred)
    p_t = (y_true * y_pred) + ((1.0 - y_true) * (1.0 - y_pred))
    alpha_t = y_true * alpha + (1.0 - y_true) * (1.0 - alpha)
    return tf.reduce_mean(alpha_t * tf.pow(1.0 - p_t, gamma) * bce)

def focal_dice_loss(y_true, y_pred, focal_weight=0.5, dice_weight=0.5):
    import tensorflow as tf
    return focal_weight * focal_loss(y_true, y_pred) + dice_weight * dice_loss(y_true, y_pred)

# Alias used by predict.py and app.py for custom_objects registration
combined_loss = focal_dice_loss

def tversky_loss(y_true, y_pred, alpha=0.3, beta=0.7, smooth=1e-6):
    import tensorflow as tf
    yt = tf.reshape(tf.cast(y_true, tf.float32), [-1])
    yp = tf.reshape(tf.cast(y_pred, tf.float32), [-1])
    tp = tf.reduce_sum(yt * yp)
    fp = tf.reduce_sum((1.0 - yt) * yp)
    fn = tf.reduce_sum(yt * (1.0 - yp))
    tversky = (tp + smooth) / (tp + alpha * fp + beta * fn + smooth)
    return 1.0 - tversky

def dice_metric(y_true, y_pred, smooth=1e-6):
    import tensorflow as tf
    yt = tf.reshape(tf.cast(y_true, tf.float32), [-1])
    yp = tf.reshape(tf.cast(y_pred > 0.5, tf.float32), [-1])
    return (2.0 * tf.reduce_sum(yt * yp) + smooth) / (
           tf.reduce_sum(yt) + tf.reduce_sum(yp) + smooth)

def iou_metric(y_true, y_pred, smooth=1e-6):
    import tensorflow as tf
    yt = tf.reshape(tf.cast(y_true, tf.float32), [-1])
    yp = tf.reshape(tf.cast(y_pred > 0.5, tf.float32), [-1])
    inter = tf.reduce_sum(yt * yp)
    union = tf.reduce_sum(yt) + tf.reduce_sum(yp) - inter
    return (inter + smooth) / (union + smooth)

def sensitivity_metric(y_true, y_pred, smooth=1e-6):
    import tensorflow as tf
    yt = tf.reshape(tf.cast(y_true, tf.float32), [-1])
    yp = tf.reshape(tf.cast(y_pred > 0.5, tf.float32), [-1])
    tp = tf.reduce_sum(yt * yp)
    fn = tf.reduce_sum(yt * (1.0 - yp))
    return (tp + smooth) / (tp + fn + smooth)

def specificity_metric(y_true, y_pred, smooth=1e-6):
    import tensorflow as tf
    yt = tf.reshape(tf.cast(y_true, tf.float32), [-1])
    yp = tf.reshape(tf.cast(y_pred > 0.5, tf.float32), [-1])
    tn = tf.reduce_sum((1.0 - yt) * (1.0 - yp))
    fp = tf.reduce_sum((1.0 - yt) * yp)
    return (tn + smooth) / (tn + fp + smooth)


def train_segmentation(args, data_dir: str):
    import tensorflow as tf

    print("\n" + "═"*60)
    print("  PIPELINE: Segmentation (U-Net)")
    print("═"*60)

    images, masks = load_brats_dataset(
        data_dir, args.img_size, args.modalities, args.limit
    )

    # ── split ──
    n       = len(images)
    n_test  = max(1, int(n * args.test_split))
    n_val   = max(1, int(n * args.val_split))
    n_train = n - n_val - n_test

    rng = np.random.default_rng(42)
    idx = rng.permutation(n)
    X_tr = images[idx[:n_train]];           y_tr = masks[idx[:n_train]]
    X_va = images[idx[n_train:n_train+n_val]]; y_va = masks[idx[n_train:n_train+n_val]]
    X_te = images[idx[n_train+n_val:]];     y_te = masks[idx[n_train+n_val:]]
    print(f"\n  Split → Train {len(X_tr)}  Val {len(X_va)}  Test {len(X_te)} slices")

    # ── tf datasets with paired augmentation ──
    AUTOTUNE = tf.data.AUTOTUNE

    @tf.function
    def augment_pair(img, mask):
        # same random seed for both so spatial ops stay aligned
        seed = tf.random.uniform([2], maxval=100, dtype=tf.int32)
        img  = tf.image.stateless_random_flip_left_right(img,  seed)
        mask = tf.image.stateless_random_flip_left_right(mask, seed)
        img  = tf.image.stateless_random_flip_up_down(img,  seed)
        mask = tf.image.stateless_random_flip_up_down(mask, seed)
        # brightness on image only
        img  = tf.image.random_brightness(img, 0.1)
        img  = tf.clip_by_value(img, 0.0, 1.0)
        return img, mask

    train_ds = (tf.data.Dataset.from_tensor_slices((X_tr, y_tr))
                .shuffle(1000)
                .map(augment_pair if args.augment else lambda x, y: (x, y),
                     num_parallel_calls=AUTOTUNE)
                .batch(args.batch_size).prefetch(AUTOTUNE))

    val_ds = (tf.data.Dataset.from_tensor_slices((X_va, y_va))
              .batch(args.batch_size).prefetch(AUTOTUNE))

    # ── model ──
    model = build_unet(args.img_size, in_channels=1, dropout=args.dropout)
    model.summary()

    # compute class weights from training masks to counter extreme imbalance
    tumor_ratio = float(y_tr.mean())
    if tumor_ratio > 0 and tumor_ratio < 1:
        # weight positive pixels higher
        pos_weight = (1.0 - tumor_ratio) / (tumor_ratio + 1e-8)
        print(f"  Tumor pixel ratio: {tumor_ratio:.4f}  pos_weight: {pos_weight:.2f}")
    else:
        pos_weight = 1.0

    model.compile(
        optimizer=tf.keras.optimizers.Adam(args.lr),
        loss=focal_dice_loss,
        metrics=[dice_metric, iou_metric, sensitivity_metric,
                 specificity_metric, "accuracy"]
    )

    out_path = Path(args.output_dir); out_path.mkdir(parents=True, exist_ok=True)
    callbacks = _make_callbacks(out_path, args.model_name, args.patience,
                                 monitor="val_dice_metric", mode="max")

    print("\n  Training …")
    history = model.fit(train_ds, validation_data=val_ds,
                        epochs=args.epochs, callbacks=callbacks, verbose=1)

    # ── evaluate ──
    print("\n  Evaluating on test set …")
    preds    = model.predict(X_te, verbose=0)
    pred_bin = (preds > 0.5).astype(np.uint8)
    y_flat   = (y_te > 0.5).astype(np.uint8).ravel()
    p_flat   = pred_bin.ravel()
    eps = 1e-8

    tp = np.sum((y_flat == 1) & (p_flat == 1))
    tn = np.sum((y_flat == 0) & (p_flat == 0))
    fp = np.sum((y_flat == 0) & (p_flat == 1))
    fn = np.sum((y_flat == 1) & (p_flat == 0))

    metrics = {
        "dice":        float((2*tp) / (2*tp + fp + fn + eps)),
        "iou":         float(tp / (tp + fp + fn + eps)),
        "sensitivity": float(tp / (tp + fn + eps)),
        "specificity": float(tn / (tn + fp + eps)),
        "precision":   float(tp / (tp + fp + eps)),
        "accuracy":    float((tp+tn) / (tp+tn+fp+fn + eps)),
    }

    print("\n" + "═"*50)
    print("  Test Set Metrics")
    print("═"*50)
    for k, v in metrics.items():
        bar = "█" * int(v * 20)
        print(f"  {k:<14} {v:.4f}  {bar}")
    print("═"*50)

    with open(out_path / f"{args.model_name}_seg_metrics.json", "w") as f:
        json.dump(metrics, f, indent=2)

    _plot_seg_samples(model, X_te, y_te, out_path, args.model_name)
    _plot_history(history, out_path, args.model_name, metric="dice_metric")
    _plot_seg_history(history, out_path, args.model_name)

    # ── save ──
    final = out_path / f"{args.model_name}_segment_final.keras"
    model.save(final)
    print(f"\n  ✅  Model saved → {final}")


# ══════════════════════════════════════════════════════════════════════════════
#  SHARED UTILITIES
# ══════════════════════════════════════════════════════════════════════════════

def _make_callbacks(out_path, model_name, patience,
                    monitor="val_loss", mode="min"):
    import tensorflow as tf
    return [
        tf.keras.callbacks.ModelCheckpoint(
            str(out_path / f"{model_name}_best.keras"),
            monitor=monitor, save_best_only=True, mode=mode, verbose=1
        ),
        tf.keras.callbacks.EarlyStopping(
            monitor=monitor, patience=patience,
            restore_best_weights=True, verbose=1
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor=monitor, factor=0.3,
            patience=4, min_lr=1e-8, verbose=1
        ),
        tf.keras.callbacks.CSVLogger(
            str(out_path / f"{model_name}_log.csv"), append=True
        ),
    ]


def _plot_history(history, out_path, model_name, metric="accuracy"):
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    axes[0].plot(history.history["loss"],     label="Train")
    axes[0].plot(history.history["val_loss"], label="Val")
    axes[0].set_title("Loss"); axes[0].legend(); axes[0].grid(True)
    if metric in history.history:
        axes[1].plot(history.history[metric],          label="Train")
        axes[1].plot(history.history[f"val_{metric}"], label="Val")
        axes[1].set_title(metric.replace("_", " ").title())
        axes[1].legend(); axes[1].grid(True)
    plt.tight_layout()
    p = out_path / f"{model_name}_training_curves.png"
    plt.savefig(p, dpi=150, bbox_inches="tight"); plt.close()
    print(f"  Plot saved → {p}")


def _plot_seg_history(history, out_path, model_name):
    """Extra panel for sensitivity / specificity."""
    h = history.history
    keys = [k for k in ["sensitivity_metric", "specificity_metric",
                         "iou_metric", "dice_metric"] if k in h]
    if not keys:
        return
    fig, ax = plt.subplots(figsize=(10, 5))
    for k in keys:
        ax.plot(h[k],          label=f"Train {k.replace('_metric','')}")
        ax.plot(h[f"val_{k}"], label=f"Val {k.replace('_metric','')}", linestyle="--")
    ax.set_title("Segmentation Metrics over Epochs")
    ax.legend(ncol=2, fontsize=8); ax.grid(True)
    plt.tight_layout()
    p = out_path / f"{model_name}_seg_metrics_curve.png"
    plt.savefig(p, dpi=150, bbox_inches="tight"); plt.close()
    print(f"  Plot saved → {p}")


def _eval_classifier(y_true, y_pred, class_names, out_path, model_name):
    from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

    acc = accuracy_score(y_true, y_pred)
    print(f"\n  Accuracy: {acc:.4f}\n")
    print(classification_report(y_true, y_pred,
                                  target_names=class_names, zero_division=0))

    report = classification_report(y_true, y_pred,
                                    target_names=class_names,
                                    output_dict=True, zero_division=0)
    with open(out_path / f"{model_name}_cls_metrics.json", "w") as f:
        json.dump({"accuracy": acc, "report": report}, f, indent=2)

    cm = confusion_matrix(y_true, y_pred)
    fig, ax = plt.subplots(figsize=(max(6, len(class_names)*1.6),
                                     max(5, len(class_names)*1.4)))
    im = ax.imshow(cm, cmap="Blues")
    plt.colorbar(im, ax=ax)
    ax.set_xticks(range(len(class_names)))
    ax.set_xticklabels(class_names, rotation=30, ha="right")
    ax.set_yticks(range(len(class_names)))
    ax.set_yticklabels(class_names)
    thresh = cm.max() / 2
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            ax.text(j, i, str(cm[i, j]), ha="center", va="center",
                    color="white" if cm[i, j] > thresh else "black",
                    fontsize=11)
    ax.set_ylabel("True"); ax.set_xlabel("Predicted")
    ax.set_title("Confusion Matrix")
    plt.tight_layout()
    p = out_path / f"{model_name}_confusion_matrix.png"
    plt.savefig(p, dpi=150, bbox_inches="tight"); plt.close()
    print(f"  Confusion matrix saved → {p}")


def _plot_seg_samples(model, X_te, y_te, out_path, model_name, n=6):
    n = min(n, len(X_te))
    preds = model.predict(X_te[:n], verbose=0)

    fig, axes = plt.subplots(n, 3, figsize=(11, n * 3.2))
    if n == 1: axes = axes[np.newaxis, :]

    col_titles = ["MRI Slice", "Ground Truth", "Prediction"]
    for col, title in enumerate(col_titles):
        axes[0, col].set_title(title, fontsize=12, fontweight="bold", pad=8)

    for i in range(n):
        axes[i, 0].imshow(X_te[i, ..., 0], cmap="gray")
        axes[i, 1].imshow(y_te[i, ..., 0], cmap="Reds", vmin=0, vmax=1)
        axes[i, 2].imshow(preds[i, ..., 0], cmap="Reds", vmin=0, vmax=1)
        for ax in axes[i]: ax.axis("off")

    plt.tight_layout()
    p = out_path / f"{model_name}_sample_predictions.png"
    plt.savefig(p, dpi=150, bbox_inches="tight"); plt.close()
    print(f"  Sample predictions saved → {p}")


# ══════════════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════

def main():
    args = parse_args()

    print("\n" + "═"*60)
    print("  Brain Tumor Analysis — train.py")
    print("═"*60)

    data_dir, mode = resolve_data_dir(args.data_dir, args.mode)
    args.mode = mode   # update in case it was 'auto'

    print(f"\n  data-dir  : {data_dir}")
    print(f"  mode      : {mode}")
    print(f"  img-size  : {args.img_size}")
    print(f"  epochs    : {args.epochs}")
    print(f"  batch     : {args.batch_size}")
    print(f"  lr        : {args.lr}")
    print(f"  output    : {args.output_dir}")
    if args.limit:
        print(f"  limit     : {args.limit}  (debug mode)")

    if mode == "classify":
        train_classifier(args, data_dir)
    else:
        train_segmentation(args, data_dir)


if __name__ == "__main__":
    main()