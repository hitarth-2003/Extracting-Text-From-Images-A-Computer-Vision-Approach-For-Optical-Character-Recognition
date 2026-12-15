"""
TextLens - Extract text from images (OCR) | Flask backend
Run:  python app.py   then open http://127.0.0.1:5000
"""
import io
import json
import sqlite3
import time
from pathlib import Path

from flask import Flask, jsonify, render_template, request, send_file

import exporters
from ocr_engine import run_ocr, get_engine

BASE = Path(__file__).parent
DB_PATH = BASE / "history.db"
ALLOWED = {".png", ".jpg", ".jpeg", ".bmp", ".webp", ".tif", ".tiff"}

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB


# ---------------------------------------------------------------- database
def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT, text TEXT, words INTEGER,
            confidence REAL, created REAL)""")


# ---------------------------------------------------------------- routes
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/ocr", methods=["POST"])
def api_ocr():
    f = request.files.get("image")
    if not f or not f.filename:
        return jsonify(error="Please choose an image first."), 400
    if Path(f.filename).suffix.lower() not in ALLOWED:
        return jsonify(error="Unsupported file type. Use PNG, JPG, BMP, WEBP or TIFF."), 400

    flag = lambda k, d: request.form.get(k, str(d)).lower() in ("1", "true", "on")
    options = {
        "deskew": flag("deskew", True),
        "contrast": flag("contrast", True),
        "denoise": flag("denoise", False),
        "binarize": flag("binarize", False),
        "sharpen": flag("sharpen", False),
    }
    try:
        result = run_ocr(f.read(), options)
    except ValueError as e:
        return jsonify(error=str(e)), 400
    except Exception as e:  # pragma: no cover
        return jsonify(error=f"OCR failed: {e}"), 500

    with db() as c:
        c.execute("INSERT INTO history (filename,text,words,confidence,created) VALUES (?,?,?,?,?)",
                  (f.filename, result["text"], result["stats"]["words"],
                   result["stats"]["avg_confidence"], time.time()))
    return jsonify(result)


@app.route("/api/export/<fmt>", methods=["POST"])
def api_export(fmt):
    payload = request.get_json(force=True) or {}
    text = payload.get("text", "")
    if fmt == "txt":
        data, mime = exporters.to_txt(text), "text/plain"
    elif fmt == "docx":
        data, mime = exporters.to_docx(text), \
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    elif fmt == "pdf":
        data, mime = exporters.to_pdf(text), "application/pdf"
    elif fmt == "json":
        data, mime = exporters.to_json(payload), "application/json"
    else:
        return jsonify(error="Unknown format"), 400
    return send_file(io.BytesIO(data), mimetype=mime, as_attachment=True,
                     download_name=f"extracted_text.{fmt}")


@app.route("/api/history")
def api_history():
    with db() as c:
        rows = c.execute("SELECT id,filename,words,confidence,created FROM history "
                         "ORDER BY id DESC LIMIT 15").fetchall()
    return jsonify([dict(r) for r in rows])


@app.route("/api/history/<int:item_id>")
def api_history_item(item_id):
    with db() as c:
        r = c.execute("SELECT * FROM history WHERE id=?", (item_id,)).fetchone()
    return (jsonify(dict(r)), 200) if r else (jsonify(error="Not found"), 404)


@app.route("/api/history/<int:item_id>", methods=["DELETE"])
def api_history_delete(item_id):
    with db() as c:
        c.execute("DELETE FROM history WHERE id=?", (item_id,))
    return jsonify(ok=True)


if __name__ == "__main__":
    init_db()
    get_engine()  # warm up the model so the first request is fast
    app.run(debug=False, port=5000)
