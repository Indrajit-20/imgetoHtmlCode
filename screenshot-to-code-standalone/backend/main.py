import io
import sys
import traceback
from typing import List

import cv2
import numpy as np
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from PIL import Image

from layout_detector import detect_layout
from ocr_processor import run_ocr, assign_text_to_regions
from layout_tree import build_tree
from html_generator import generate_html
from css_generator import generate_css

app = FastAPI(title="Screenshot to Code API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/backend/health")
@app.get("/health")
async def health_check():
    return {"status": "ok", "message": "Screenshot-to-Code backend running offline"}


@app.post("/backend/analyze")
@app.post("/analyze")
async def analyze_screenshot(file: UploadFile = File(...)):
    logs: List[str] = []

    try:
        if not file.content_type or not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="File must be an image")

        logs.append(f"[UPLOAD] Received file: {file.filename} ({file.content_type})")

        raw = await file.read()
        logs.append(f"[UPLOAD] File size: {len(raw):,} bytes")

        pil_img = Image.open(io.BytesIO(raw)).convert("RGB")
        img_w, img_h = pil_img.size
        logs.append(f"[UPLOAD] Image dimensions: {img_w}x{img_h}")

        img_np = np.array(pil_img)
        img_bgr = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)

        regions = detect_layout(img_bgr, logs)

        texts = run_ocr(img_np, logs)

        enriched_regions = assign_text_to_regions(regions, texts, logs)
        logs.append(f"[COMPONENTS] Final components: {[r['type'] for r in enriched_regions]}")

        tree = build_tree(enriched_regions, img_w, img_h, logs)

        html_output = generate_html(tree, logs)

        css_output = generate_css(tree, img_w, img_h, logs)

        return JSONResponse(content={
            "success": True,
            "logs": logs,
            "regions": enriched_regions,
            "tree": _serialize_tree(tree),
            "html": html_output,
            "css": css_output,
            "image_info": {"width": img_w, "height": img_h},
        })

    except HTTPException:
        raise
    except Exception as exc:
        tb = traceback.format_exc()
        logs.append(f"[ERROR] {str(exc)}")
        print(tb, file=sys.stderr)
        return JSONResponse(status_code=500, content={
            "success": False,
            "logs": logs,
            "error": str(exc),
        })


def _serialize_tree(node: dict) -> dict:
    return {
        "type": node.get("type"),
        "x": node.get("x", 0),
        "y": node.get("y", 0),
        "w": node.get("w", 0),
        "h": node.get("h", 0),
        "text": node.get("text"),
        "confidence": node.get("confidence"),
        "children": [_serialize_tree(c) for c in node.get("children", [])],
    }


if __name__ == "__main__":
    import uvicorn
    print("Starting Screenshot-to-Code backend on http://localhost:8001")
    print("All processing is done offline using OpenCV + PaddleOCR")
    print("NOTE: PaddleOCR will download models on first run (~100MB)")
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=False)
