function downloadTextFile(filename, content) {
  const blob = new Blob([content], { type: "text/markdown;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

export default function ReportPanel({ report, symbol }) {
  const markdown = report?.markdown;
  if (!markdown) return null;

  return (
    <div className="panel">
      <h3>자동 생성 리포트 (Markdown)</h3>
      <button
        className="primary-btn"
        onClick={() => downloadTextFile(`${symbol || "analysis"}-report.md`, markdown)}
      >
        리포트 다운로드 (.md)
      </button>
      <pre className="report-preview">{markdown}</pre>
    </div>
  );
}
