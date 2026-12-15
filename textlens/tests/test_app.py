"""End-to-end test using Flask's test client."""
import io, json, sys
sys.path.insert(0, ".")
import app as appmod

appmod.init_db()
c = appmod.app.test_client()

assert c.get("/").status_code == 200, "index page failed"

with open("tests/sample_invoice.png", "rb") as f:
    r = c.post("/api/ocr", data={"image": (f, "sample_invoice.png"), "deskew": "true", "contrast": "true"},
               content_type="multipart/form-data")
assert r.status_code == 200, r.data
d = r.get_json()
print("--- TEXT ---"); print(d["text"])
print("--- STATS ---", d["stats"]); print("--- STEPS ---", d["steps"])

for fmt in ("txt", "docx", "pdf", "json"):
    e = c.post(f"/api/export/{fmt}", json=d)
    assert e.status_code == 200 and len(e.data) > 50, fmt
    print("export", fmt, "OK", len(e.data), "bytes")

bad = c.post("/api/ocr", data={"image": (io.BytesIO(b"hello"), "x.txt")}, content_type="multipart/form-data")
print("bad type ->", bad.status_code, bad.get_json())
none = c.post("/api/ocr", data={}, content_type="multipart/form-data")
print("no file ->", none.status_code)
h = c.get("/api/history").get_json(); print("history rows:", len(h))
print("ALL TESTS PASSED")
