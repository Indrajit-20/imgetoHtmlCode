export function Header() {
  return (
    <header className="app-header">
      <div className="header-brand">
        <span className="header-icon">⚙</span>
        <span className="header-title">Screenshot to Code</span>
        <span className="header-badge">Offline</span>
      </div>
      <p className="header-sub">
        OpenCV · PaddleOCR · No AI APIs · No internet required
      </p>
    </header>
  );
}
