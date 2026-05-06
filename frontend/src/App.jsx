import { analyzeChart } from "./api/analysisApi";
import ForecastChart from "./components/ForecastChart";
import EdaPanel from "./components/EdaPanel";
import ImageUploader from "./components/ImageUploader";
import InsightPanel from "./components/InsightPanel";
import MarketReconciliationPanel from "./components/MarketReconciliationPanel";
import ReconstructedChart from "./components/ReconstructedChart";
import ReportPanel from "./components/ReportPanel";
import { useAnalysisStore } from "./store/useAnalysisStore";

function ResultSummary({ result }) {
  if (!result) return null;
  return (
    <div className="panel">
      <h3>추출 데이터 요약</h3>
      <div className="summary-grid">
        <div>종목: {result.symbol}</div>
        <div>현재가(복원): {result.current_price.toFixed(2)}</div>
        <div>추세: {result.analysis.trend}</div>
        <div>추세 강도: {result.analysis.trend_strength}</div>
        <div>변동성: {result.analysis.volatility}</div>
        <div>포인트 수: {result.extraction.data_points_count}</div>
      </div>
      {result.extraction.warnings?.length > 0 && (
        <>
          <h4>품질/추출 경고</h4>
          <ul>
            {result.extraction.warnings.map((w) => (
              <li key={w}>{w}</li>
            ))}
          </ul>
        </>
      )}
    </div>
  );
}

export default function App() {
  const {
    file,
    previewUrl,
    symbol,
    loading,
    result,
    error,
    setFile,
    setSymbol,
    setLoading,
    setResult,
    setError,
  } = useAnalysisStore();

  async function onAnalyze() {
    if (!file) return setError("먼저 차트 이미지를 업로드하세요.");
    setLoading(true);
    try {
      const data = await analyzeChart({ file, symbol, mode: "basic", saveResult: false });
      setResult(data);
    } catch (err) {
      setError(err?.response?.data?.detail || "분석 요청 중 오류가 발생했습니다.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="container">
      <h1>ChartVision Forecast</h1>
      <p className="subtitle">주가 차트 이미지 기반 데이터 추출 · 분석 · 3M/6M/1Y 예측</p>

      <div className="panel">
        <ImageUploader onFileSelect={setFile} />
        <input
          className="text-input"
          placeholder="종목 티커 입력 (예: AAPL, MSFT, 005930.KS)"
          value={symbol}
          onChange={(e) => setSymbol(e.target.value)}
        />
        <button className="primary-btn" onClick={onAnalyze} disabled={loading}>
          {loading ? "분석 중..." : "분석 시작"}
        </button>
        {error && <p className="error">{error}</p>}
      </div>

      {previewUrl && (
        <div className="panel">
          <h3>원본 이미지</h3>
          <img src={previewUrl} alt="업로드된 차트" className="preview" />
        </div>
      )}

      <ResultSummary result={result} />
      <MarketReconciliationPanel
        marketData={result?.market_data}
        reconciliation={result?.reconciliation}
        indicators={result?.indicators}
      />
      <EdaPanel eda={result?.eda} />
      <ReconstructedChart points={result?.reconstructed_points} />
      <ForecastChart points={result?.reconstructed_points} forecast={result?.forecast} />
      <InsightPanel
        analysis={result?.analysis}
        forecast={result?.forecast}
        details={result?.insight_details}
        disclaimer={result?.disclaimer}
      />
      <ReportPanel report={result?.report} symbol={result?.symbol} />
    </main>
  );
}
