import { useState } from "react";
import type { Category } from "../api/types";
import EntityPage from "../components/EntityPage";
import { Field, Select, TextInput } from "../components/ui";
import { api, apiErrorMessage } from "../api/client";

const TYPES = [
  { value: "income", label: "Income" },
  { value: "expense", label: "Expense" },
  { value: "transfer", label: "Transfer" },
];

export default function CategoriesPage() {
  return (
    <EntityPage<Category>
      title="Categories"
      url="/categories"
      columns={[
        { key: "name", header: "Name", render: (c) => c.name },
        {
          key: "category_type",
          header: "Type",
          render: (c) => (
            <span className={`badge ${c.category_type}`}>{c.category_type}</span>
          ),
        },
        {
          key: "color",
          header: "Color",
          render: (c) => (
            <span
              className="color-dot"
              style={{ backgroundColor: c.color }}
              title={c.color}
            />
          ),
        },
      ]}
      renderForm={({ initial, onSuccess, onCancel }) => (
        <CategoryForm initial={initial} onSuccess={onSuccess} onCancel={onCancel} />
      )}
    />
  );
}

function CategoryForm({
  initial,
  onSuccess,
  onCancel,
}: {
  initial?: Partial<Category>;
  onSuccess: () => void;
  onCancel: () => void;
}) {
  const [form, setForm] = useState({
    name: initial?.name ?? "",
    category_type: initial?.category_type ?? "expense",
    color: initial?.color ?? "#64748b",
    icon: initial?.icon ?? "",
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
        await api.patch(`/categories/${initial.id}/`, form);
      } else {
        await api.post("/categories/", form);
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
          value={form.category_type}
          onChange={(e) => set("category_type")(e.target.value)}
        >
          {TYPES.map((t) => (
            <option key={t.value} value={t.value}>
              {t.label}
            </option>
          ))}
        </Select>
      </Field>
      <Field label="Color">
        <input
          type="color"
          className="input color-input"
          value={form.color}
          onChange={(e) => set("color")(e.target.value)}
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