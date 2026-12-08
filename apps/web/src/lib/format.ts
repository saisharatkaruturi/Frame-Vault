export function formatBytes(n: number): string {
  if (n < 1024) return `${n} B`;
  if (n < 1024 * 1024) return `${(n / 1024).toFixed(1)} KB`;
  return `${(n / (1024 * 1024)).toFixed(1)} MB`;
}

export function formatDateTime(iso: string): string {
  return new Intl.DateTimeFormat(undefined, { dateStyle: "medium", timeStyle: "short" }).format(new Date(iso));
}

export const LANGUAGES: { code: string; name: string }[] = [
  { code: "en", name: "English" },
  { code: "te", name: "Telugu" },
  { code: "hi", name: "Hindi" },
];

export function languageName(code: string): string {
  return LANGUAGES.find((l) => l.code === code)?.name ?? code;
}

/** ISO 15924 script codes the extractor reports. */
export const SCRIPT_NAMES: Record<string, string> = {
  Latn: "Latin", Telu: "Telugu", Deva: "Devanagari", Zyyy: "Common",
};

export const FILE_TYPE_LABEL: Record<string, string> = { docx: "Word", pdf: "PDF", txt: "Text" };
