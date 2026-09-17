import { useState } from "react";
import type { Asset } from "../api/types";
import EntityPage from "../components/EntityPage";
import { Field, Select, TextInput } from "../components/ui";
import { api, apiErrorMessage } from "../api/client";
import { currency } from "../utils/format";

const ASSET_TYPES = [
  { value: "bank", label: "Bank" },
  { value: "cash", label: "Cash" },
  { value: "ewallet", label: "E-wallet" },
  { value: "card", label: "Card" },
  { value: "loan", label: "Loan" },
  { value: "investment", label: "Investment" },
  { value: "other", label: "Other" },
];

export default function AssetsPage() {
  return (
    <EntityPage<Asset>
      title="Assets"
      url="/assets"
      columns={[
        { key: "name", header: "Name", render: (a) => <strong>{a.name}</strong> },
        { key: "asset_type", header: "Type", render: (a) => a.asset_type },
        {
          key: "balance",
          header: "Balance",
          render: (a) => (
            <span className={Number(a.balance) < 0 ? "negative" : ""}>
              {a.currency} {currency(a.balance)}
            </span>
          ),
        },
      ]}
      renderForm={({ initial, onSuccess, onCancel }) => (
        <AssetForm initial={initial} onSuccess={onSuccess} onCancel={onCancel} />
      )}
    />
  );
}

function AssetForm({
  initial,
  onSuccess,
  onCancel,
}: {
  initial?: Partial<Asset>;
  onSuccess: () => void;
  onCancel: () => void;
}) {
  const [form, setForm] = useState({
    name: initial?.name ?? "",
    asset_type: initial?.asset_type ?? "bank",
    currency: initial?.currency ?? "NPR",
    opening_balance: initial?.opening_balance ?? "",
    notes: initial?.notes ?? "",
  });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const set = (k: keyof typeof form) => (v: string) =>
    setForm((p) => ({ ...p, [k]: v }));

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    try {
      if (initial?.id) {
        await api.patch(`/assets/${initial.id}/`, {
          name: form.name,
          asset_type: form.asset_type,
          currency: form.currency,
          notes: form.notes,
        });
      } else {
        await api.post("/assets/", {
          ...form,
          opening_balance: form.opening_balance || "0",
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
      {error && <p className="alert error">{error}</p>}
      <Field label="Name">
        <TextInput
          value={form.name}
          onChange={(e) => set("name")(e.target.value)}
          autoFocus
          required
        />
      </Field>
      <Field label="Type">
        <Select
          value={form.asset_type}
          onChange={(e) => set("asset_type")(e.target.value)}
        >
          {ASSET_TYPES.map((t) => (
            <option key={t.value} value={t.value}>
              {t.label}
            </option>
          ))}
        </Select>
      </Field>
      <Field label="Currency">
        <TextInput
          value={form.currency}
          onChange={(e) => set("currency")(e.target.value)}
        />
      </Field>
      {!initial?.id && (
        <Field label="Opening Balance">
          <TextInput
            type="number"
            step="0.01"
            value={form.opening_balance}
            onChange={(e) => set("opening_balance")(e.target.value)}
          />
        </Field>
      )}
      <Field label="Notes">
        <TextInput
          value={form.notes}
          onChange={(e) => set("notes")(e.target.value)}
        />
      </Field>
      <div className="modal-actions">
        <button className="button" type="button" onClick={onCancel}>
          Cancel
        </button>
        <button className="button primary" disabled={busy} type="submit">
          {busy ? "Saving…" : initial?.id ? "Update" : "Create"}
        </button>
      </div>
    </form>
  );
}