"""app.py — NeuroScan AI Flask web application."""

import os
import re
import json
import uuid as _uuid
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from flask import (
    Flask, render_template, request, redirect, url_for,
    session, flash, send_from_directory, jsonify,
)
from werkzeug.utils import secure_filename

from models_db import (
    init_db, save_prediction, get_user_history,
    delete_history_item, clear_user_history, db_ok,
    create_user, get_user_by_email, get_user_by_username,
)
from auth import hash_password, check_password, login_required, get_current_user

# ── App ────────────────────────────────────────────────────────────────────────
app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "neuroscan-dev-key-2024")
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=7)

ALLOWED_EXT = {"jpg", "jpeg", "png"}
SEVERITY_MAP = {
    "glioma": "High", "glioma_tumor": "High",
    "meningioma": "Medium", "meningioma_tumor": "Medium",
    "pituitary": "Medium", "pituitary_tumor": "Medium",
    "no_tumor": "None", "notumor": "None",
}
DISPLAY_MAP = {
    "glioma": "Glioma Tumour", "glioma_tumor": "Glioma Tumour",
    "meningioma": "Meningioma Tumour", "meningioma_tumor": "Meningioma Tumour",
    "pituitary": "Pituitary Tumour", "pituitary_tumor": "Pituitary Tumour",
    "no_tumor": "No Tumour Detected", "notumor": "No Tumour Detected",
}
BADGE_MAP = {
    "glioma": "danger", "glioma_tumor": "danger",
    "meningioma": "warning", "meningioma_tumor": "warning",
    "pituitary": "info", "pituitary_tumor": "info",
    "no_tumor": "success", "notumor": "success",
}

# ── Startup ────────────────────────────────────────────────────────────────────
init_db()
Path("results/uploads").mkdir(parents=True, exist_ok=True)

_MODEL = None
_CLASS_NAMES = ["glioma_tumor", "meningioma_tumor", "no_tumor", "pituitary_tumor"]

_MODEL_PATH = Path("models/checkpoints/brain_tumor_classify_final.keras")
_NAMES_PATH = Path("models/checkpoints/brain_tumor_class_names.json")

if _NAMES_PATH.exists():
    try:
        with open(_NAMES_PATH) as f:
            raw_names = json.load(f)
        seen: set = set()
        _CLASS_NAMES = [x for x in raw_names if not (x in seen or seen.add(x))]
    except Exception:
        pass

if _MODEL_PATH.exists():
    try:
        import tensorflow as tf

        _custom: dict = {}
        try:
            from predict import (
                combined_loss, dice_metric, iou_metric,
                sensitivity_metric, specificity_metric,
            )
            _custom = {
                k: v for k, v in {
                    "combined_loss": combined_loss,
                    "focal_dice_loss": combined_loss,
                    "dice_metric": dice_metric,
                    "iou_metric": iou_metric,
                    "sensitivity_metric": sensitivity_metric,
                    "specificity_metric": specificity_metric,
                }.items() if v is not None
            }
        except Exception:
            pass

        _MODEL = tf.keras.models.load_model(
            str(_MODEL_PATH), custom_objects=_custom, compile=False
        )
        print(f"Model loaded: {_MODEL_PATH}  classes={_CLASS_NAMES}")
    except Exception as exc:
        print(f"Model load failed: {exc}")
        _MODEL = None
else:
    print("Model not found — running in demo mode")


