export default function EdaPanel({ eda }) {
  if (!eda) return null;

  const ds = eda.descriptive_stats || {};
  const rd = eda.return_distribution || {};
  const risk = eda.risk_metrics || {};

  return (
    <div className="panel">
      <h3>EDA 분석 요약</h3>
      <div className="summary-grid">
        <div>평균: {Number(ds.mean || 0).toFixed(2)}</div>
        <div>중앙값: {Number(ds.median || 0).toFixed(2)}</div>
        <div>표준편차: {Number(ds.std || 0).toFixed(2)}</div>
        <div>IQR: {Number(ds.iqr || 0).toFixed(2)}</div>
        <div>일간 평균수익률: {(Number(rd.daily_mean || 0) * 100).toFixed(3)}%</div>
        <div>일간 변동성: {(Number(rd.daily_std || 0) * 100).toFixed(3)}%</div>
        <div>최대낙폭(MDD): {(Number(risk.max_drawdown || 0) * 100).toFixed(2)}%</div>
        <div>IQR 이상치 개수: {risk.outlier_count_iqr ?? 0}</div>
      </div>

      {Array.isArray(eda.phase_analysis) && eda.phase_analysis.length > 0 && (
        <>
          <h4>구간별 수익률</h4>
          <ul>
            {eda.phase_analysis.map((p) => (
              <li key={p.phase}>
                {p.phase}: {Number(p.return_pct || 0).toFixed(2)}%
              </li>
            ))}
          </ul>
        </>
      )}

      {Array.isArray(eda.eda_summary) && eda.eda_summary.length > 0 && (
        <ul>
          {eda.eda_summary.map((line) => (
            <li key={line}>{line}</li>
          ))}
        </ul>
      )}
    </div>
  );
}
