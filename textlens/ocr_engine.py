"""
TextLens - OCR engine
Computer-vision pipeline: preprocessing (OpenCV) -> text detection + recognition (RapidOCR / ONNX)
-> post-processing (line ordering, confidence scoring).
"""
import time
import base64
import cv2
import numpy as np
from rapidocr_onnxruntime import RapidOCR

_engine = None


def get_engine():
    """Lazy-load the OCR model once (loading takes ~1 second)."""
    global _engine
    if _engine is None:
        _engine = RapidOCR()
    return _engine


# ----------------------------------------------------------------------------
# Preprocessing
# ----------------------------------------------------------------------------
def decode_image(data: bytes) -> np.ndarray:
    arr = np.frombuffer(data, np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Could not read this file as an image.")
    return img


def limit_size(img, max_side=2200):
    h, w = img.shape[:2]
    scale = max_side / max(h, w)
    if scale < 1:
        img = cv2.resize(img, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
    return img


def upscale_small(img, min_side=900):
    h, w = img.shape[:2]
    if max(h, w) < min_side:
        f = min_side / max(h, w)
        img = cv2.resize(img, None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC)
    return img


def estimate_skew(gray) -> float:
    """Estimate skew angle in degrees using minimum-area rectangle of text pixels."""
    inv = cv2.bitwise_not(gray)
    _, bw = cv2.threshold(inv, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
    coords = np.column_stack(np.where(bw > 0))
    if len(coords) < 200:
        return 0.0
    angle = cv2.minAreaRect(coords[:, ::-1].astype(np.float32))[-1]
    if angle > 45:
        angle -= 90
    elif angle < -45:
        angle += 90
    return float(angle) if abs(angle) <= 15 else 0.0


def rotate(img, angle):
    h, w = img.shape[:2]
    m = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
    return cv2.warpAffine(img, m, (w, h), flags=cv2.INTER_CUBIC,
                          borderMode=cv2.BORDER_REPLICATE)


def preprocess(img, options: dict):
    """Apply selected preprocessing steps. Returns (processed_bgr, steps_applied)."""
    steps = []
    out = limit_size(img)
    out = upscale_small(out)

    if options.get("deskew", True):
        gray = cv2.cvtColor(out, cv2.COLOR_BGR2GRAY)
        ang = estimate_skew(gray)
        if abs(ang) > 0.5:
            out = rotate(out, ang)
            steps.append(f"Deskew {ang:.1f}°")

    if options.get("denoise", False):
        out = cv2.fastNlMeansDenoisingColored(out, None, 7, 7, 7, 21)
        steps.append("Denoise")

    if options.get("contrast", True):
        lab = cv2.cvtColor(out, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        l = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(l)
        out = cv2.cvtColor(cv2.merge((l, a, b)), cv2.COLOR_LAB2BGR)
        steps.append("Contrast (CLAHE)")

    if options.get("binarize", False):
        gray = cv2.cvtColor(out, cv2.COLOR_BGR2GRAY)
        bw = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                   cv2.THRESH_BINARY, 31, 15)
        out = cv2.cvtColor(bw, cv2.COLOR_GRAY2BGR)
        steps.append("Adaptive threshold")

    if options.get("sharpen", False):
        k = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
        out = cv2.filter2D(out, -1, k)
        steps.append("Sharpen")

    return out, steps


# ----------------------------------------------------------------------------
# OCR
# ----------------------------------------------------------------------------
def _sort_lines(lines):
    """Sort detected boxes into natural reading order (top-to-bottom, left-to-right)."""
    if not lines:
        return lines
    heights = [l["box"][3] - l["box"][1] for l in lines]
    tol = max(8, float(np.median(heights)) * 0.5)
    lines = sorted(lines, key=lambda l: (l["box"][1], l["box"][0]))
    rows, current = [], [lines[0]]
    for l in lines[1:]:
        if abs(l["box"][1] - current[0]["box"][1]) <= tol:
            current.append(l)
        else:
            rows.append(current)
            current = [l]
    rows.append(current)
    ordered = []
    for r in rows:
        ordered.extend(sorted(r, key=lambda l: l["box"][0]))
    return ordered


def run_ocr(data: bytes, options: dict | None = None) -> dict:
    options = options or {}
    t0 = time.time()
    original = decode_image(data)
    processed, steps = preprocess(original, options)

    result, _ = get_engine()(processed)
    lines = []
    for poly, text, conf in (result or []):
        xs = [p[0] for p in poly]
        ys = [p[1] for p in poly]
        lines.append({
            "text": text.strip(),
            "confidence": round(float(conf) * 100, 1),
            "box": [int(min(xs)), int(min(ys)), int(max(xs)), int(max(ys))],
        })
    lines = [l for l in lines if l["text"]]
    lines = _sort_lines(lines)
    for i, l in enumerate(lines):
        l["id"] = i

    full_text = "\n".join(l["text"] for l in lines)
    words = len(full_text.split())
    avg_conf = round(sum(l["confidence"] for l in lines) / len(lines), 1) if lines else 0.0

    ok, buf = cv2.imencode(".jpg", processed, [cv2.IMWRITE_JPEG_QUALITY, 88])
    processed_b64 = base64.b64encode(buf).decode()

    return {
        "text": full_text,
        "lines": lines,
        "stats": {
            "lines": len(lines),
            "words": words,
            "chars": len(full_text.replace("\n", "")),
            "avg_confidence": avg_conf,
            "time_sec": round(time.time() - t0, 2),
            "image_size": [processed.shape[1], processed.shape[0]],
        },
        "steps": steps,
        "processed_image": "data:image/jpeg;base64," + processed_b64,
    }
