import { type ReactNode, useCallback, useEffect, useState } from "react";
import { api, apiErrorMessage } from "../api/client";
import type { Page } from "../api/types";
import Spinner from "./Spinner";
import { Alert, ConfirmDelete, Modal } from "./ui";

interface Column<T> {
  key: string;
  header: string;
  render: (row: T) => ReactNode;
}

interface EntityPageProps<T extends { id: number | string }> {
  title: string;
  url: string;
  columns: Column<T>[];
  renderForm: (props: {
    initial?: Partial<T>;
    onSuccess: () => void;
    onCancel: () => void;
  }) => ReactNode;
}

export default function EntityPage<T extends { id: number | string }>({
  title,
  url,
  columns,
  renderForm,
}: EntityPageProps<T>) {
  const [data, setData] = useState<T[]>([]);
  const [page, setPage] = useState(1);
  const [count, setCount] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [modal, setModal] = useState<Partial<T> | null>(null);

  const pageSize = 20;
  const load = useCallback(() => {
    setLoading(true);
    api
      .get<Page<T>>(`${url}?page=${page}`)
      .then(({ data }) => {
        setData(data.results);
        setCount(data.count);
      })
      .catch((e) => setError(apiErrorMessage(e)))
      .finally(() => setLoading(false));
  }, [page, url]);

  useEffect(() => load(), [load]);

  const totalPages = Math.max(1, Math.ceil(count / pageSize));

  async function handleDelete(id: number | string) {
    await api.delete(`${url}/${id}/`);
    load();
  }

  return (
    <div>
      <div className="page-head">
        <h1>{title}</h1>
        <button className="button primary" onClick={() => setModal({})}>
          + New
        </button>
      </div>
      <Alert kind="error">{error}</Alert>
      {loading ? (
        <Spinner />
      ) : (
        <>
          <table className="table">
            <thead>
              <tr>
                {columns.map((c) => (
                  <th key={c.key}>{c.header}</th>
                ))}
                <th className="actions">Actions</th>
              </tr>
            </thead>
            <tbody>
              {data.map((row) => (
                <tr key={row.id}>
                  {columns.map((c) => (
                    <td key={c.key}>{c.render(row)}</td>
                  ))}
                  <td className="actions">
                    <button
                      className="link-button"
                      onClick={() => setModal(row)}
                    >
                      Edit
                    </button>
                    <ConfirmDelete onDelete={() => handleDelete(row.id)} />
                  </td>
                </tr>
              ))}
              {data.length === 0 && (
                <tr>
                  <td colSpan={columns.length + 1}>No records found.</td>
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
                Page {page} / {totalPages}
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
        </>
      )}
      {modal !== null && (
        <Modal
          title={modal.id ? `Edit ${title.slice(0, -1)}` : `New ${title.slice(0, -1)}`}
          onClose={() => setModal(null)}
        >
          {renderForm({
            initial: modal,
            onSuccess: () => {
              setModal(null);
              load();
            },
            onCancel: () => setModal(null),
          })}
        </Modal>
      )}
    </div>
  );
}