export interface ModelInput {
  /** Essay title/question. */
  question_essay: string;
  /** Essay wrapped with <para-body>…</para-body>. */
  essay: string;
  /** Chat history keyed by turn or section (pass-through to model). */
  chat_history: Record<number, { role: string; content: string }[]>;
  /** Previous essay versions (wrapped), keyed by version number. */
  essay_versions: Record<number, string>;
  /** Feature flags / perf toggles used by the model. */
  perf_AM: boolean;
  /** Opaque memory bag passed through as-is. */
  memory: any;
}
