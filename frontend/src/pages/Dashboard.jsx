import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from "recharts";
import { TrendingUp, TrendingDown, Target, CreditCard } from "lucide-react";

const fmt = (n) => "₹" + new Intl.NumberFormat("en-IN", { maximumFractionDigits: 0 }).format(n);

const CATEGORY_ICONS = {
  Dining: "🍽️", Grocery: "🛒", Fuel: "⛽", Utilities: "💡", Travel: "✈️",
  Shopping: "🛍️", Entertainment: "🎬", Insurance: "🛡️", EMI: "💳", Rent: "🏠",
  "Wallet Load": "📱", Health: "🏥", Education: "📚", International: "🌍", Online: "🌐", Other: "📦",
};

const COLORS = ["#3b82f6", "#22c55e", "#eab308", "#ef4444", "#a855f7", "#ec4899", "#14b8a6", "#f97316"];

export default function Dashboard({ analysis, cards }) {
  if (!analysis) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <CreditCard className="w-16 h-16 text-gray-600 mx-auto mb-4" />
          <h2 className="text-xl font-semibold text-gray-400 mb-2">No analysis yet</h2>
          <p className="text-gray-500">Upload a credit card statement to get started.</p>
        </div>
      </div>
    );
  }

  const { summary, categories, card_comparison, recommendations } = analysis;
  const categoryData = Object.entries(categories)
    .map(([name, data]) => ({ name, ...data }))
    .sort((a, b) => b.spend - a.spend);

  const pieData = categoryData.slice(0, 8).map((c) => ({
    name: c.name,
    value: c.spend,
  }));

  return (
    <div className="p-4 md:p-8 max-w-6xl mx-auto">
      <h1 className="text-xl md:text-2xl font-bold mb-6 md:mb-8">Points Dashboard</h1>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3 md:gap-4 mb-6 md:mb-8">
        {[
          { label: "Total Spend", value: fmt(summary.total_spend), sub: `${summary.transaction_count} txns`, icon: CreditCard, color: "text-gray-300" },
          { label: "Points Earned", value: fmt(summary.total_earned), sub: "reward value", icon: TrendingUp, color: "text-green-400" },
          { label: "Missed Rewards", value: fmt(summary.total_missed), sub: "could've earned", icon: TrendingDown, color: summary.total_missed > 0 ? "text-red-400" : "text-green-400" },
          { label: "Efficiency", value: `${summary.efficiency_pct}%`, sub: summary.efficiency_pct >= 90 ? "Excellent!" : "Room to improve", icon: Target, color: summary.efficiency_pct >= 80 ? "text-green-400" : "text-yellow-400" },
        ].map((kpi, i) => (
          <div key={i} className="bg-dark-800 rounded-xl p-4 md:p-5 border border-dark-700">
            <div className="flex justify-between items-start mb-2 md:mb-3">
              <span className="text-[10px] md:text-xs text-gray-500 font-semibold uppercase tracking-wide">{kpi.label}</span>
              <kpi.icon className={`w-4 h-4 ${kpi.color}`} />
            </div>
            <div className={`text-xl md:text-2xl font-bold font-mono ${kpi.color}`}>{kpi.value}</div>
            <div className="text-[10px] md:text-xs text-gray-500 mt-1">{kpi.sub}</div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 md:gap-6 mb-6 md:mb-8">
        {/* Spend by Category Bar Chart */}
        <div className="md:col-span-2 bg-dark-800 rounded-xl p-4 md:p-6 border border-dark-700">
          <h3 className="text-sm font-semibold text-gray-400 mb-4">Spend by Category</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={categoryData.slice(0, 8)} layout="vertical">
              <XAxis type="number" tickFormatter={(v) => `₹${(v / 1000).toFixed(0)}k`} stroke="#475569" fontSize={11} />
              <YAxis type="category" dataKey="name" width={80} stroke="#475569" fontSize={11} />
              <Tooltip
                contentStyle={{ background: "#1e293b", border: "1px solid #334155", borderRadius: 8 }}
                formatter={(v) => [fmt(v), "Spend"]}
              />
              <Bar dataKey="spend" fill="#3b82f6" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Pie Chart */}
        <div className="bg-dark-800 rounded-xl p-4 md:p-6 border border-dark-700">
          <h3 className="text-sm font-semibold text-gray-400 mb-4">Spend Split</h3>
          <ResponsiveContainer width="100%" height={240}>
            <PieChart>
              <Pie data={pieData} cx="50%" cy="50%" innerRadius={50} outerRadius={80} dataKey="value" paddingAngle={2}>
                {pieData.map((_, i) => (
                  <Cell key={i} fill={COLORS[i % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip
                contentStyle={{ background: "#1e293b", border: "1px solid #334155", borderRadius: 8, fontSize: 12 }}
                formatter={(v) => [fmt(v)]}
              />
            </PieChart>
          </ResponsiveContainer>
          <div className="flex flex-wrap gap-2 mt-2">
            {pieData.map((d, i) => (
              <span key={d.name} className="text-[10px] text-gray-400 flex items-center gap-1">
                <span className="w-2 h-2 rounded-full" style={{ background: COLORS[i % COLORS.length] }} />
                {d.name}
              </span>
            ))}
          </div>
        </div>
      </div>

      {/* Card Comparison */}
      {card_comparison && card_comparison.length > 1 && (
        <div className="bg-dark-800 rounded-xl p-4 md:p-6 border border-dark-700 mb-6 md:mb-8">
          <h3 className="text-sm font-semibold text-gray-400 mb-4">Card Comparison — Same Spends</h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3">
            {card_comparison.map((cc) => (
              <div
                key={cc.card_id}
                className={`rounded-lg p-4 border ${
                  cc.is_current ? "border-blue-500/50 bg-blue-500/5" : "border-dark-700 bg-dark-900"
                }`}
              >
                <div className="text-sm font-semibold">{cc.card_name}</div>
                {cc.is_current && <div className="text-[10px] text-blue-400 font-semibold mt-0.5">CURRENT</div>}
                <div className="text-xl font-bold text-green-400 font-mono mt-2">{fmt(cc.total_value)}</div>
                <div className="text-[11px] text-gray-500 mt-1">reward value</div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Recommendations */}
      {recommendations && recommendations.length > 0 && (
        <div className="bg-dark-800 rounded-xl p-4 md:p-6 border border-dark-700">
          <h3 className="text-sm font-semibold text-gray-400 mb-4">Recommendations</h3>
          <div className="space-y-3">
            {recommendations.map((rec, i) => (
              <div key={i} className="bg-dark-900 rounded-lg p-3 md:p-4 border border-dark-700 flex flex-col sm:flex-row sm:justify-between sm:items-start gap-2">
                <div>
                  <div className="text-xs md:text-sm font-semibold">
                    {CATEGORY_ICONS[rec.category]} Switch to {rec.switch_to} for {rec.category}
                  </div>
                  <div className="text-[11px] md:text-xs text-gray-400 mt-1">
                    {rec.count} transactions totaling {fmt(rec.spend)}. You'd earn {fmt(rec.extra_value)} more.
                  </div>
                </div>
                <span className="bg-red-500/10 text-red-400 px-3 py-1 rounded-md text-xs md:text-sm font-bold font-mono self-start">
                  +{fmt(rec.extra_value)}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