# ── Helpers ────────────────────────────────────────────────────────────────────
def _allowed(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT


def _enrich_history(items: list) -> list:
    enriched = []
    for item in items:
        item = dict(item)
        try:
            r = json.loads(item.get("result_json") or "{}")
            item["predicted_class"] = r.get("predicted_class", "Unknown")
            item["display_name"] = r.get("display_name", item["predicted_class"])
            item["confidence"] = r.get("confidence", 0.0)
            item["has_tumor"] = r.get("has_tumor", False)
            item["uuid"] = r.get("uuid", "")
            item["badge"] = BADGE_MAP.get(item["predicted_class"], "neutral")
        except Exception:
            item.update(predicted_class="Unknown", display_name="Unknown",
                        confidence=0.0, has_tumor=False, uuid="", badge="neutral")
        item["upload_filename"] = (
            os.path.basename(item["image_path"]) if item.get("image_path") else ""
        )
        enriched.append(item)
    return enriched


def _compute_stats(all_history: list) -> dict:
    total = len(all_history)
    tumors_found = clear = this_week = 0
    week_ago = datetime.now() - timedelta(days=7)
    for item in all_history:
        try:
            r = json.loads(item.get("result_json") or "{}")
            if r.get("has_tumor"):
                tumors_found += 1
            else:
                clear += 1
            ts = item.get("created_at", "")
            if ts:
                dt = datetime.fromisoformat(str(ts))
                if dt >= week_ago:
                    this_week += 1
        except Exception:
            pass
    return dict(total=total, tumors_found=tumors_found, clear=clear, this_week=this_week)


# ── Validation ─────────────────────────────────────────────────────────────────
_USERNAME_RE = re.compile(r"^[a-zA-Z0-9_]{3,30}$")


def _val_username(v):
    if not v:
        return "Please fill in all required fields"
    if not _USERNAME_RE.match(v):
        return "Username must be 3–30 chars (letters, numbers, underscores only)"
    return None


def _val_email(v):
    if not v:
        return "Please fill in all required fields"
    parts = v.split("@")
    if len(parts) != 2 or "." not in parts[1]:
        return "Please enter a valid email address"
    return None


def _val_password(v):
    if not v:
        return "Please fill in all required fields"
    if len(v) < 8 or not any(c.isdigit() for c in v) or not any(c.isalpha() for c in v):
        return "Password must be at least 8 characters with a number"
    return None


# ══════════════════════════════════════════════════════════════════════════════
#  ROUTES
# ══════════════════════════════════════════════════════════════════════════════

@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return render_template("landing.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        remember = bool(request.form.get("remember"))

        if not email or not password:
            flash("Please fill in all required fields", "error")
            return render_template("login.html", form_email=email)

        user = get_user_by_email(email)
        if not user:
            flash("No account found with that email address", "error")
            return render_template("login.html", form_email=email)

        if not check_password(password, user["password_hash"]):
            flash("Incorrect password. Please try again", "error")
            return render_template("login.html", form_email=email)

        session["user_id"] = user["id"]
        session.permanent = remember
        return redirect(url_for("dashboard"))

    return render_template("login.html", form_email="")


@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        err = _val_username(username) or _val_email(email) or _val_password(password)
        if err:
            flash(err, "error")
            return render_template("register.html", form_username=username, form_email=email)

        if password != confirm:
            flash("Passwords do not match", "error")
            return render_template("register.html", form_username=username, form_email=email)

        if get_user_by_username(username):
            flash("That username is already taken", "error")
            return render_template("register.html", form_username=username, form_email=email)

        if get_user_by_email(email):
            flash("An account with that email already exists", "error")
            return render_template("register.html", form_username=username, form_email=email)

        uid = create_user(username, email, hash_password(password))
        if uid is None:
            flash("Registration failed. Please try again.", "error")
            return render_template("register.html", form_username=username, form_email=email)

        flash("Account created! Please sign in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html", form_username="", form_email="")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/dashboard")
@login_required
def dashboard():
    user = get_current_user()
    all_history = get_user_history(user["id"], limit=1000)
    stats = _compute_stats(all_history)
    recent = _enrich_history(all_history[:5])
    return render_template(
        "dashboard.html",
        user=user,
        recent=recent,
        stats=stats,
        model_loaded=_MODEL is not None,
        class_names=_CLASS_NAMES,
    )


@app.route("/analyze", methods=["GET", "POST"])
@login_required
def analyze():
    user = get_current_user()

    if request.method == "GET":
        return render_template("analyze.html", user=user, model_loaded=_MODEL is not None)

    if "file" not in request.files or request.files["file"].filename == "":
        flash("Please select a file to upload", "error")
        return render_template("analyze.html", user=user, model_loaded=_MODEL is not None)

    f = request.files["file"]
    if not _allowed(f.filename):
        flash("Only JPG and PNG files are supported", "error")
        return render_template("analyze.html", user=user, model_loaded=_MODEL is not None)

    uid = str(_uuid.uuid4())
    safe_name = secure_filename(f.filename)
    upload_path = Path("results/uploads") / f"{uid}_{safe_name}"
    f.save(str(upload_path))

    from PIL import Image as PILImage
    img = PILImage.open(str(upload_path)).convert("RGB").resize((128, 128), PILImage.BILINEAR)
    arr = np.array(img, dtype=np.float32) / 255.0

    if _MODEL is not None:
        from predict import predict_single
        pred = predict_single(_MODEL, arr, _CLASS_NAMES)
        predicted_class = pred["predicted_class"]
        confidence = pred["confidence"]
        all_confidences = pred["all_confidences"]
        is_demo = False
    else:
        scores = np.random.dirichlet([3.0] + [1.0] * max(0, len(_CLASS_NAMES) - 1)).tolist()
        all_confidences = {_CLASS_NAMES[i]: float(scores[i]) for i in range(len(_CLASS_NAMES))}
        best_idx = int(np.argmax(scores))
        predicted_class = _CLASS_NAMES[best_idx]
        confidence = float(scores[best_idx])
        is_demo = True

    has_tumor = predicted_class not in ("no_tumor", "notumor")
    result = {
        "uuid": uid,
        "filename": f.filename,
        "predicted_class": predicted_class,
        "display_name": DISPLAY_MAP.get(predicted_class, predicted_class.replace("_", " ").title()),
        "confidence": confidence,
        "all_confidences": all_confidences,
        "has_tumor": has_tumor,
        "severity": SEVERITY_MAP.get(predicted_class, "Unknown"),
        "badge": BADGE_MAP.get(predicted_class, "neutral"),
        "image_path": str(upload_path).replace("\\", "/"),
        "timestamp": datetime.now().isoformat(),
        "demo": is_demo,
    }

    result_path = Path("results") / f"{uid}_result.json"
    with open(result_path, "w") as fp:
        json.dump(result, fp, indent=2)

    save_prediction(user["id"], f.filename, "classify", json.dumps(result),
                    str(upload_path).replace("\\", "/"))

    return redirect(url_for("result", uid=uid))


@app.route("/result/<uid>")
@login_required
def result(uid):
    user = get_current_user()
    result_path = Path("results") / f"{uid}_result.json"
    if not result_path.exists():
        flash("Result not found. Please run a new analysis.", "error")
        return redirect(url_for("analyze"))
    with open(result_path) as fp:
        result_data = json.load(fp)
    return render_template("result.html", user=user, result=result_data, uuid=uid)


@app.route("/history")
@login_required
def history():
    user = get_current_user()
    per_page = 20
    page = request.args.get("page", 1, type=int)
    all_items = _enrich_history(get_user_history(user["id"], limit=500))
    total_count = len(all_items)
    total_pages = max(1, (total_count + per_page - 1) // per_page)
    page = max(1, min(page, total_pages))
    history_page = all_items[(page - 1) * per_page: page * per_page]
    return render_template(
        "history.html",
        user=user,
        history=history_page,
        page=page,
        total_pages=total_pages,
        total_count=total_count,
        per_page=per_page,
    )


@app.route("/history/delete/<int:item_id>", methods=["POST"])
@login_required
def delete_item(item_id):
    delete_history_item(item_id, session["user_id"])
    return redirect(url_for("history"))


@app.route("/history/clear", methods=["POST"])
@login_required
def clear_history():
    clear_user_history(session["user_id"])
    flash("History cleared", "success")
    return redirect(url_for("history"))


@app.route("/results/uploads/<path:filename>")
def serve_uploads(filename):
    return send_from_directory("results/uploads", filename)


@app.route("/results/<path:filename>")
def serve_results(filename):
    return send_from_directory("results", filename)


@app.route("/about")
def about():
    user = get_current_user()
    return render_template("about.html", user=user)


@app.route("/health")
def health():
    return jsonify(status="ok", model_loaded=_MODEL is not None,
                   db_ok=db_ok(), version="1.0.0")


@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404


@app.errorhandler(413)
def too_large(e):
    return jsonify(error="File too large. Max 16MB"), 413


@app.errorhandler(500)
def server_error(e):
    return (
        "<html><body style='font-family:sans-serif;text-align:center;padding:4rem'>"
        "<h1 style='color:#ef4444'>500 — Server Error</h1>"
        "<p>Something went wrong.</p><a href='/'>Return home</a></body></html>"
    ), 500


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
