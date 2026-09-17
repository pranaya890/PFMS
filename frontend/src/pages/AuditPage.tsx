import { useState } from "react";
import type { Page } from "../api/types";
import Spinner from "../components/Spinner";
import { Alert } from "../components/ui";
import { useFetch } from "../hooks/useFetch";

interface AuditLog {
  id: number;
  action: "created" | "updated" | "deleted";
  model_name: string;
  object_id: number;
  summary: string;
  created_at: string;
}

const PAGE_SIZE = 50;

export default function AuditPage() {
  const [page, setPage] = useState(1);
  const { data, loading, error } = useFetch<Page<AuditLog>>(
    `/audit/?page=${page}&page_size=${PAGE_SIZE}`,
    [page]
  );

  if (loading) return <Spinner />;
  if (error || !data) return <Alert kind="error">{error ?? "Failed to load."}</Alert>;

  const totalPages = Math.max(1, Math.ceil(data.count / PAGE_SIZE));

  return (
    <div>
      <h1>Audit Log</h1>
      <p className="muted">
        Automatically recorded changes to your financial records.
      </p>
      <table className="table">
        <thead>
          <tr>
            <th>When</th>
            <th>Action</th>
            <th>Record</th>
            <th>Details</th>
          </tr>
        </thead>
        <tbody>
          {data.results.map((log) => (
            <tr key={log.id}>
              <td>{new Date(log.created_at).toLocaleString()}</td>
              <td>
                <span className={`badge ${log.action}`}>{log.action}</span>
              </td>
              <td>
                {log.model_name} #{log.object_id}
              </td>
              <td>{log.summary}</td>
            </tr>
          ))}
          {data.results.length === 0 && (
            <tr>
              <td colSpan={4}>No activity recorded yet.</td>
            </tr>
          )}
        </tbody>
      </table>
      {totalPages > 1 && (
        <div className="pagination">
          <button
            className="button"
            disabled={page <= 1}
            onClick={() => setPage((p) => p - 1)}
          >
            ← Prev
          </button>
          <span>
            Page {page} / {totalPages} ({data.count} entries)
          </span>
          <button
            className="button"
            disabled={page >= totalPages}
            onClick={() => setPage((p) => p + 1)}
          >
            Next →
          </button>
        </div>
      )}
    </div>
  );
}