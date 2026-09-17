import type { DashboardSummary } from "../api/types";
import Spinner from "../components/Spinner";
import { Alert } from "../components/ui";
import { useFetch } from "../hooks/useFetch";
import { currency, shortDate } from "../utils/format";

export default function DashboardPage() {
  const {
    data,
    loading,
    error,
  } = useFetch<DashboardSummary>("/dashboard/summary/");

  if (loading) return <Spinner />;
  if (error || !data) return <Alert kind="error">{error ?? "Failed to load."}</Alert>;

  const cards = [
    { label: "Total Balance", value: data.total_balance, color: "#0ea5e9" },
    { label: "This Month Income", value: data.month_income, color: "#22c55e" },
    { label: "This Month Expenses", value: data.month_expense, color: "#ef4444" },
    { label: "This Month Savings", value: data.month_savings, color: "#8b5cf6" },
    { label: "Transferred This Month", value: data.month_transfer, color: "#f59e0b" },
  ];

  return (
    <div>
      <h1>Dashboard</h1>
      <div className="grid-4">
        {cards.map((c) => (
          <div key={c.label} className="card" style={{ borderTopColor: c.color }}>
            <span className="card-label">{c.label}</span>
            <span className="card-value" style={{ color: c.color }}>
              NPR {currency(c.value)}
            </span>
          </div>
        ))}
      </div>

      <h2>Your Assets</h2>
      <div className="asset-grid">
        {data.assets.map((a) => (
          <div key={a.id} className="asset-card">
            <span className="asset-type">{a.asset_type}</span>
            <strong>{a.name}</strong>
            <span className="asset-balance">{a.currency} {currency(a.balance)}</span>
          </div>
        ))}
        {data.assets.length === 0 && <p>No assets yet.</p>}
      </div>

      <div className="columns-2">
        <div>
          <h3>Recent Income</h3>
          <table className="compact-table">
            <thead>
              <tr>
                <th>Date</th>
                <th>Source</th>
                <th>Amount</th>
              </tr>
            </thead>
            <tbody>
              {data.recent_income.map((r) => (
                <tr key={r.id}>
                  <td>{shortDate(r.date)}</td>
                  <td>{r.source || r.category__name}</td>
                  <td className="positive">{currency(r.amount)}</td>
                </tr>
              ))}
              {data.recent_income.length === 0 && (
                <tr><td colSpan={3}>None this month.</td></tr>
              )}
            </tbody>
          </table>
        </div>

        <div>
          <h3>Recent Expenses</h3>
          <table className="compact-table">
            <thead>
              <tr>
                <th>Date</th>
                <th>Category</th>
                <th>Amount</th>
              </tr>
            </thead>
            <tbody>
              {data.recent_expense.map((r) => (
                <tr key={r.id}>
                  <td>{shortDate(r.date)}</td>
                  <td>{r.category__name}</td>
                  <td className="negative">{currency(r.amount)}</td>
                </tr>
              ))}
              {data.recent_expense.length === 0 && (
                <tr><td colSpan={3}>None this month.</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      <h2>Recent Transfers</h2>
      <table className="table">
        <thead>
          <tr>
            <th>Date</th>
            <th>From</th>
            <th>To</th>
            <th>Amount</th>
          </tr>
        </thead>
        <tbody>
          {data.recent_transfer.map((r) => (
            <tr key={r.id}>
              <td>{shortDate(r.date)}</td>
              <td>{r.from_asset__name}</td>
              <td>{r.to_asset__name}</td>
              <td>{currency(r.amount)}</td>
            </tr>
          ))}
          {data.recent_transfer.length === 0 && (
            <tr><td colSpan={4}>No transfers yet.</td></tr>
          )}
        </tbody>
      </table>
    </div>
  );
}