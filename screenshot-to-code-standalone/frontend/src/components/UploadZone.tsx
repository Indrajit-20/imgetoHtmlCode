import { useCallback, useRef, useState, DragEvent, ChangeEvent } from "react";

type Props = {
  onAnalyze: (file: File) => void;
  loading: boolean;
};

export function UploadZone({ onAnalyze, loading }: Props) {
  const [dragging, setDragging] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleFile = useCallback(
    (file: File) => {
      if (!file.type.startsWith("image/")) return;
      onAnalyze(file);
    },
    [onAnalyze]
  );

  const onDrop = useCallback(
    (e: DragEvent<HTMLDivElement>) => {
      e.preventDefault();
      setDragging(false);
      const file = e.dataTransfer.files[0];
      if (file) handleFile(file);
    },
    [handleFile]
  );

  const onDragOver = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setDragging(true);
  };

  const onDragLeave = () => setDragging(false);

  const onChange = (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) handleFile(file);
    e.target.value = "";
  };

  return (
    <div className="upload-section">
      <p className="panel-label">Input</p>
      <div
        className={`upload-zone ${dragging ? "upload-zone--drag" : ""} ${loading ? "upload-zone--loading" : ""}`}
        onDrop={onDrop}
        onDragOver={onDragOver}
        onDragLeave={onDragLeave}
        onClick={() => !loading && inputRef.current?.click()}
      >
        <input
          ref={inputRef}
          type="file"
          accept="image/*"
          className="upload-input"
          onChange={onChange}
          disabled={loading}
        />
        {loading ? (
          <>
            <div className="spinner upload-spinner" />
            <p className="upload-text">Processing…</p>
          </>
        ) : (
          <>
            <div className="upload-icon">🖼</div>
            <p className="upload-text">Drop a screenshot here</p>
            <p className="upload-hint">or click to browse · PNG, JPG, WEBP</p>
          </>
        )}
      </div>
    </div>
  );
}
