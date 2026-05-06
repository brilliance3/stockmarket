export const config = {
  runtime: "edge",
};

function seededNoise(seed) {
  const x = Math.sin(seed) * 10000;
  return x - Math.floor(x);
}

function makeSeries(seed, length = 180) {
  const start = new Date();
  const points = [];
  let price = 100 + seededNoise(seed) * 30;

  for (let i = length - 1; i >= 0; i -= 1) {
    const d = new Date(start);
    d.setDate(d.getDate() - i);
    const drift = (seededNoise(seed + i * 0.37) - 0.48) * 1.8;
    price = Math.max(20, price + drift);
    points.push({
      date: d.toISOString().slice(0, 10),
      price: Number(price.toFixed(2)),
    });
  }
  return points;
}

export default async function handler(req) {
  if (req.method !== "POST") {
    return new Response(JSON.stringify({ detail: "Method not allowed" }), {
      status: 405,
      headers: { "content-type": "application/json" },
    });
  }

  try {
    const form = await req.formData();
    const symbol = (form.get("symbol") || "UNKNOWN").toString();
    const image = form.get("image");

    if (!image || typeof image === "string") {
      return new Response(JSON.stringify({ detail: "이미지 파일이 필요합니다." }), {
        status: 400,
        headers: { "content-type": "application/json" },
      });
    }

    const seed = image.size || 1234;
    const points = makeSeries(seed, 180);
    const currentPrice = points[points.length - 1].price;

    const trendUp = currentPrice > points[Math.max(0, points.length - 30)].price;
    const trend = trendUp ? "uptrend" : "downtrend";
    const trendStrength = Math.abs(currentPrice - points[points.length - 30].price) > 8 ? "strong" : "moderate";

    const forecastBase = {
      "3m": trendUp ? 0.06 : -0.04,
      "6m": trendUp ? 0.09 : -0.06,
      "1y": trendUp ? 0.12 : -0.09,
    };

    const forecast = Object.entries(forecastBase).reduce((acc, [k, r], idx) => {
      const base = currentPrice * (1 + r);
      const band = idx === 0 ? 0.1 : idx === 1 ? 0.16 : 0.24;
      acc[k] = {
        base_price: Number(base.toFixed(2)),
        low_price: Number((base * (1 - band)).toFixed(2)),
        high_price: Number((base * (1 + band)).toFixed(2)),
        expected_return: r,
        direction: r > 0 ? "up" : "down",
        confidence: Number((0.78 - idx * 0.12).toFixed(2)),
        explanation: `${k.toUpperCase()} 구간 예측입니다. 신뢰구간은 변동성 기반 밴드입니다.`,
      };
      return acc;
    }, {});

    const body = {
      success: true,
      analysis_id: `vercel_${Date.now()}`,
      symbol,
      current_price: currentPrice,
      extraction: {
        period: "6M",
        price_min: Math.min(...points.map((p) => p.price)),
        price_max: Math.max(...points.map((p) => p.price)),
        data_points_count: points.length,
        extraction_confidence: 0.74,
        ocr_confidence: 0.7,
        image_quality_score: 0.82,
        chart_detection_confidence: 0.8,
        chart_bbox: { x: 0, y: 0, width: 0, height: 0 },
        warnings: [
          "Vercel 데모 분석 모드입니다. 정밀 OCR/OpenCV 엔진은 Cloud Run 백엔드 연결 시 활성화됩니다.",
        ],
      },
      analysis: {
        trend,
        trend_strength: trendStrength,
        volatility: "medium",
        support_levels: [Number((currentPrice * 0.92).toFixed(2)), Number((currentPrice * 0.88).toFixed(2))],
        resistance_levels: [Number((currentPrice * 1.06).toFixed(2)), Number((currentPrice * 1.1).toFixed(2))],
        insight_summary:
          trendUp
            ? "최근 구간은 완만한 상승 우위 흐름입니다."
            : "최근 구간은 조정성 하락 흐름이 관찰됩니다.",
        overall_confidence: 0.66,
        generated_at: new Date().toISOString(),
      },
      eda: {
        descriptive_stats: {
          mean: currentPrice,
          median: currentPrice,
          std: 4.2,
          min: Math.min(...points.map((p) => p.price)),
          max: Math.max(...points.map((p) => p.price)),
          q1: currentPrice * 0.95,
          q3: currentPrice * 1.05,
          iqr: currentPrice * 0.1,
        },
        return_distribution: {
          daily_mean: 0.0012,
          daily_std: 0.013,
          skewness: 0.08,
          kurtosis: -0.31,
          positive_days_ratio: 0.54,
          negative_days_ratio: 0.46,
        },
        risk_metrics: {
          max_drawdown: -0.12,
          rolling_volatility_20d: 0.015,
          outlier_count_iqr: 2,
        },
        phase_analysis: [
          { phase: "phase_1", return_pct: 2.1 },
          { phase: "phase_2", return_pct: -0.8 },
          { phase: "phase_3", return_pct: 3.4 },
        ],
        eda_summary: [
          "Vercel 데모 EDA 지표입니다.",
          "실제 OpenCV/OCR 기반 정밀 EDA는 Python 백엔드 연결 시 사용됩니다.",
        ],
      },
      forecast,
      report: {
        markdown: [
          "# 이미지 기반 주가 분석 리포트 (데모)",
          "",
          `- 종목: ${symbol}`,
          `- 현재가(복원): ${currentPrice.toFixed(2)}`,
          `- 추세: ${trend}`,
          "",
          "## 예측",
          `- 3M: ${forecast["3m"].base_price.toFixed(2)} (신뢰도 ${(forecast["3m"].confidence * 100).toFixed(1)}%)`,
          `- 6M: ${forecast["6m"].base_price.toFixed(2)} (신뢰도 ${(forecast["6m"].confidence * 100).toFixed(1)}%)`,
          `- 1Y: ${forecast["1y"].base_price.toFixed(2)} (신뢰도 ${(forecast["1y"].confidence * 100).toFixed(1)}%)`,
          "",
          "※ Vercel 데모 모드 리포트입니다.",
        ].join("\n"),
      },
      market_data: null,
      reconciliation: null,
      indicators: null,
      charts: {
        reconstructed_chart_url: null,
        analysis_chart_url: null,
        forecast_chart_url: null,
        result_card_url: null,
      },
      reconstructed_points: points,
      insight_details: [
        "Vercel 즉시 배포 확인용 데모 분석 결과입니다.",
        "정밀 이미지 추출은 Python(OpenCV/OCR) 백엔드에서 수행됩니다.",
        "배포 즉시 UI/업로드/결과 페이지 검증이 가능합니다.",
      ],
      disclaimer:
        "본 서비스의 분석 결과는 참고용 정보이며 투자 권유가 아닙니다. 투자 판단과 책임은 사용자 본인에게 있습니다.",
    };

    return new Response(JSON.stringify(body), {
      status: 200,
      headers: { "content-type": "application/json" },
    });
  } catch (error) {
    return new Response(JSON.stringify({ detail: "분석 처리 중 오류가 발생했습니다.", error: String(error) }), {
      status: 500,
      headers: { "content-type": "application/json" },
    });
  }
}
