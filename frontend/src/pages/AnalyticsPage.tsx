import { useEffect, useState } from "react";
import { api, apiErrorMessage } from "../api/client";
import type { CategoryBreakdown, TrendMonth } from "../api/types";
import Spinner from "../components/Spinner";
import { Alert, Select } from "../components/ui";
import { currency } from "../utils/format";

export default function AnalyticsPage() {
  const [months, setMonths] = useState<TrendMonth[]>([]);
  const [breakdown, setBreakdown] = useState<CategoryBreakdown | null>(null);
  const [kind, setKind] = useState<"expense" | "income">("expense");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setLoading(true);
    setError(null);
    Promise.all([
      api.get<{ months: TrendMonth[] }>("/analytics/expense-trends/", {
        params: { months: 6 },
      }),
      api.get<CategoryBreakdown>("/analytics/spending-by-category/", {
        params: { type: kind },
      }),
    ])
      .then(([trends, byCat]) => {
        setMonths(trends.data.months);
        setBreakdown(byCat.data);
      })
      .catch((e) => setError(apiErrorMessage(e)))
      .finally(() => setLoading(false));
  }, [kind]);

  if (loading) return <Spinner />;
  if (error) return <Alert kind="error">{error}</Alert>;

  const maxExpense = Math.max(
    1,
    ...months.map((m) => Number(m.expense)),
    ...months.map((m) => Number(m.income))
  );

  return (
    <div>
      <h1>Analytics</h1>

      <h3>Last 6 months — income vs expense</h3>
      <div className="bar-chart">
        {months.map((m, i) => {
          const label = new Date(0, m.month - 1).toLocaleString("en", {
            month: "short",
          });
          return (
            <div key={i} className="bar-group">
              <div className="bar-track">
                <div
                  className="bar income"
                  style={{ height: `${(Number(m.income) / maxExpense) * 100}%` }}
                  title={`Income ${currency(m.income)}`}
                />
                <div
                  className="bar expense"
                  style={{
                    height: `${(Number(m.expense) / maxExpense) * 100}%`,
                  }}
                  title={`Expense ${currency(m.expense)}`}
                />
              </div>
              <span className="bar-label">
                {label} · {m.savings_rate}%
              </span>
            </div>
          );
        })}
      </div>

      <div className="page-head">
        <h3>Category breakdown</h3>
        <Select value={kind} onChange={(e) => setKind(e.target.value as "expense" | "income")}>
          <option value="expense">Expenses</option>
          <option value="income">Income</option>
        </Select>
      </div>
      {breakdown && (
        <>
          <table className="table">
            <thead>
              <tr>
                <th>Category</th>
                <th>Amount</th>
                <th>Share</th>
              </tr>
            </thead>
            <tbody>
              {breakdown.breakdown.map((row, i) => (
                <tr key={i}>
                  <td>{row.category__name}</td>
                  <td>{currency(row.total)}</td>
                  <td>
                    <div className="share-bar">
                      <div
                        className="share-fill"
                        style={{ width: `${row.share}%` }}
                      />
                      <span className="share-text">{row.share}%</span>
                    </div>
                  </td>
                </tr>
              ))}
              {breakdown.breakdown.length === 0 && (
                <tr>
                  <td colSpan={3}>Nothing recorded.</td>
                </tr>
              )}
            </tbody>
          </table>
          <p className="muted">
            Grand total: <strong>{currency(breakdown.grand_total)}</strong>
          </p>
        </>
      )}
    </div>
  );
}