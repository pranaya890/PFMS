import { useEffect, useState } from "react";
import { api, apiErrorMessage } from "../api/client";
import type { ReportMonth } from "../api/types";
import Spinner from "../components/Spinner";
import { Alert, Field, Select } from "../components/ui";
import { currency } from "../utils/format";

const MONTHS = Array.from({ length: 12 }, (_, i) => i + 1);

export default function ReportsPage() {
  const [year, setYear] = useState(new Date().getFullYear());
  const [month, setMonth] = useState(new Date().getMonth() + 1);
  const [report, setReport] = useState<ReportMonth | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setLoading(true);
    setError(null);
    api
      .get<ReportMonth>("/reports/monthly-summary/", { params: { year, month } })
      .then(({ data }) => setReport(data))
      .catch((e) => setError(apiErrorMessage(e)))
      .finally(() => setLoading(false));
  }, [year, month]);

  function downloadCSV() {
    api
      .get<Blob>("/reports/export/", { responseType: "blob" })
      .then(({ data }) => {
        const url = URL.createObjectURL(data);
        const a = document.createElement("a");
        a.href = url;
        a.download = "pfms_ledger.csv";
        a.click();
        URL.revokeObjectURL(url);
      })
      .catch((e) => setError(apiErrorMessage(e)));
  }

  return (
    <div>
      <div className="page-head">
        <h1>Reports</h1>
        <button className="button" onClick={downloadCSV}>
          ⬇ Export CSV
        </button>
      </div>

      <div className="filter-row">
        <Field label="Year">
          <Select
            value={year}
            onChange={(e) => setYear(Number(e.target.value))}
          >
            {Array.from({ length: 6 }, (_, i) => {
              const y = new Date().getFullYear() - 5 + i;
              return (
                <option key={y} value={y}>
                  {y}
                </option>
              );
            })}
          </Select>
        </Field>
        <Field label="Month">
          <Select
            value={month}
            onChange={(e) => setMonth(Number(e.target.value))}
          >
            {MONTHS.map((m) => (
              <option key={m} value={m}>
                {new Date(0, m - 1).toLocaleString("en", { month: "long" })}
              </option>
            ))}
          </Select>
        </Field>
      </div>

      <Alert kind="error">{error}</Alert>

      {loading ? (
        <Spinner />
      ) : report ? (
        <>
          <div className="grid-3">
            <div className="card">
              <span className="card-label">Income</span>
              <span className="card-value positive">
                {currency(report.total_income)}
              </span>
            </div>
            <div className="card">
              <span className="card-label">Expense</span>
              <span className="card-value negative">
                {currency(report.total_expense)}
              </span>
            </div>
            <div className="card" style={{ borderTopColor: "#8b5cf6" }}>
              <span className="card-label">Savings</span>
              <span className="card-value">{currency(report.savings)}</span>
            </div>
          </div>

          <div className="columns-2">
            <div>
              <h3>Income by category</h3>
              <table className="table">
                <thead>
                  <tr>
                    <th>Category</th>
                    <th>Total</th>
                  </tr>
                </thead>
                <tbody>
                  {report.income_by_category.map((c, i) => (
                    <tr key={i}>
                      <td>{c.name}</td>
                      <td className="positive">{currency(c.total)}</td>
                    </tr>
                  ))}
                  {report.income_by_category.length === 0 && (
                    <tr>
                      <td colSpan={2}>No income recorded.</td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
            <div>
              <h3>Expense by category</h3>
              <table className="table">
                <thead>
                  <tr>
                    <th>Category</th>
                    <th>Total</th>
                  </tr>
                </thead>
                <tbody>
                  {report.expense_by_category.map((c, i) => (
                    <tr key={i}>
                      <td>{c.name}</td>
                      <td className="negative">{currency(c.total)}</td>
                    </tr>
                  ))}
                  {report.expense_by_category.length === 0 && (
                    <tr>
                      <td colSpan={2}>No expenses recorded.</td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  );
}