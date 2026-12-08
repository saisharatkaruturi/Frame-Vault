"use client";

import { useId, useState, type FormEvent } from "react";
import { ErrorNotice } from "@/components/ui";
import { fieldMessages, type Project, type ProjectCreate } from "@/lib/api";
import { LANGUAGES } from "@/lib/format";

type Values = Required<Pick<ProjectCreate, "title" | "primary_language" | "dialogue_languages" | "format_profile" |
  "paper_size" | "preservation_mode">> & { logline: string };

const DEFAULTS: Values = {
  title: "", logline: "", primary_language: "en", dialogue_languages: [], format_profile: "hollywood",
  paper_size: "letter", preservation_mode: "strict",
};

export function ProjectForm({ initial, submitLabel, busyLabel, onSubmit }: {
  initial?: Project;
  submitLabel: string;
  busyLabel: string;
  onSubmit: (values: Values) => Promise<void>;
}) {
  const id = useId();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const [fields, setFields] = useState<Record<string, string>>({});
  const start: Values = initial ? {
    title: initial.title, logline: initial.logline ?? "", primary_language: initial.primary_language,
    dialogue_languages: initial.dialogue_languages,
    format_profile: initial.format_profile as Values["format_profile"],
    paper_size: initial.paper_size as Values["paper_size"],
    preservation_mode: initial.preservation_mode as Values["preservation_mode"],
  } : DEFAULTS;

  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const f = new FormData(e.currentTarget);
    const values: Values = {
      title: String(f.get("title") ?? "").trim(),
      logline: String(f.get("logline") ?? "").trim(),
      primary_language: String(f.get("primary_language")),
      dialogue_languages: f.getAll("dialogue_languages").map(String),
      format_profile: f.get("format_profile") as Values["format_profile"],
      paper_size: f.get("paper_size") as Values["paper_size"],
      preservation_mode: f.get("preservation_mode") as Values["preservation_mode"],
    };
    if (!values.title) { setFields({ title: "Give the project a title." }); return; }
    setFields({}); setError(null); setBusy(true);
    try {
      await onSubmit(values);
    } catch (err) {
      setFields(fieldMessages(err));
      setError(err);
    } finally {
      setBusy(false);
    }
  }

  const radio = (name: keyof Values, options: [string, string][]) => options.map(([value, label]) => (
    <label key={value}>
      <input type="radio" name={name} value={value} defaultChecked={start[name] === value} /> {label}
    </label>
  ));

  return (
    <form onSubmit={submit} noValidate className="card">
      {error ? <div style={{ marginBottom: 16 }}><ErrorNotice error={error} /></div> : null}
      <div className="field">
        <label htmlFor={`${id}-title`}>Title</label>
        <input id={`${id}-title`} name="title" type="text" maxLength={200} defaultValue={start.title} required
          aria-invalid={!!fields.title} aria-describedby={fields.title ? `${id}-title-error` : undefined} />
        {fields.title && <span className="error" id={`${id}-title-error`}>{fields.title}</span>}
      </div>
      <div className="field">
        <label htmlFor={`${id}-logline`}>Logline <span className="muted">(optional)</span></label>
        <textarea id={`${id}-logline`} name="logline" maxLength={2000} defaultValue={start.logline} />
        {fields.logline && <span className="error">{fields.logline}</span>}
      </div>
      <div className="field">
        <label htmlFor={`${id}-lang`}>Story language</label>
        <select id={`${id}-lang`} name="primary_language" defaultValue={start.primary_language}>
          {LANGUAGES.map((l) => <option key={l.code} value={l.code}>{l.name}</option>)}
        </select>
      </div>
      <fieldset className="field">
        <legend>Dialogue languages</legend>
        <div className="checks">
          {LANGUAGES.map((l) => (
            <label key={l.code}>
              <input type="checkbox" name="dialogue_languages" value={l.code}
                defaultChecked={start.dialogue_languages.includes(l.code)} /> {l.name}
            </label>
          ))}
        </div>
      </fieldset>
      <fieldset className="field">
        <legend>Format profile</legend>
        <div className="checks">{radio("format_profile", [["hollywood", "Hollywood"], ["indian_base", "Indian (base)"]])}</div>
      </fieldset>
      <fieldset className="field">
        <legend>Paper size</legend>
        <div className="checks">{radio("paper_size", [["letter", "US Letter"], ["a4", "A4"]])}</div>
      </fieldset>
      <fieldset className="field">
        <legend>Story preservation</legend>
        <div className="checks">{radio("preservation_mode", [["strict", "Strict"], ["flexible", "Flexible"]])}</div>
        <span className="hint">Strict keeps every event, character and line of meaning from your story.</span>
      </fieldset>
      <button className="btn btn-primary" type="submit" disabled={busy}>
        {busy && <span className="spinner" aria-hidden="true" />}{busy ? busyLabel : submitLabel}
      </button>
    </form>
  );
}
