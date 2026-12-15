# TextLens — Review-wise Documentation Guide
Project title (given by college): **Extracting Text from Images: A Computer Vision Approach for Optical Character Recognition**
NASSCOM – BlackBucks schedule. Dates from your PDF. Write each review as a chapter of the final report, so the Review 8 report is just all chapters joined.

## Marks at a glance (UG)
Reviews 1–4: 20 / 20 / 40 / 40 · Mid-term (Review 5): 40 · Review 6, 7, 8: 40 each · External: 120 · **Total 400**
(PG: 25 / 25 / 50 / 50 / mid 50 / 50 / 50 / 50 / external 150 = 500)

## Deadlines
| Review | What | Date |
|---|---|---|
| Pre-req | Google Form registration | 12.12.2026 (check — may already have passed) |
| 1 + 2 | Acceptance + SRS | 26.12.2026 (offline) |
| 3 | Design progress | 09.01.2027 (online) |
| 4 | System design | 23.01.2027 (offline) |
| 5 | 60% implementation / Mid-term | 06.02.2027 |
| 6 | 80–100% implementation | 13.02.2027 (online) |
| 7 | Testing | 27.02.2027 (offline) |
| 8 | Final report, viva, certificate | 05.03.2027 (offline) |

Reviews 1 and 2 are both due 26.12.2026, so prepare chapters 1 and 2 together.

---
## Review 1 — Project Acceptance (20 marks)
1.1 **Definition**: A web-based system that extracts text from images using computer vision and deep-learning OCR, with image enhancement, confidence scoring and export.
1.2 **Description**: Upload/paste an image → OpenCV cleans it → detection model finds text regions → recognition model reads them → user reviews, edits and downloads.
1.3 **Existing system**: Manual typing; Google Lens/Adobe Scan/online OCR sites; raw Tesseract.
1.4 **Problem statement**: Manual retyping is slow and error-prone. Existing free tools fail on skewed, noisy or low-contrast photos, give no sign of which words are unreliable, hide what was done to the image, and many upload private documents to third-party servers.
1.5 **Need for new system**: Accuracy on real-world photos, transparency (confidence per line), privacy (runs locally), multi-format export, easy UI.
1.6 **Proposed system & features**: Drag-drop / paste upload · automatic deskew, contrast (CLAHE), denoise, threshold, sharpen · line-level confidence colour coding · **click a detected box to jump to its text (and back)** · enhanced-vs-original view · editable output · TXT/DOCX/PDF/JSON export · scan history (SQLite).
1.7 **Scope**: Printed text in English, still images ≤16 MB. Out of scope: handwriting, video, cloud hosting.
1.8 **Outcomes**: Working web app, ≥90% word accuracy on clean printed text, report, test results.
1.9 **Tools**: Python 3.13, Flask, OpenCV, RapidOCR (ONNX Runtime, PP-OCR models), NumPy, SQLite, python-docx, ReportLab, HTML/CSS/JS.
1.10 **Plan & timeline**: Use the review table above as the Gantt chart (Dec: requirements → Jan: design → Feb: build/test → Mar 5: report).

## Review 2 — Requirement Analysis / SRS (20)
2.1 **Feasibility**: Technical (all free, pip-installable, runs on CPU) · Economic (₹0 licence cost) · Operational (drag-drop, no training needed) · Schedule (fits 11 weeks).
2.2 **Users**: End user (uploads, edits, exports) · Administrator/developer (maintains models, history DB).
2.3 **Modules**: (1) Image Upload & Validation (2) Preprocessing (3) Text Detection (4) Text Recognition (5) Post-processing & Confidence (6) Editor/Viewer UI (7) Export (8) History.
2.4 **Process model**: Incremental/Agile — justify: each module delivered and tested in turn.
2.5 **Hardware/Software**: Any PC, 4 GB RAM, no GPU; Windows/Linux/macOS, Python 3.10+, modern browser.
2.6 **Use cases**: Upload image · Choose enhancements · View results · Edit text · Export · View/delete history.
2.7 **SRS** (IEEE 830 headings): Introduction · Overall description · Functional requirements (FR1 accept PNG/JPG/BMP/WEBP/TIFF; FR2 reject others with message; FR3 return text + confidence; FR4 export 4 formats…) · Non-functional (processing < 5 s for a typical page, 16 MB limit, usability, privacy – no external calls) · Constraints.

