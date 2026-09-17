import { useState } from "react";
import type { Asset, Category, Expense } from "../api/types";
import EntityPage from "../components/EntityPage";
import { Field, Select, TextInput } from "../components/ui";
import { api, apiErrorMessage } from "../api/client";
import { currency, shortDate, todayISO } from "../utils/format";
import { useFetch } from "../hooks/useFetch";

export default function ExpensesPage() {
  const { data: categories } = useFetch<{ results: Category[] }>(
    "/categories/?category_type=expense&page_size=100",
    []
  );
  const { data: assets } = useFetch<{ results: Asset[] }>(
    "/assets/?is_active=true&page_size=100",
    []
  );

  const expenseCats = categories?.results ?? [];
  const assetList = assets?.results ?? [];

  return (
    <EntityPage<Expense>
      title="Expenses"
      url="/expenses"
      columns={[
        { key: "date", header: "Date", render: (r) => shortDate(r.date) },
        { key: "category", header: "Category", render: (r) => r.category_name },
        { key: "asset", header: "Asset", render: (r) => r.asset_name },
        { key: "amount", header: "Amount", render: (r) => <span className="negative">{currency(r.amount)}</span> },
      ]}
      renderForm={({ initial, onSuccess, onCancel }) => (
        <ExpenseForm
          categories={expenseCats}
          assets={assetList}
          initial={initial}
          onSuccess={onSuccess}
          onCancel={onCancel}
        />
      )}
    />
  );
}

function ExpenseForm({
  categories,
  assets,
  initial,
  onSuccess,
  onCancel,
}: {
  categories: Category[];
  assets: Asset[];
  initial?: Partial<Expense>;
  onSuccess: () => void;
  onCancel: () => void;
}) {
  const [form, setForm] = useState({
    category: initial?.category ?? "",
    asset: initial?.asset ?? "",
    amount: initial?.amount ?? "",
    date: initial?.date ?? todayISO(),
    note: initial?.note ?? "",
  });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const set = (k: keyof typeof form) => (v: string) =>
    setForm((p) => ({ ...p, [k]: v }));

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    try {
      const payload = { ...form, amount: Number(form.amount) };
      if (initial?.id) {
        await api.patch(`/expenses/${initial.id}/`, payload);
      } else {
        await api.post("/expenses/", payload);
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
      <Field label="Date">
        <TextInput
          type="date"
          value={form.date}
          onChange={(e) => set("date")(e.target.value)}
          required
        />
      </Field>
      <Field label="Category">
        <Select
          value={form.category}
          onChange={(e) => set("category")(e.target.value)}
          required
        >
          <option value="">Select…</option>
          {categories.map((c) => (
            <option key={c.id} value={c.id}>
              {c.name}
            </option>
          ))}
        </Select>
      </Field>
      <Field label="Paid from">
        <Select
          value={form.asset}
          onChange={(e) => set("asset")(e.target.value)}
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
      <Field label="Note">
        <TextInput
          value={form.note}
          onChange={(e) => set("note")(e.target.value)}
        />
      </Field>
      <div className="modal-actions">
        <button className="button" type="button" onClick={onCancel}>
          Cancel
        </button>
        <button className="button primary" disabled={busy} type="submit">
          {busy ? "Saving…" : initial?.id ? "Update" : "Record expense"}
        </button>
      </div>
    </form>
  );
}