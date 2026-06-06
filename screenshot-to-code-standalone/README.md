# Screenshot to Code — Offline

Convert screenshots into HTML + CSS using **OpenCV** layout detection and **PaddleOCR** text recognition.

- **No AI APIs** — no OpenAI, no Gemini, no Claude
- **No cloud dependency** — runs 100% locally
- **No internet required** after installation

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React + TypeScript + Vite |
| Backend | Python + FastAPI |
| Layout Detection | OpenCV (geometric analysis) |
| Text Recognition | PaddleOCR |

## Architecture

```
Screenshot
    ↓
OpenCV Layout Detection   (navbar, sidebar, cards, tables, forms…)
    ↓
PaddleOCR Text Detection  (detects and reads text inside regions)
    ↓
Layout Tree Builder       (spatial hierarchy)
    ↓
HTML Generator            (semantic HTML from tree)
    ↓
CSS Generator             (flexbox/grid from geometry)
    ↓
Preview
```

---

## Requirements

- **Python 3.10+**
- **Node.js 18+** and **npm**

---

## Installation

### 1. Clone / extract this project

```
screenshot-to-code/
├── backend/
│   ├── main.py
│   ├── layout_detector.py
│   ├── ocr_processor.py
│   ├── layout_tree.py
│   ├── html_generator.py
│   ├── css_generator.py
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── App.tsx
    │   ├── main.tsx
    │   ├── index.css
    │   └── components/
    │       ├── Header.tsx
    │       ├── UploadZone.tsx
    │       ├── LogViewer.tsx
    │       ├── CodeViewer.tsx
    │       ├── HtmlPreview.tsx
    │       └── TreeViewer.tsx
    ├── index.html
    ├── package.json
    ├── vite.config.ts
    └── tsconfig.json
```

### 2. Install Python backend dependencies

```bash
cd backend
pip install -r requirements.txt
```

> **Note:** PaddleOCR will download its models (~100 MB) on first run. After that, everything is offline.

### 3. Install frontend dependencies

```bash
cd frontend
npm install
```

---

## Running

Open **two terminals**:

### Terminal 1 — Python backend

```bash
cd backend
python main.py
```

The backend starts at `http://localhost:8001`

### Terminal 2 — Frontend dev server

```bash
cd frontend
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## API Endpoints (Python backend)

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/analyze` | Analyze screenshot → HTML + CSS |

### POST `/analyze`

**Request:** `multipart/form-data` with `file` field (image)

**Response:**
```json
{
  "success": true,
  "logs": ["[UPLOAD] ...", "[OCR] ...", "[LAYOUT] ...", ...],
  "regions": [...],
  "tree": {...},
  "html": "<!DOCTYPE html>...",
  "css": "* { box-sizing: border-box } ...",
  "image_info": { "width": 1920, "height": 1080 }
}
```

---

## Log Tags

| Tag | Description |
|---|---|
| `[UPLOAD]` | Image loading and validation |
| `[OCR]` | PaddleOCR text detection |
| `[LAYOUT]` | OpenCV geometric analysis |
| `[COMPONENTS]` | Final detected components |
| `[TREE]` | Layout tree construction |
| `[HTML]` | HTML generation |
| `[CSS]` | CSS generation |
| `[ERROR]` | Any processing errors |

---

## Detected Elements

- `navbar` — horizontal bar at top of the page
- `sidebar` — vertical panel on the left
- `heading` — short text, likely a title
- `paragraph` — longer body text
- `button` — small, bounded interactive element
- `input` — text input field
- `form` — grouped form elements
- `card` — self-contained content block
- `table` — grid-structured data
- `image` — graphical placeholder

If an element cannot be confidently detected, it is returned as `{ "type": "unknown" }` and **excluded** from output. No components are fabricated.

---

## Troubleshooting

**`ImportError: libGL.so.1`** (Linux only)
```bash
# Ubuntu/Debian
sudo apt-get install libgl1-mesa-glx

# Or use headless OpenCV (already in requirements.txt)
pip install opencv-python-headless
```

**PaddleOCR model download fails**
The models download from HuggingFace on first run. If your network blocks it, download manually:
- Detection: `ch_PP-OCRv4_det`
- Recognition: `en_PP-OCRv4_rec`
- Classifier: `ch_ppocr_mobile_v2.0_cls`

Place in `~/.paddleocr/whl/`.

---

## License

MIT
