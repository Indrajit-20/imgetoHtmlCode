type Props = {
  html: string;
  css: string;
};

export function HtmlPreview({ html, css }: Props) {
  if (!html) {
    return <div className="code-empty">No preview available.</div>;
  }

  const injected = html.replace(
    "</head>",
    `<style>${css}</style>\n</head>`
  );

  const blob = new Blob([injected], { type: "text/html" });
  const url = URL.createObjectURL(blob);

  return (
    <div className="html-preview-wrapper">
      <div className="preview-toolbar">
        <span className="code-filename">Live Preview</span>
        <a
          href={url}
          download="generated.html"
          className="code-btn"
        >
          Download HTML
        </a>
      </div>
      <iframe
        className="html-iframe"
        src={url}
        title="Generated HTML Preview"
        sandbox="allow-scripts allow-same-origin"
      />
    </div>
  );
}
