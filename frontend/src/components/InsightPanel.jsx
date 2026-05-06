export default function InsightPanel({ analysis, forecast, details, disclaimer }) {
  if (!analysis || !forecast) return null;

  return (
    <div className="panel">
      <h3>인사이트 및 신뢰도</h3>
      <p>{analysis.insight_summary}</p>
      <ul>
        {details?.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>

      <div className="confidence-grid">
        <div>3개월 신뢰도: {(forecast["3m"].confidence * 100).toFixed(1)}%</div>
        <div>6개월 신뢰도: {(forecast["6m"].confidence * 100).toFixed(1)}%</div>
        <div>1년 신뢰도: {(forecast["1y"].confidence * 100).toFixed(1)}%</div>
      </div>

      <small>{disclaimer}</small>
    </div>
  );
}
