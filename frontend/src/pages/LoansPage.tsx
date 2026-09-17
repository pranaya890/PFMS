import { useEffect, useState } from "react";
import { api, apiErrorMessage } from "../api/client";
import type { Asset, Page } from "../api/types";
import Spinner from "../components/Spinner";
import { Alert, Field, Modal, Select, TextInput } from "../components/ui";
import { currency, todayISO } from "../utils/format";

export default function LoansPage() {
  const [loans, setLoans] = useState<Asset[]>([]);
  const [mainAssets, setMainAssets] = useState<Asset[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [creating, setCreating] = useState(false);
  const [action, setAction] = useState<{
    loan: Asset;
    kind: "lend" | "repay";
  } | null>(null);

  const load = () => {
    setLoading(true);
    Promise.all([
      api
        .get<Page<Asset>>("/assets/?asset_type=loan&is_active=true&page_size=100")
        .then(({ data }) => setLoans(data.results)),
      api
        .get<Page<Asset>>("/assets/?is_active=true&page_size=100")
        .then(({ data }) =>
          setMainAssets(data.results.filter((a) => a.asset_type !== "loan"))
        )
        .catch(() => setMainAssets([])),
    ])
      .catch((e) => setError(apiErrorMessage(e)))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div>
      <div className="page-head">
        <h1>Loans (money lent)</h1>
        <button className="button primary" onClick={() => setCreating(true)}>
          + New loan
        </button>
      </div>
      <p className="muted">
        Track money you gave to someone. When they pay it back, record the
        repayment and it returns to your main balance.
      </p>

      <Alert kind="error">{error}</Alert>

      {loading ? (
        <Spinner />
      ) : loans.length === 0 ? (
        <p className="muted">No loans yet. Create one to get started.</p>
      ) : (
        <div className="asset-grid">
          {loans.map((loan) => {
            const outstanding = Number(loan.balance);
            return (
              <div className="asset-card" key={loan.id}>
                <span className="card-label">{loan.asset_type}</span>
                <span className="card-value">{loan.name}</span>
                <span className="muted">
                  Outstanding:{" "}
                  <strong>
                    {loan.currency} {currency(outstanding)}
                  </strong>
                </span>
                <div className="modal-actions">
                  <button
                    className="button"
                    onClick={() => setAction({ loan, kind: "lend" })}
                  >
                    + Give money
                  </button>
                  <button
                    className="button primary"
                    disabled={outstanding <= 0}
                    onClick={() => setAction({ loan, kind: "repay" })}
                  >
                    ← Money returned
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {creating && (
        <Modal
          title="New loan"
          onClose={() => setCreating(false)}
        >
          <NewLoanForm
            onSuccess={() => {
              setCreating(false);
              load();
            }}
            onCancel={() => setCreating(false)}
          />
        </Modal>
      )}

      {action && (
        <Modal
          title={
            action.kind === "lend"
              ? `Give money to ${action.loan.name}`
              : `Receive repayment from ${action.loan.name}`
          }
          onClose={() => setAction(null)}
        >
          <LoanTransferForm
            loan={action.loan}
            kind={action.kind}
            mainAssets={mainAssets}
            onSuccess={() => {
              setAction(null);
              load();
            }}
            onCancel={() => setAction(null)}
          />
        </Modal>
      )}
    </div>
  );
}

function NewLoanForm({
  onSuccess,
  onCancel,
}: {
  onSuccess: () => void;
  onCancel: () => void;
}) {
  const [name, setName] = useState("");
  const [currency, setCurrency] = useState("NPR");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await api.post("/assets/", {
        name,
        asset_type: "loan",
        currency,
        opening_balance: 0,
      });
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
      <Field label="Who did you lend to?">
        <TextInput
          value={name}
          onChange={(e) => setName(e.target.value)}
          autoFocus
          required
        />
      </Field>
      <Field label="Currency">
        <TextInput
          value={currency}
          onChange={(e) => setCurrency(e.target.value)}
        />
      </Field>
      <div className="modal-actions">
        <button className="button" type="button" onClick={onCancel}>
          Cancel
        </button>
        <button className="button primary" disabled={busy} type="submit">
          {busy ? "Saving…" : "Create loan"}
        </button>
      </div>
    </form>
  );
}

function LoanTransferForm({
  loan,
  kind,
  mainAssets,
  onSuccess,
  onCancel,
}: {
  loan: Asset;
  kind: "lend" | "repay";
  mainAssets: Asset[];
  onSuccess: () => void;
  onCancel: () => void;
}) {
  const [otherId, setOtherId] = useState<number | "">("");
  const [amount, setAmount] = useState("");
  const [date, setDate] = useState(todayISO());
  const [remark, setRemark] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    const payload =
      kind === "lend"
        ? {
            from_asset: otherId,
            to_asset: loan.id,
            amount: Number(amount),
            fee: 0,
            date,
            note: remark,
          }
        : {
            from_asset: loan.id,
            to_asset: otherId,
            amount: Number(amount),
            fee: 0,
            date,
            note: remark,
          };
    try {
      await api.post("/transfers/", payload);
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
      <Field label={kind === "lend" ? "From (your account)" : "Back to (your account)"}>
        <Select
          value={otherId}
          onChange={(e) => setOtherId(Number(e.target.value))}
          required
        >
          <option value="" disabled>
            Select an account…
          </option>
          {mainAssets.map((a) => (
            <option key={a.id} value={a.id}>
              {a.name} ({a.currency} {currency(a.balance)})
            </option>
          ))}
        </Select>
      </Field>
      <Field label="Amount">
        <TextInput
          type="number"
          step="0.01"
          min="0"
          value={amount}
          onChange={(e) => setAmount(e.target.value)}
          autoFocus
          required
        />
      </Field>
      <Field label="Date">
        <TextInput
          type="date"
          value={date}
          onChange={(e) => setDate(e.target.value)}
          required
        />
      </Field>
      <Field label="Note">
        <TextInput
          value={remark}
          onChange={(e) => setRemark(e.target.value)}
        />
      </Field>
      <div className="modal-actions">
        <button className="button" type="button" onClick={onCancel}>
          Cancel
        </button>
        <button className="button primary" disabled={busy} type="submit">
          {busy ? "Saving…" : kind === "lend" ? "Record money given" : "Record repayment"}
        </button>
      </div>
    </form>
  );
}