## Review 3 — Design Progress (40)
3.1 Use-case scenarios (step-by-step for each use case, with main + alternate flow, e.g. "unsupported file").
3.2 UML: use-case diagram, activity diagram (upload→preprocess→OCR→display), sequence diagram (Browser → Flask → OCR engine → SQLite), class/module diagram (`ocr_engine`, `exporters`, `app`).
3.3 **ER diagram**: single entity HISTORY (id PK, filename, text, words, confidence, created). Say honestly that the DB is small; the ER is simple by design.
3.4 Data dictionary: each HISTORY column with type/size/description.
3.5 Architecture: 3-layer — Presentation (HTML/CSS/JS) · Application (Flask REST: `/api/ocr`, `/api/export/<fmt>`, `/api/history`) · Processing (OpenCV + ONNX models) + Data (SQLite).
3.6 Database design: table schema (see `init_db` in `app.py`).

## Review 4 — System Design (40)
4.1 Wireframes/UI: use screenshots of the running app (home, loading, results, history drawer).
4.2 Module-wise design: inputs/outputs of each module (pseudo-code for `preprocess()` and `run_ocr()`).
4.3 Form layouts: upload form with enhancement chips.
4.4 Report layouts: results page (stat cards, image viewer, text/lines tabs) and exported TXT/DOCX/PDF/JSON samples.

## Review 5 — 60% Implementation / Mid-term (40)
5.1 Business logic: preprocessing pipeline, reading-order sort, confidence thresholds (≥90 high, 70–90 medium, <70 check).
5.2 Module implementation: demo upload → preprocess → OCR → display working. Show code walk-through.

## Review 6 — 80–100% Implementation (40)
6.1 Complete implementation (export, history, error handling). 6.2 Integration: frontend ↔ API ↔ engine. 6.3 **Test strategy**: unit, integration, system, black-box; test data set (clean, skewed, noisy, low-light, screenshot, photo of book page).

## Review 7 — Testing (40)
7.1 Test cases table (ID, input, expected, actual, pass/fail). Starter set: valid PNG; JPG; skewed 3°; noisy; blank image; .txt file; no file; 20 MB file; export each format; delete history.
7.2 Manual testing (UI) + automation: run `python tests/test_app.py`.
7.3 Bugs found/fixed (keep an honest log — evaluators like it).
7.4 Testing report: pass rate, accuracy table (words correct ÷ total words on your test images), with vs without preprocessing → this comparison is your strongest result.
7.5 Bibliography: PP-OCR (Du et al., 2020), Tesseract (Smith, 2007), OpenCV docs, Flask docs, CRNN (Shi et al., 2015), DB text detection (Liao et al., 2020).

## Review 8 — Final (40, + External 120)
8.1 Consolidated 15-day work log · 8.2 Report (soft + hard-bound) · 8.3 Final PPT · 8.4 Source code · 8.5 Plagiarism report (UGC norms: write in your own words, keep similarity low) · 8.6 NASSCOM certificate.

### Report chapter order
Cover · Certificate · Declaration · Acknowledgement · Abstract · Contents · 1 Introduction (Review 1) · 2 Analysis & SRS (R2) · 3 Design (R3, R4) · 4 Implementation (R5, R6) · 5 Testing (R7) · 6 Results & screenshots · 7 Conclusion & Future scope (handwriting, multilingual, PDF input, mobile) · References · Appendix (code).

## Likely viva questions
- Why OCR needs preprocessing? (skew, noise, contrast hurt recognition)
- Difference between text **detection** and **recognition**? What is CLAHE? Why ONNX?
- How is confidence computed? Why RapidOCR/PP-OCR over Tesseract?
- Limitations? (handwriting, very stylised fonts, tiny text) · Future scope?
