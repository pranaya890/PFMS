import { useEffect, useState } from "react";
import { api, apiErrorMessage } from "../api/client";
import type { Asset, Page, Reconciliation } from "../api/types";
import Spinner from "../components/Spinner";
import { Alert, Field, Modal, Select, TextInput } from "../components/ui";
import { currency, signedCurrency } from "../utils/format";

const PAGE_SIZE = 20;

export default function VerificationPage() {
  const [items, setItems] = useState<Reconciliation[]>([]);
  const [page, setPage] = useState(1);
  const [count, setCount] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [editing, setEditing] = useState<Reconciliation | null>(null);
  const [creating, setCreating] = useState(false);

  const load = () => {
    setLoading(true);
    api
      .get<Page<Reconciliation>>(`/verification/?page=${page}&page_size=${PAGE_SIZE}`)
      .then(({ data }) => {
        setItems(data.results);
        setCount(data.count);
      })
      .catch((e) => setError(apiErrorMessage(e)))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [page]);

  async function handleDelete(item: Reconciliation) {
    if (!window.confirm("Delete this reconciliation record?")) return;
    try {
      await api.delete(`/verification/${item.id}/`);
      load();
    } catch (e) {
      setError(apiErrorMessage(e));
    }
  }

  const totalPages = Math.max(1, Math.ceil(count / PAGE_SIZE));

  return (
    <div>
      <div className="page-head">
        <h1>Verification</h1>
        <button className="button primary" onClick={() => setCreating(true)}>
          + Reconcile
        </button>
      </div>
      <p className="muted">
        Compare an asset's expected balance (from your ledger) against the
        balance you believe it should have.
      </p>

      <Alert kind="error">{error}</Alert>

      {loading ? (
        <Spinner />
      ) : (
        <>
          <table className="table">
            <thead>
              <tr>
                <th>Asset</th>
                <th>Expected</th>
                <th>Statement</th>
                <th>Difference</th>
                <th>Status</th>
                <th>Reconciled</th>
                <th className="actions">Actions</th>
              </tr>
            </thead>
            <tbody>
              {items.map((r) => (
                <tr key={r.id}>
                  <td>{r.asset_name}</td>
                  <td>{currency(r.expected_balance)}</td>
                  <td>{currency(r.statement_balance)}</td>
                  <td className={Number(r.difference) < 0 ? "negative" : ""}>
                    {signedCurrency(r.difference)}
                  </td>
                  <td>
                    <span className={`badge ${r.status}`}>{r.status}</span>
                  </td>
                  <td>{new Date(r.reconciled_at).toLocaleString()}</td>
                  <td className="actions">
                    <button
                      className="link-button"
                      onClick={() => setEditing(r)}
                    >
                      Edit
                    </button>
                    <button
                      className="danger-link"
                      onClick={() => handleDelete(r)}
                    >
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
              {items.length === 0 && (
                <tr>
                  <td colSpan={7}>No reconciliations yet.</td>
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

      {(creating || editing) && (
        <Modal
          title={editing ? "Edit Reconciliation" : "New Reconciliation"}
          onClose={() => {
            setCreating(false);
            setEditing(null);
          }}
        >
          <ReconcileForm
            initial={editing}
            onSuccess={() => {
              setCreating(false);
              setEditing(null);
              load();
            }}
            onCancel={() => {
              setCreating(false);
              setEditing(null);
            }}
          />
        </Modal>
      )}
    </div>
  );
}

function ReconcileForm({
  initial,
  onSuccess,
  onCancel,
}: {
  initial: Reconciliation | null;
  onSuccess: () => void;
  onCancel: () => void;
}) {
  const [assets, setAssets] = useState<Asset[]>([]);
  const [assetId, setAssetId] = useState<number | "">(initial?.asset ?? "");
  const [statement, setStatement] = useState(initial?.statement_balance ?? "");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api
      .get<Page<Asset>>("/assets/?page_size=100")
      .then(({ data }) => setAssets(data.results))
      .catch(() => setError("Failed to load assets."));
  }, []);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      if (initial?.id) {
        await api.patch(`/verification/${initial.id}/`, {
          statement_balance: statement,
        });
      } else {
        await api.post("/verification/", {
          asset: assetId,
          statement_balance: statement,
        });
      }
      onSuccess();
    } catch (err) {
      setError(apiErrorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className="modal-body">
      <Alert kind="error">{error}</Alert>
      <Field label="Asset">
        <Select
          value={assetId}
          onChange={(e) => setAssetId(Number(e.target.value))}
          required
          disabled={Boolean(initial)}
        >
          <option value="" disabled>
            Select an asset…
          </option>
          {assets.map((a) => (
            <option key={a.id} value={a.id}>
              {a.name}
            </option>
          ))}
        </Select>
      </Field>
      <Field label="Statement Balance">
        <TextInput
          type="number"
          step="0.01"
          value={statement}
          onChange={(e) => setStatement(e.target.value)}
          autoFocus
          required
        />
      </Field>
      <div className="modal-actions">
        <button className="button" type="button" onClick={onCancel}>
          Cancel
        </button>
        <button className="button primary" disabled={busy} type="submit">
          {busy ? "Saving…" : initial ? "Update" : "Create"}
        </button>
      </div>
    </form>
  );
}