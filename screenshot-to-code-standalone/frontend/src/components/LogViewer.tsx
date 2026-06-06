type Props = {
  logs: string[];
  success: boolean;
};

const TAG_COLORS: Record<string, string> = {
  "[UPLOAD]": "#60a5fa",
  "[OCR]": "#34d399",
  "[LAYOUT]": "#f59e0b",
  "[COMPONENTS]": "#a78bfa",
  "[TREE]": "#fb7185",
  "[HTML]": "#38bdf8",
  "[CSS]": "#4ade80",
  "[ERROR]": "#f87171",
};

function colorizeLog(line: string): { tag: string; rest: string; color: string } {
  for (const [tag, color] of Object.entries(TAG_COLORS)) {
    if (line.startsWith(tag)) {
      return { tag, rest: line.slice(tag.length), color };
    }
  }
  return { tag: "", rest: line, color: "#94a3b8" };
}

export function LogViewer({ logs, success }: Props) {
  return (
    <div className="log-viewer">
      <div className={`log-status ${success ? "log-status--ok" : "log-status--err"}`}>
        {success ? "✓ Analysis complete" : "✗ Analysis failed"}
        <span className="log-count">{logs.length} log entries</span>
      </div>
      <div className="log-body">
        {logs.length === 0 && (
          <p className="log-empty">No logs captured.</p>
        )}
        {logs.map((line, i) => {
          const { tag, rest, color } = colorizeLog(line);
          return (
            <div key={i} className="log-line">
              <span className="log-index">{String(i + 1).padStart(3, "0")}</span>
              {tag && (
                <span className="log-tag" style={{ color }}>
                  {tag}
                </span>
              )}
              <span className="log-rest">{rest}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
