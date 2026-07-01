"use client";

import { FormEvent, useEffect, useState } from "react";
import { api, Settings } from "../../lib/api";

export default function SettingsPage() {
  const [settings, setSettings] = useState<Settings | null>(null);
  const [provider, setProvider] = useState<"openai" | "gemini">("openai");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .settings()
      .then((data) => {
        setSettings(data);
        setProvider(data.ai_provider);
      })
      .catch((error) => setError(error instanceof Error ? error.message : "Failed to load settings"));
  }, []);

  async function saveSettings(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    setMessage("");
    setError("");

    try {
      const updated = await api.updateSettings({
        name: String(form.get("name") ?? "User"),
        gmail_address: String(form.get("gmail_address") ?? ""),
        gmail_app_password: String(form.get("gmail_app_password") ?? ""),
        ai_provider: provider,
        openai_api_key: String(form.get("openai_api_key") ?? ""),
        openai_model: String(form.get("openai_model") ?? "gpt-4.1-mini"),
        gemini_api_key: String(form.get("gemini_api_key") ?? ""),
        gemini_model: String(form.get("gemini_model") ?? "gemini-3.5-flash"),
      });
      setSettings(updated);
      setMessage("Settings saved.");
      event.currentTarget.reset();
    } catch (error) {
      setError(error instanceof Error ? error.message : "Failed to save settings");
    }
  }

  return (
    <main className="page">
      <div className="page-header">
        <div>
          <h1 className="page-title">Settings</h1>
          <p className="page-subtitle">Configure email delivery and AI provider.</p>
        </div>
      </div>

      {error && <div className="empty-state">{error}</div>}
      {message && <div className="empty-state">{message}</div>}

      <form className="panel" onSubmit={saveSettings}>
        <h2>Email</h2>
        <div className="form-grid">
          <p>
            <label>Your Name</label>
            <input name="name" defaultValue={settings?.name ?? ""} />
          </p>
          <p>
            <label>Gmail Address</label>
            <input name="gmail_address" type="email" defaultValue={settings?.gmail_address ?? ""} />
          </p>
          <p className="full">
            <label>Gmail App Password</label>
            <input name="gmail_app_password" type="password" placeholder={settings?.has_gmail_app_password ? "Leave blank to keep current password" : ""} />
          </p>
        </div>

        <h2 style={{ marginTop: 24 }}>AI Provider</h2>
        <div className="form-grid">
          <p className="full">
            <label>Provider</label>
            <select value={provider} onChange={(event) => setProvider(event.target.value as "openai" | "gemini")}>
              <option value="openai">OpenAI</option>
              <option value="gemini">Gemini</option>
            </select>
          </p>

          {provider === "openai" ? (
            <>
              <p>
                <label>OpenAI API Key</label>
                <input name="openai_api_key" type="password" placeholder={settings?.has_openai_api_key ? "Leave blank to keep current key" : "sk-..."} />
              </p>
              <p>
                <label>OpenAI Model</label>
                <input name="openai_model" defaultValue={settings?.openai_model ?? "gpt-4.1-mini"} />
              </p>
              <input name="gemini_api_key" type="hidden" value="" />
              <input name="gemini_model" type="hidden" value={settings?.gemini_model ?? "gemini-3.5-flash"} />
            </>
          ) : (
            <>
              <p>
                <label>Gemini API Key</label>
                <input name="gemini_api_key" type="password" placeholder={settings?.has_gemini_api_key ? "Leave blank to keep current key" : "AI Studio API key"} />
              </p>
              <p>
                <label>Gemini Model</label>
                <input name="gemini_model" defaultValue={settings?.gemini_model ?? "gemini-3.5-flash"} />
              </p>
              <input name="openai_api_key" type="hidden" value="" />
              <input name="openai_model" type="hidden" value={settings?.openai_model ?? "gpt-4.1-mini"} />
            </>
          )}
        </div>

        <div className="actions">
          <button className="primary" type="submit">Save Settings</button>
        </div>
      </form>
    </main>
  );
}
