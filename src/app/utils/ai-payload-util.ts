import { ChatMessage } from 'src/app/interfaces/chat-message.model';
import { EssayVersion } from 'src/app/interfaces/essay-version.model';
import { ModelInput } from 'src/app/models/launch_main/model-input.model';
import { ModelOutput } from '../models/launch_main/model-output.model';

/** Regex that detects a single <para-body>…</para-body> wrapper. */
const PARA_BODY_RE = /<\s*para-body\s*>[\s\S]*<\s*\/\s*para-body\s*>/i;
/** Regex that extracts inner text from <para-body>…</para-body>. */
const PARA_BODY_EXTRACT_RE = /<\s*para-body\s*>([\s\S]*?)<\s*\/\s*para-body\s*>/i;

/* #region Timestamp helpers */
/** Normalize Firebase Timestamp-like values into millis for sorting. */
export function toMillis(ts: any): number {
  return typeof ts?.toMillis === 'function' ? ts.toMillis() : 0;
}
/* #endregion */

/* #region Message helpers */
/** Returns a new array of messages ordered by timestamp ascending (oldest → newest). */
export function orderMessagesAscending(messages: ChatMessage[] = []): ChatMessage[] {
  return [...messages].sort((a, b) => toMillis(a.timestamp) - toMillis(b.timestamp));
}
/* #endregion */

/* #region Para-body helpers */
/** Returns true if text is already wrapped with <para-body>. */
function isWrappedWithParaBody(text: string): boolean {
  return PARA_BODY_RE.test(text ?? '');
}

/** Wraps text in a single <para-body>…</para-body> wrapper. */
export function wrapParaBody(text: string): string {
  if (!text) return '<para-body></para-body>';
  return isWrappedWithParaBody(text) ? text : `<para-body>${text}</para-body>`;
}

/** Removes a single <para-body>…</para-body> wrapper (for editor display). */
export function unwrapParaBody(text: string): string {
  if (!text) return '';
  const m = text.match(PARA_BODY_EXTRACT_RE);
  return m ? m[1] : text;
}
/* #endregion */

/* #region JSON helpers */
/** Safely parses a value if it's a JSON string; otherwise returns it as-is. */
export function parseMaybeJson<T = any>(val: any): T | any {
  if (typeof val !== 'string') return val;
  try {
    return JSON.parse(val) as T;
  } catch {
    return val;
  }
}

/** Stringify to JSON; passes strings through; falls back to "{}" for nullish. */
export function stringifyMaybeJson(val: any): string {
  if (val == null) return '{}';
  return typeof val === 'string' ? val : JSON.stringify(val);
}
/* #endregion */

/* #region Chat / versions payload helpers */
/**
 * Builds chat_history as {"0":[{role,content}], "1":[...], ...} for the model.
 * Ordered by timestamp ascending.
 */
function buildChatHistory(
  messages: ChatMessage[] = []
): Record<string, { role: 'user' | 'AI'; content: string }[]> {
  const ordered = orderMessagesAscending(messages);
  const rec: Record<string, { role: 'user' | 'AI'; content: string }[]> = {};
  ordered.forEach((m, i) => {
    rec[String(i)] = [{ role: m.sender as 'user' | 'AI', content: m.text }];
  });
  return rec;
}

/** Builds essay_versions as {"0":"<para-body>…</para-body>", ...} from version list. */
function buildEssayVersions(versions: EssayVersion[] = []): Record<string, string> {
  const rec: Record<string, string> = {};
  for (const v of versions) {
    rec[String(v.versionNo)] = wrapParaBody(v.content ?? '');
  }
  return rec;
}

/** Returns versions sorted newest-first by versionNo. */
export function sortVersionsDesc(versions: EssayVersion[] = []): EssayVersion[] {
  return [...versions].sort((a, b) => (b.versionNo ?? 0) - (a.versionNo ?? 0));
}
/* #endregion */

/* #region Model input factories */
function toModelInputBase(params: {
  question: string;
  essayRaw: string;
  messages: ChatMessage[];
  versions: EssayVersion[];
  memory: any;
}): ModelInput {
  return {
    question_essay: params.question,
    essay: wrapParaBody(params.essayRaw),
    chat_history: buildChatHistory(params.messages),
    essay_versions: buildEssayVersions(params.versions),
    memory: params.memory ?? {},
  };
}

/** Prepares ModelInput for analysis endpoint. */
export function toModelInputForAnalyze(params: {
  question: string;
  essayRaw: string;
  messages: ChatMessage[];
  versions: EssayVersion[];
  memory: any;
}): ModelInput {
  return toModelInputBase(params);
}

/** Prepares ModelInput for chat/message endpoint. */
export function toModelInputForMessage(params: {
  question: string;
  essayRaw: string;
  messages: ChatMessage[];
  versions: EssayVersion[];
  memory: any;
}): ModelInput {
  return toModelInputBase(params);
}
/* #endregion */

/* #region Model output merge / snapshots */
/** True if the response contains any non-empty analysis arrays. */
function hasAnalysisPayload(r: Partial<ModelOutput> | null | undefined): boolean {
  return !!r && (
    (r.arg_id?.length ?? 0) > 0 ||
    (r.arg_text?.length ?? 0) > 0 ||
    (r.arg_type?.length ?? 0) > 0 ||
    (r.arg_eff?.length ?? 0) > 0
  );
}

/** Merge previous analysis state with a new model response. */
export function mergeModelOutput(
  prev: ModelOutput | null | undefined,
  incoming: ModelOutput
): ModelOutput {
  const base = prev ?? ({} as ModelOutput);
  const next: ModelOutput = {
    ...base,
    ...(hasAnalysisPayload(incoming) ? {
      arg_id: incoming.arg_id,
      arg_text: incoming.arg_text,
      arg_type: incoming.arg_type,
      arg_eff: incoming.arg_eff,
    } : {}),
    final_output: incoming.final_output ?? base.final_output,
    memory: incoming.memory ?? base.memory,
  };
  return next;
}

/** Rehydrate a ModelOutput object from a stored snapshot. */
function fromAnalysisSnapshot(raw: any): ModelOutput {
  const mem = parseMaybeJson(raw?.memory);
  return {
    arg_id: raw?.arg_id ?? [],
    arg_text: raw?.arg_text ?? [],
    arg_type: raw?.arg_type ?? [],
    arg_eff: raw?.arg_eff ?? [],
    final_output: raw?.final_output ?? '',
    memory: mem ?? {},
  };
}

/** Returns hydrated ModelOutput if version has analysis; otherwise null. */
export function analysisFromVersion(version?: EssayVersion | null): ModelOutput | null {
  if (!version?.analysis) return null;
  return fromAnalysisSnapshot(version.analysis as any);
}
/* #endregion */

/* #region Memory helpers */
/**
 * Picks the freshest memory: essay-level if defined, else analysisResult, else {}.
 * Helps avoid repeating nullish coalescing chains in components.
 */
export function pickFreshMemory(
  essayLevelMemory: any,
  analysisResult: ModelOutput | null | undefined
): any {
  if (essayLevelMemory != null) return essayLevelMemory;
  return analysisResult?.memory ?? {};
}
/* #endregion */