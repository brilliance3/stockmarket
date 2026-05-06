export default function MarketReconciliationPanel({ marketData, reconciliation, indicators }) {
  if (!marketData && !reconciliation && !indicators) return null;

  const latest = indicators?.latest || {};
  return (
    <div className="panel">
      <h3>실제 데이터 보정 (Alpha Vantage)</h3>
      {marketData ? (
        <div className="summary-grid">
          <div>심볼: {marketData.symbol}</div>
          <div>데이터 개수: {marketData.count}</div>
          <div>구간: {marketData.interval}</div>
          <div>최근 종가: {marketData.data?.[marketData.data.length - 1]?.close?.toFixed?.(2) ?? "-"}</div>
        </div>
      ) : (
        <p>현재 세션은 Alpha Vantage 키가 없어 이미지 데이터만 사용했습니다.</p>
      )}

      {reconciliation && (
        <>
          <h4>이미지 vs 실제 데이터 일치도</h4>
          <div className="summary-grid">
            <div>일치도: {(Number(reconciliation.match_score || 0) * 100).toFixed(1)}%</div>
            <div>추세 상관계수: {Number(reconciliation.trend_correlation || 0).toFixed(3)}</div>
            <div>현재가 오차율: {(Number(reconciliation.current_price_error_pct || 0) * 100).toFixed(2)}%</div>
          </div>
        </>
      )}

      {indicators?.latest && (
        <>
          <h4>기술지표(요약)</h4>
          <div className="summary-grid">
            <div>SMA20: {latest.sma_20?.toFixed?.(2) ?? "-"}</div>
            <div>SMA60: {latest.sma_60?.toFixed?.(2) ?? "-"}</div>
            <div>RSI14: {latest.rsi_14?.toFixed?.(2) ?? "-"}</div>
            <div>MACD: {latest.macd?.toFixed?.(3) ?? "-"}</div>
            <div>BB Upper: {latest.bbands_upper?.toFixed?.(2) ?? "-"}</div>
            <div>BB Lower: {latest.bbands_lower?.toFixed?.(2) ?? "-"}</div>
          </div>
        </>
      )}
    </div>
  );
}
