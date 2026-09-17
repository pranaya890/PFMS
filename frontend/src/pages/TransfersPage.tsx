import { useState } from "react";
import type { Asset, Transfer } from "../api/types";
import EntityPage from "../components/EntityPage";
import { Field, Select, TextInput } from "../components/ui";
import { api, apiErrorMessage } from "../api/client";
import { currency, shortDate, todayISO } from "../utils/format";
import { useFetch } from "../hooks/useFetch";

export default function TransfersPage() {
  const { data: assets } = useFetch<{ results: Asset[] }>(
    "/assets/?is_active=true&page_size=100",
    []
  );
  const assetList = assets?.results ?? [];

  return (
    <EntityPage<Transfer>
      title="Transfers"
      url="/transfers"
      columns={[
        { key: "date", header: "Date", render: (r) => shortDate(r.date) },
        {
          key: "route",
          header: "Route",
          render: (r) => (
            <>
              {r.from_asset_name}
              <span className="arrow"> → </span>
              {r.to_asset_name}
            </>
          ),
        },
        { key: "amount", header: "Amount", render: (r) => currency(r.amount) },
        { key: "fee", header: "Fee", render: (r) => currency(r.fee) },
      ]}
      renderForm={({ initial, onSuccess, onCancel }) => (
        <TransferForm
          assets={assetList}
          initial={initial}
          onSuccess={onSuccess}
          onCancel={onCancel}
        />
      )}
    />
  );
}

function TransferForm({
  assets,
  initial,
  onSuccess,
  onCancel,
}: {
  assets: Asset[];
  initial?: Partial<Transfer>;
  onSuccess: () => void;
  onCancel: () => void;
}) {
  const [form, setForm] = useState({
    from_asset: initial?.from_asset ?? "",
    to_asset: initial?.to_asset ?? "",
    amount: initial?.amount ?? "",
    fee: initial?.fee ?? "",
    date: initial?.date ?? todayISO(),
    note: initial?.note ?? "",
  });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const set = (k: keyof typeof form) => (v: string) =>
    setForm((p) => ({ ...p, [k]: v }));

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    if (form.from_asset && form.to_asset && form.from_asset === form.to_asset) {
      setError("Source and destination assets must differ.");
      return;
    }
    setBusy(true);
    try {
      const payload = {
        ...form,
        amount: Number(form.amount),
        fee: Number(form.fee || 0),
      };
      if (initial?.id) {
        await api.patch(`/transfers/${initial.id}/`, payload);
      } else {
        await api.post("/transfers/", payload);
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
      {error && <p className="alert error">{error}</p>}
      <Field label="From">
        <Select
          value={form.from_asset}
          onChange={(e) => set("from_asset")(e.target.value)}
          required
        >
          <option value="">Select…</option>
          {assets.map((a) => (
            <option key={a.id} value={a.id}>
              {a.name}
            </option>
          ))}
        </Select>
      </Field>
      <Field label="To">
        <Select
          value={form.to_asset}
          onChange={(e) => set("to_asset")(e.target.value)}
          required
        >
          <option value="">Select…</option>
          {assets.map((a) => (
            <option key={a.id} value={a.id}>
              {a.name}
            </option>
          ))}
        </Select>
      </Field>
      <Field label="Amount">
        <TextInput
          type="number"
          step="0.01"
          min="0"
          value={form.amount}
          onChange={(e) => set("amount")(e.target.value)}
          autoFocus
          required
        />
      </Field>
      <Field label="Fee (deducted from sender)">
        <TextInput
          type="number"
          step="0.01"
          min="0"
          value={form.fee}
          onChange={(e) => set("fee")(e.target.value)}
        />
      </Field>
      <Field label="Date">
        <TextInput
          type="date"
          value={form.date}
          onChange={(e) => set("date")(e.target.value)}
          required
        />
      </Field>
      <div className="modal-actions">
        <button className="button" type="button" onClick={onCancel}>
          Cancel
        </button>
        <button className="button primary" disabled={busy} type="submit">
          {busy ? "Saving…" : initial?.id ? "Update" : "Make transfer"}
        </button>
      </div>
    </form>
  );
}