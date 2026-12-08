"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useId, useState, type FormEvent } from "react";
import { ErrorNotice } from "@/components/ui";
import { api, ApiError, fieldMessages, type Me } from "@/lib/api";
import { safeNext } from "@/lib/session";

const MIN_PASSWORD = 12;

export function AuthForm({ mode }: { mode: "login" | "register" }) {
  const router = useRouter();
  const id = useId();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const [fields, setFields] = useState<Record<string, string>>({});
  const register = mode === "register";

  // Already signed in? Skip the form.
  useEffect(() => {
    api<Me>("/auth/me").then(() => router.replace(safeNext(new URLSearchParams(window.location.search).get("next"))))
      .catch(() => undefined);
  }, [router]);

  async function onSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    const body: Record<string, string> = {
      email: String(form.get("email") ?? "").trim(),
      password: String(form.get("password") ?? ""),
    };
    const local: Record<string, string> = {};
    if (register) {
      body.display_name = String(form.get("display_name") ?? "").trim();
      if (!body.display_name) local.display_name = "Enter your name.";
      if (body.password.length < MIN_PASSWORD) local.password = `Use at least ${MIN_PASSWORD} characters.`;
    }
    if (!body.email) local.email = "Enter your email address.";
    if (!body.password && !local.password) local.password = "Enter your password.";
    setFields(local);
    setError(null);
    if (Object.keys(local).length) return;
    setBusy(true);
    try {
      await api<Me>(register ? "/auth/register" : "/auth/login", { method: "POST", json: body });
      router.replace(safeNext(new URLSearchParams(window.location.search).get("next")));
    } catch (err) {
      setFields(fieldMessages(err));
      setError(err);
      setBusy(false);
    }
  }

  const err = (name: string) => fields[name] && (
    <span className="error" id={`${id}-${name}-error`}>{fields[name]}</span>
  );
  const described = (name: string, hint?: string) =>
    [fields[name] ? `${id}-${name}-error` : "", hint ?? ""].filter(Boolean).join(" ") || undefined;
  const generalError = error instanceof ApiError && !(error.code === "validation_error" && Object.keys(fields).length);

  return (
    <main className="centered" id="main">
      <div className="card auth-card">
        <p className="brand">Frame<span>Vault</span></p>
        <h1>{register ? "Create your account" : "Sign in"}</h1>
        <p className="muted">
          {register ? "Your stories stay private to your workspace." : "Welcome back. Your projects are waiting."}
        </p>
        {generalError && <div style={{ marginBottom: 16 }}><ErrorNotice error={error} /></div>}
        <form onSubmit={onSubmit} noValidate>
          {register && (
            <div className="field">
              <label htmlFor={`${id}-name`}>Your name</label>
              <input id={`${id}-name`} name="display_name" type="text" autoComplete="name" maxLength={100}
                aria-invalid={!!fields.display_name} aria-describedby={described("display_name")} />
              {err("display_name")}
            </div>
          )}
          <div className="field">
            <label htmlFor={`${id}-email`}>Email</label>
            <input id={`${id}-email`} name="email" type="email" autoComplete="email" required
              aria-invalid={!!fields.email} aria-describedby={described("email")} />
            {err("email")}
          </div>
          <div className="field">
            <label htmlFor={`${id}-password`}>Password</label>
            <input id={`${id}-password`} name="password" type="password" required
              autoComplete={register ? "new-password" : "current-password"}
              aria-invalid={!!fields.password} aria-describedby={described("password", register ? `${id}-pw-hint` : undefined)} />
            {register && <span className="hint" id={`${id}-pw-hint`}>At least {MIN_PASSWORD} characters.</span>}
            {err("password")}
          </div>
          <button className="btn btn-primary btn-block" type="submit" disabled={busy}>
            {busy && <span className="spinner" aria-hidden="true" />}
            {register ? (busy ? "Creating account…" : "Create account") : (busy ? "Signing in…" : "Sign in")}
          </button>
        </form>
        <p className="small" style={{ marginTop: 16, marginBottom: 0 }}>
          {register
            ? <>Already have an account? <Link href="/login">Sign in</Link></>
            : <>New to FrameVault? <Link href="/register">Create an account</Link></>}
        </p>
      </div>
    </main>
  );
}
