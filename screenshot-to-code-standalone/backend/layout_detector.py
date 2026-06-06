import cv2
import numpy as np
from typing import List, Dict, Any


def detect_layout(image: np.ndarray, logs: List[str]) -> List[Dict[str, Any]]:
    logs.append("[LAYOUT] Starting OpenCV layout detection")

    h, w = image.shape[:2]
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    regions = []

    nav_region = _detect_navbar(image, gray, w, h, logs)
    if nav_region:
        regions.append(nav_region)

    sidebar_region = _detect_sidebar(image, gray, w, h, logs)
    if sidebar_region:
        regions.append(sidebar_region)

    content_x = sidebar_region["x"] + sidebar_region["w"] if sidebar_region else 0
    content_w = w - content_x
    content_y = nav_region["y"] + nav_region["h"] if nav_region else 0
    content_h = h - content_y

    content_area = image[content_y:content_y + content_h, content_x:content_x + content_w]

    inner_regions = _detect_inner_regions(content_area, content_x, content_y, w, h, logs)
    regions.extend(inner_regions)

    logs.append(f"[LAYOUT] Detected {len(regions)} layout regions")
    return regions


def _detect_navbar(image: np.ndarray, gray: np.ndarray, w: int, h: int, logs: List[str]) -> Dict[str, Any] | None:
    top_strip = gray[:max(1, h // 10), :]
    mean_val = float(np.mean(top_strip))
    std_val = float(np.std(top_strip))

    if std_val < 30:
        logs.append("[LAYOUT] Detected navigation bar at top")
        bar_h = max(40, h // 12)
        return {"type": "navbar", "x": 0, "y": 0, "w": w, "h": bar_h, "confidence": 0.75}

    top_strip_color = image[:max(1, h // 10), :]
    mean_color = np.mean(top_strip_color.reshape(-1, 3), axis=0)
    rest_color = np.mean(image[h // 10:, :].reshape(-1, 3), axis=0)
    color_diff = float(np.linalg.norm(mean_color - rest_color))

    if color_diff > 20:
        logs.append("[LAYOUT] Detected navigation bar (color contrast) at top")
        bar_h = max(40, h // 12)
        return {"type": "navbar", "x": 0, "y": 0, "w": w, "h": bar_h, "confidence": 0.65}

    return None


def _detect_sidebar(image: np.ndarray, gray: np.ndarray, w: int, h: int, logs: List[str]) -> Dict[str, Any] | None:
    left_strip = gray[:, :max(1, w // 5)]
    rest_strip = gray[:, w // 5:]

    mean_left = float(np.mean(left_strip))
    mean_rest = float(np.mean(rest_strip))
    std_left = float(np.std(left_strip))

    if abs(mean_left - mean_rest) > 15 and std_left < 50:
        logs.append("[LAYOUT] Detected sidebar on left")
        sidebar_w = max(150, w // 6)
        return {"type": "sidebar", "x": 0, "y": 0, "w": sidebar_w, "h": h, "confidence": 0.70}

    return None


def _detect_inner_regions(area: np.ndarray, offset_x: int, offset_y: int, full_w: int, full_h: int, logs: List[str]) -> List[Dict[str, Any]]:
    if area.size == 0:
        return []

    regions = []
    gray_area = cv2.cvtColor(area, cv2.COLOR_BGR2GRAY) if len(area.shape) == 3 else area
    ah, aw = gray_area.shape[:2]

    blurred = cv2.GaussianBlur(gray_area, (5, 5), 0)
    thresh = cv2.adaptiveThreshold(blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 11, 4)

    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (30, 5))
    dilated = cv2.dilate(thresh, kernel, iterations=2)

    contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    min_area = (aw * ah) * 0.005
    max_area = (aw * ah) * 0.95

    for cnt in contours:
        x, y, cw, ch = cv2.boundingRect(cnt)
        area_px = cw * ch

        if area_px < min_area or area_px > max_area:
            continue
        if cw < 20 or ch < 8:
            continue

        region_img = area[y:y+ch, x:x+cw]
        element_type, confidence = _classify_region(region_img, cw, ch, full_w, full_h, logs)

        if element_type == "unknown":
            continue

        regions.append({
            "type": element_type,
            "x": x + offset_x,
            "y": y + offset_y,
            "w": cw,
            "h": ch,
            "confidence": confidence,
        })

    regions = _merge_overlapping(regions)
    logs.append(f"[LAYOUT] Found {len(regions)} content regions")
    return regions


def _classify_region(region: np.ndarray, w: int, h: int, fw: int, fh: int, logs: List[str]) -> tuple[str, float]:
    aspect = w / max(h, 1)
    rel_w = w / fw
    rel_h = h / fh

    if len(region.shape) == 3:
        gray = cv2.cvtColor(region, cv2.COLOR_BGR2GRAY)
    else:
        gray = region

    std_val = float(np.std(gray))
    mean_val = float(np.mean(gray))

    if h < 25 and aspect > 8 and rel_w > 0.4:
        return "input", 0.72

    if 0.8 < aspect < 5.0 and rel_w < 0.25 and h < 50:
        if mean_val < 200 and std_val < 40:
            return "button", 0.75

    if rel_w > 0.5 and h < 35 and aspect > 10:
        return "heading", 0.68

    if rel_w > 0.3 and 30 <= h <= 120 and aspect > 2:
        return "paragraph", 0.60

    if rel_w > 0.5 and rel_h > 0.1 and std_val > 25:
        if _has_grid_pattern(gray):
            return "table", 0.65

    if 0.5 < aspect < 2.5 and rel_w > 0.15 and rel_h > 0.08:
        if std_val > 30:
            return "card", 0.58

    if rel_w > 0.3 and rel_h > 0.1 and std_val > 40:
        return "image", 0.55

    if rel_h > 0.3 and rel_w < 0.4:
        return "form", 0.52

    return "unknown", 0.0


def _has_grid_pattern(gray: np.ndarray) -> bool:
    h, w = gray.shape
    if h < 20 or w < 40:
        return False

    edges = cv2.Canny(gray, 30, 100)
    h_lines = cv2.HoughLinesP(edges, 1, np.pi / 2, threshold=30, minLineLength=w // 3, maxLineGap=5)
    v_lines = cv2.HoughLinesP(edges, 1, np.pi / 2, threshold=20, minLineLength=h // 3, maxLineGap=5)

    h_count = len(h_lines) if h_lines is not None else 0
    v_count = len(v_lines) if v_lines is not None else 0

    return h_count >= 2 and v_count >= 1


def _merge_overlapping(regions: List[Dict[str, Any]], overlap_thresh: float = 0.5) -> List[Dict[str, Any]]:
    if not regions:
        return regions

    regions = sorted(regions, key=lambda r: r["confidence"], reverse=True)
    kept = []

    for region in regions:
        dominated = False
        for k in kept:
            iou = _iou(region, k)
            if iou > overlap_thresh:
                dominated = True
                break
        if not dominated:
            kept.append(region)

    return kept


def _iou(a: Dict, b: Dict) -> float:
    ax1, ay1 = a["x"], a["y"]
    ax2, ay2 = ax1 + a["w"], ay1 + a["h"]
    bx1, by1 = b["x"], b["y"]
    bx2, by2 = bx1 + b["w"], by1 + b["h"]

    inter_x1 = max(ax1, bx1)
    inter_y1 = max(ay1, by1)
    inter_x2 = min(ax2, bx2)
    inter_y2 = min(ay2, by2)

    if inter_x2 < inter_x1 or inter_y2 < inter_y1:
        return 0.0

    inter_area = (inter_x2 - inter_x1) * (inter_y2 - inter_y1)
    area_a = a["w"] * a["h"]
    area_b = b["w"] * b["h"]
    union_area = area_a + area_b - inter_area

    return inter_area / max(union_area, 1)
