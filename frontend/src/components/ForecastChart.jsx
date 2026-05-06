import {
  Area,
  AreaChart,
  CartesianGrid,
  Legend,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export default function ForecastChart({ points, forecast }) {
  if (!points?.length || !forecast) return null;

  const lastPrice = points[points.length - 1].price;
  const base = [
    { horizon: "Now", value: lastPrice, low: lastPrice, high: lastPrice },
    { horizon: "3M", value: forecast["3m"].base_price, low: forecast["3m"].low_price, high: forecast["3m"].high_price },
    { horizon: "6M", value: forecast["6m"].base_price, low: forecast["6m"].low_price, high: forecast["6m"].high_price },
    { horizon: "1Y", value: forecast["1y"].base_price, low: forecast["1y"].low_price, high: forecast["1y"].high_price },
  ];

  return (
    <div className="chart-card">
      <h3>예측 그래프 (3M / 6M / 1Y)</h3>
      <div className="chart-wrap">
        <ResponsiveContainer width="100%" height={320}>
          <AreaChart data={base}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="horizon" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Area type="monotone" dataKey="high" stroke="none" fill="#93c5fd" fillOpacity={0.35} />
            <Area type="monotone" dataKey="low" stroke="none" fill="#ffffff" fillOpacity={1} />
            <Line type="monotone" dataKey="value" stroke="#2563eb" strokeWidth={3} />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
