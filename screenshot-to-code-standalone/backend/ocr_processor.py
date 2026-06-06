import numpy as np
from typing import List, Dict, Any, Optional

_ocr_engine = None


def get_ocr_engine():
    global _ocr_engine
    if _ocr_engine is None:
        from paddleocr import PaddleOCR
        _ocr_engine = PaddleOCR(use_angle_cls=True, lang="en", show_log=False)
    return _ocr_engine


def run_ocr(image: np.ndarray, logs: List[str]) -> List[Dict[str, Any]]:
    logs.append("[OCR] Initializing PaddleOCR engine")
    try:
        ocr = get_ocr_engine()
        logs.append("[OCR] Running text detection and recognition")
        result = ocr.ocr(image, cls=True)
        texts = []

        if result and result[0]:
            for line in result[0]:
                if line is None:
                    continue
                box, (text, confidence) = line
                if confidence < 0.4:
                    continue
                xs = [p[0] for p in box]
                ys = [p[1] for p in box]
                x = int(min(xs))
                y = int(min(ys))
                w = int(max(xs) - min(xs))
                h = int(max(ys) - min(ys))
                texts.append({
                    "text": text.strip(),
                    "x": x,
                    "y": y,
                    "w": w,
                    "h": h,
                    "confidence": float(confidence),
                })

        logs.append(f"[OCR] Detected {len(texts)} text regions")
        return texts

    except Exception as e:
        logs.append(f"[OCR] Error during OCR: {str(e)}")
        return []


def assign_text_to_regions(regions: List[Dict[str, Any]], texts: List[Dict[str, Any]], logs: List[str]) -> List[Dict[str, Any]]:
    logs.append("[OCR] Assigning text to layout regions")
    enriched = []

    for region in regions:
        region_texts = []
        rx1, ry1 = region["x"], region["y"]
        rx2, ry2 = rx1 + region["w"], ry1 + region["h"]

        for t in texts:
            tx1, ty1 = t["x"], t["y"]
            tx2, ty2 = tx1 + t["w"], ty1 + t["h"]

            overlap_x = max(0, min(rx2, tx2) - max(rx1, tx1))
            overlap_y = max(0, min(ry2, ty2) - max(ry1, ty1))
            overlap_area = overlap_x * overlap_y
            text_area = max(t["w"] * t["h"], 1)

            if overlap_area / text_area > 0.3:
                region_texts.append(t["text"])

        combined = " ".join(region_texts).strip()

        enriched_region = dict(region)
        enriched_region["text"] = combined if combined else None

        if combined:
            enriched_region["type"] = _refine_type_with_text(region["type"], combined, region)

        enriched.append(enriched_region)

    unassigned = _find_unassigned_texts(texts, enriched)
    for t in unassigned:
        inferred = _infer_type_from_text(t["text"])
        if inferred != "unknown":
            enriched.append({
                "type": inferred,
                "x": t["x"],
                "y": t["y"],
                "w": t["w"],
                "h": t["h"],
                "confidence": 0.5,
                "text": t["text"],
            })

    logs.append(f"[OCR] Text assignment complete. {len(enriched)} enriched regions")
    return enriched


def _refine_type_with_text(current_type: str, text: str, region: Dict) -> str:
    text_lower = text.lower().strip()
    h = region["h"]

    if h < 40 and any(kw in text_lower for kw in ["submit", "login", "sign in", "sign up", "cancel", "ok", "save", "send", "continue", "next", "back", "delete", "confirm"]):
        return "button"

    if h < 30 and len(text.split()) <= 8 and text[0].isupper():
        if current_type in ("heading", "paragraph", "card"):
            return "heading"

    return current_type


def _find_unassigned_texts(texts: List[Dict], regions: List[Dict]) -> List[Dict]:
    assigned = set()
    for region in regions:
        rx1, ry1 = region["x"], region["y"]
        rx2, ry2 = rx1 + region["w"], ry1 + region["h"]
        for i, t in enumerate(texts):
            if i in assigned:
                continue
            cx = t["x"] + t["w"] // 2
            cy = t["y"] + t["h"] // 2
            if rx1 <= cx <= rx2 and ry1 <= cy <= ry2:
                assigned.add(i)

    return [t for i, t in enumerate(texts) if i not in assigned]


def _infer_type_from_text(text: str) -> str:
    text_lower = text.lower().strip()
    if any(kw in text_lower for kw in ["submit", "login", "sign in", "sign up", "cancel", "save", "send", "next", "back"]):
        return "button"
    if len(text) > 60:
        return "paragraph"
    if text[0].isupper() and len(text.split()) <= 6:
        return "heading"
    return "unknown"
