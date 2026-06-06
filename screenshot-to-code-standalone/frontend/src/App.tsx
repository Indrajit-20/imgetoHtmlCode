import { useState, useCallback } from "react";
import { UploadZone } from "@/components/UploadZone";
import { LogViewer } from "@/components/LogViewer";
import { CodeViewer } from "@/components/CodeViewer";
import { HtmlPreview } from "@/components/HtmlPreview";
import { TreeViewer } from "@/components/TreeViewer";
import { Header } from "@/components/Header";

export type AnalysisResult = {
  success: boolean;
  logs: string[];
  html: string;
  css: string;
  regions: Region[];
  tree: TreeNode;
  image_info: { width: number; height: number };
  error?: string;
};

export type Region = {
  type: string;
  x: number;
  y: number;
  w: number;
  h: number;
  text?: string;
  confidence: number;
};

export type TreeNode = {
  type: string;
  x: number;
  y: number;
  w: number;
  h: number;
  text?: string;
  confidence?: number;
  children: TreeNode[];
};

type Tab = "preview" | "html" | "css" | "tree" | "logs";

export default function App() {
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState<Tab>("preview");
  const [uploadedImageUrl, setUploadedImageUrl] = useState<string | null>(null);

  const handleAnalyze = useCallback(async (file: File) => {
    setLoading(true);
    setResult(null);
    setUploadedImageUrl(URL.createObjectURL(file));

    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await fetch("/backend/analyze", {
        method: "POST",
        body: formData,
      });
      const data: AnalysisResult = await res.json();
      setResult(data);
      if (data.success) {
        setActiveTab("preview");
      } else {
        setActiveTab("logs");
      }
    } catch (err) {
      setResult({
        success: false,
        logs: ["[ERROR] Could not reach the Python backend. Make sure it is running on port 8001."],
        html: "",
        css: "",
        regions: [],
        tree: { type: "root", x: 0, y: 0, w: 0, h: 0, children: [] },
        image_info: { width: 0, height: 0 },
        error: String(err),
      });
      setActiveTab("logs");
    } finally {
      setLoading(false);
    }
  }, []);

  const tabs: { id: Tab; label: string }[] = [
    { id: "preview", label: "Preview" },
    { id: "html", label: "HTML" },
    { id: "css", label: "CSS" },
    { id: "tree", label: "Tree" },
    { id: "logs", label: "Logs" },
  ];

  return (
    <div className="app-shell">
      <Header />

      <div className="workspace">
        <div className="left-panel">
          <UploadZone onAnalyze={handleAnalyze} loading={loading} />
          {uploadedImageUrl && (
            <div className="screenshot-preview">
              <p className="panel-label">Uploaded Screenshot</p>
              <img src={uploadedImageUrl} alt="Screenshot" className="screenshot-img" />
            </div>
          )}
        </div>

        <div className="right-panel">
          {!result && !loading && (
            <div className="empty-state">
              <div className="empty-icon">⬆</div>
              <p className="empty-title">Upload a screenshot to get started</p>
              <p className="empty-sub">
                OpenCV detects layout regions. PaddleOCR extracts text.<br />
                HTML &amp; CSS are generated from the detected structure.
              </p>
            </div>
          )}

          {loading && (
            <div className="empty-state">
              <div className="spinner" />
              <p className="empty-title">Analyzing screenshot…</p>
              <p className="empty-sub">Running OpenCV layout detection + PaddleOCR</p>
            </div>
          )}

          {result && (
            <div className="results-container">
              <div className="tabs-bar">
                {tabs.map((tab) => (
                  <button
                    key={tab.id}
                    className={`tab-btn ${activeTab === tab.id ? "tab-btn--active" : ""}`}
                    onClick={() => setActiveTab(tab.id)}
                  >
                    {tab.label}
                    {tab.id === "logs" && result.logs.length > 0 && (
                      <span className="tab-badge">{result.logs.length}</span>
                    )}
                  </button>
                ))}
              </div>

              <div className="tab-content">
                {activeTab === "preview" && (
                  <HtmlPreview html={result.html} css={result.css} />
                )}
                {activeTab === "html" && (
                  <CodeViewer code={result.html} language="html" filename="index.html" />
                )}
                {activeTab === "css" && (
                  <CodeViewer code={result.css} language="css" filename="styles.css" />
                )}
                {activeTab === "tree" && (
                  <TreeViewer tree={result.tree} />
                )}
                {activeTab === "logs" && (
                  <LogViewer logs={result.logs} success={result.success} />
                )}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
