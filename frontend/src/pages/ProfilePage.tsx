import { type FormEvent, useState } from "react";
import { useAuth } from "../auth/AuthContext";
import { api, apiErrorMessage } from "../api/client";
import type { User } from "../api/types";
import { Alert, Field, TextInput } from "../components/ui";
import { shortDate } from "../utils/format";

export default function ProfilePage() {
  const { user } = useAuth();
  const formReady = Boolean(user);

  return (
    <div>
      <div className="page-head">
        <h1>Profile</h1>
      </div>
      {formReady && <ProfileForm key={user?.id} initial={user} />}
    </div>
  );
}

function ProfileForm({ initial }: { initial: User }) {
  const [form, setForm] = useState({
    email: initial.email ?? "",
    first_name: initial.first_name ?? "",
    last_name: initial.last_name ?? "",
  });
  const [infoMsg, setInfoMsg] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const [pw, setPw] = useState({
    old_password: "",
    new_password: "",
    new_password2: "",
  });
  const [pwMsg, setPwMsg] = useState("");
  const [pwError, setPwError] = useState("");
  const [pwBusy, setPwBusy] = useState(false);

  const set = (k: keyof typeof form) => (v: string) =>
    setForm((p) => ({ ...p, [k]: v }));

  async function saveProfile(e: FormEvent) {
    e.preventDefault();
    setError("");
    setInfoMsg("");
    setBusy(true);
    try {
      await api.patch<User>("/auth/profile/", form);
      setInfoMsg("Profile updated.");
    } catch (err) {
      setError(apiErrorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  async function changePassword(e: FormEvent) {
    e.preventDefault();
    setPwError("");
    setPwMsg("");
    if (pw.new_password !== pw.new_password2) {
      setPwError("Passwords do not match.");
      return;
    }
    setPwBusy(true);
    try {
      await api.post("/auth/change-password/", {
        old_password: pw.old_password,
        new_password: pw.new_password,
      });
      setPwMsg("Password changed successfully.");
      setPw({ old_password: "", new_password: "", new_password2: "" });
    } catch (err) {
      setPwError(apiErrorMessage(err));
    } finally {
      setPwBusy(false);
    }
  }

  return (
    <div className="profile-grid">
      <form onSubmit={saveProfile} className="card">
        <h3>Personal information</h3>
        <Alert kind="error">{error}</Alert>
        <Alert kind="success">{infoMsg}</Alert>
        <p className="muted">
          <strong>Username:</strong> {initial.username}
        </p>
        <p className="muted">
          <strong>Member since:</strong> {shortDate(initial.date_joined)}
        </p>
        <Field label="Email">
          <TextInput
            type="email"
            value={form.email}
            onChange={(e) => set("email")(e.target.value)}
            required
          />
        </Field>
        <Field label="First name">
          <TextInput
            value={form.first_name}
            onChange={(e) => set("first_name")(e.target.value)}
          />
        </Field>
        <Field label="Last name">
          <TextInput
            value={form.last_name}
            onChange={(e) => set("last_name")(e.target.value)}
          />
        </Field>
        <div className="modal-actions">
          <button className="button primary" disabled={busy} type="submit">
            {busy ? "Saving…" : "Save changes"}
          </button>
        </div>
      </form>

      <form onSubmit={changePassword} className="card">
        <h3>Change password</h3>
        <Alert kind="error">{pwError}</Alert>
        <Alert kind="success">{pwMsg}</Alert>
        <Field label="Current password">
          <TextInput
            type="password"
            value={pw.old_password}
            onChange={(e) => setPw((p) => ({ ...p, old_password: e.target.value }))}
            required
          />
        </Field>
        <Field label="New password">
          <TextInput
            type="password"
            value={pw.new_password}
            onChange={(e) => setPw((p) => ({ ...p, new_password: e.target.value }))}
            required
          />
        </Field>
        <Field label="Confirm new password">
          <TextInput
            type="password"
            value={pw.new_password2}
            onChange={(e) => setPw((p) => ({ ...p, new_password2: e.target.value }))}
            required
          />
        </Field>
        <div className="modal-actions">
          <button className="button primary" disabled={pwBusy} type="submit">
            {pwBusy ? "Updating…" : "Update password"}
          </button>
        </div>
      </form>
    </div>
  );
}