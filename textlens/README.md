# TextLens — Extract Text from Images (Computer Vision OCR)

## Run it
```bash
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000 (first start downloads nothing — models ship with the package).

## Test it
```bash
python tests/make_sample.py
python tests/test_app.py
```

## Structure
- `app.py` – Flask routes (upload, export, history)
- `ocr_engine.py` – OpenCV preprocessing + RapidOCR detection/recognition
- `exporters.py` – TXT / DOCX / PDF / JSON
- `templates/`, `static/` – UI
- `DOCUMENTATION_GUIDE.md` – what to write for each college review
