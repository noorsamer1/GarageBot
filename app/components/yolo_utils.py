from ultralytics import YOLO
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import io
import arabic_reshaper
from bidi.algorithm import get_display
from app.components.arabicLabels import LABEL_TRANSLATIONS
from app.paths import MODEL_PATH_STR, FONT_ARABIC_STR

# Load YOLOv8 model
model = YOLO(MODEL_PATH_STR)

def put_arabic_text(img, text, position, font_path=None, font_size=20, color=(0,0,0)):
    if font_path is None:
        font_path = FONT_ARABIC_STR
    pil_img = Image.fromarray(img)
    draw = ImageDraw.Draw(pil_img)
    reshaped_text = arabic_reshaper.reshape(text)
    bidi_text = get_display(reshaped_text)
    font = ImageFont.truetype(font_path, font_size)
    draw.text(position, bidi_text, font=font, fill=color)
    return np.array(pil_img)

def analyze_image_and_annotate(image_bytes, lang="en"):
    np_img = np.array(Image.open(io.BytesIO(image_bytes)).convert("RGB"))
    results = model.predict(np_img, verbose=False)[0]

    annotated = np_img.copy()
    detections = []

    for box in results.boxes:
        x1, y1, x2, y2 = map(int, box.xyxy[0])
        conf = float(box.conf[0])
        cls_id = int(box.cls[0])
        label_en = model.names[cls_id]
        label_ar = LABEL_TRANSLATIONS.get(label_en, label_en)

        # Draw rectangle (green box)
        cv2.rectangle(annotated, (x1, y1), (x2, y2), (0, 255, 0), 2)

        if lang == "ar":
            label_text = f"{label_ar} {conf:.2f}"
            annotated = put_arabic_text(annotated, label_text, (x1, y1 - 25))
            label_display = label_ar
        else:
            label_text = f"{label_en} {conf:.2f}"
            cv2.putText(annotated, label_text, (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
            label_display = label_en

        detections.append({
            "label": label_display,
            "label_en": label_en,
            "label_ar": label_ar,
            "confidence": conf
        })

    return annotated, detections
