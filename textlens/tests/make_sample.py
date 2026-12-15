"""Creates a skewed, slightly noisy sample image for testing OCR."""
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
import glob

font_path = (glob.glob("/usr/share/fonts/**/DejaVuSans.ttf", recursive=True) or [None])[0]
font = ImageFont.truetype(font_path, 34) if font_path else ImageFont.load_default()
img = Image.new("RGB", (900, 420), (245, 240, 225))
d = ImageDraw.Draw(img)
lines = ["INVOICE No. 2027-0145", "Customer: Rahul Sharma, Jodhpur", "Total Amount: Rs. 12,450.00", "Thank you for your business!"]
for i, t in enumerate(lines):
    d.text((50, 40 + i * 80), t, fill=(30, 30, 30), font=font)
arr = np.array(img)
m = cv2.getRotationMatrix2D((450, 210), 3, 1)
arr = cv2.warpAffine(arr, m, (900, 420), borderValue=(245, 240, 225))
noise = np.random.normal(0, 6, arr.shape).astype(np.int16)
arr = np.clip(arr.astype(np.int16) + noise, 0, 255).astype(np.uint8)
cv2.imwrite("tests/sample_invoice.png", cv2.cvtColor(arr, cv2.COLOR_RGB2BGR))
print("sample created")
