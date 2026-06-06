import { useState } from "react";

type Props = {
  code: string;
  language: "html" | "css";
  filename: string;
};

export function CodeViewer({ code, language, filename }: Props) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    await navigator.clipboard.writeText(code);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownload = () => {
    const blob = new Blob([code], { type: "text/plain" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  };

  if (!code) {
    return <div className="code-empty">No code generated.</div>;
  }

  return (
    <div className="code-viewer">
      <div className="code-toolbar">
        <span className="code-filename">{filename}</span>
        <div className="code-actions">
          <button className="code-btn" onClick={handleCopy}>
            {copied ? "✓ Copied" : "Copy"}
          </button>
          <button className="code-btn" onClick={handleDownload}>
            Download
          </button>
        </div>
      </div>
      <pre className="code-pre">
        <code className={`language-${language}`}>{code}</code>
      </pre>
    </div>
  );
}
