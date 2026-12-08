/**
 * Typed client + SSE parser for the KisaanBuddy assistant backend.
 *
 * All calls go through the Next.js rewrite (/api/chat/* -> :8000/api/chat/*).
 * Streaming uses fetch + ReadableStream (EventSource doesn't support POST bodies).
 */

// ---------- Types (mirror backend/schemas/chatbot.py) ----------

/** User language preference. Availability is surfaced by provider health/tests. */
export type Language =
  | "auto" | "en" | "hi" | "kn" | "bn" | "mr" | "te" | "ta" | "gu" | "pa" | "ml" | "hi_en" | "bho" | "mai"

export interface LocationHint {
  lat?: number | null
  lon?: number | null
  city?: string | null
}

export interface AssistantRequest {
  session_id?: string | null
  message: string
  language?: Language
  location?: LocationHint | null
  stream?: boolean
  want_audio?: boolean
  /** Optional leaf/plant photo as a base64 data URL — triggers vision diagnosis. */
  image_base64?: string | null
}

export interface AssistantReply {
  session_id: string
  message_id: string
  content: string
  language: Language
  used_tools: string[]
  provider: string
  model?: string | null
  usage?: {
    prompt_tokens?: number
    output_tokens?: number
    thoughts_tokens?: number
    total_tokens?: number
  } | null
  cached: boolean
  finish_reason?: string | null
}

export interface Message {
  id: string
  role: "user" | "assistant" | "system" | "tool"
  content: string
  language?: Language | null
  created_at: string
  tool_name?: string | null
}

export interface SessionState {
  id: string
  language: Language
  location?: LocationHint | null
  messages: Message[]
  created_at: string
  updated_at: string
}

export interface STTResult {
  transcript: string
  language: Language
  confidence?: number | null
  provider: string
}

export interface AssistantProvider {
  name: string
  role: "llm" | "stt" | "tts"
  configured: boolean
}

export interface AssistantHealth {
  providers: AssistantProvider[]
  memory_backend: string
  tools_enabled: string[]
  rate_limit: string
}

export interface CropDoctorRequest {
  image_base64: string
  crop_hint?: string
  symptom_notes?: string
  language?: Language
}

export interface CropDoctorResponse {
  analysis: string
  model: string
  language: string
  detected_problem?: string
  confidence_level?: string
  disclaimer: string
  usage?: {
    prompt_tokens?: number
    output_tokens?: number
    total_tokens?: number
  }
}

// ---------- Streaming events ----------

export type StreamEvent =
  | { type: "session"; session_id: string; language: Language }
  | { type: "token"; text: string }
  | { type: "tool_start"; name: string }
  | { type: "tool_end"; name: string; ok: boolean }
  | {
      type: "done"
      session_id: string
      message_id: string
      language: Language
      used_tools: string[]
      finish_reason?: string | null
      cached?: boolean
      model?: string
      usage?: {
        prompt_tokens?: number
        output_tokens?: number
        thoughts_tokens?: number
        total_tokens?: number
      }
    }
  | { type: "error"; message: string; code?: string; status_code?: number }

class AssistantAPIError extends Error {
  status: number
  code?: string
  constructor(message: string, status: number, code?: string) {
    super(message)
    this.name = "AssistantAPIError"
    this.status = status
    this.code = code
  }
}

async function readDetail(res: Response, fallback: string): Promise<string> {
  try {
    const j = await res.json()
    if (j?.detail) return typeof j.detail === "string" ? j.detail : JSON.stringify(j.detail)
  } catch {
    /* ignore */
  }
  return fallback
}

// ---------- Non-streaming endpoints ----------

export async function getAssistantHealth(signal?: AbortSignal): Promise<AssistantHealth> {
  const r = await fetch("/api/chat/health", { signal, cache: "no-store" })
  if (!r.ok) throw new AssistantAPIError(await readDetail(r, "Health check failed"), r.status)
  return r.json()
}

export async function createSession(
  language: Language = "auto",
  location?: LocationHint,
  signal?: AbortSignal
): Promise<SessionState> {
  const r = await fetch("/api/chat/session", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    credentials: "include",
    body: JSON.stringify({ language, location: location ?? null }),
    signal,
  })
  if (!r.ok) throw new AssistantAPIError(await readDetail(r, "Session create failed"), r.status)
  return r.json()
}

export async function getSession(
  sessionId: string,
  signal?: AbortSignal
): Promise<SessionState> {
  const r = await fetch(`/api/chat/session/${encodeURIComponent(sessionId)}`, { signal })
  if (!r.ok) throw new AssistantAPIError(await readDetail(r, "Session fetch failed"), r.status)
  return r.json()
}

export async function deleteSession(sessionId: string): Promise<void> {
  await fetch(`/api/chat/session/${encodeURIComponent(sessionId)}`, { method: "DELETE" })
}

export async function sendMessageOnce(
  req: AssistantRequest,
  signal?: AbortSignal
): Promise<AssistantReply> {
  const r = await fetch("/api/chat/message", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    credentials: "include",
    body: JSON.stringify({ ...req, stream: false }),
    signal,
  })
  if (!r.ok) throw new AssistantAPIError(await readDetail(r, "Chat failed"), r.status)
  return r.json()
}

export async function analyzeCropImage(
  req: CropDoctorRequest,
  signal?: AbortSignal
): Promise<CropDoctorResponse> {
  const r = await fetch("/api/chat/crop-doctor", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    credentials: "include",
    body: JSON.stringify(req),
    signal,
  })
  if (!r.ok) throw new AssistantAPIError(await readDetail(r, "Crop Doctor analysis failed"), r.status)
  return r.json()
}

// ---------- STT ----------

export async function transcribeAudio(
  blob: Blob,
  languageHint?: Exclude<Language, "auto">,
  signal?: AbortSignal
): Promise<STTResult> {
  const form = new FormData()
  const fname = blob.type?.includes("wav")
    ? "audio.wav"
    : blob.type?.includes("mp4")
    ? "audio.mp4"
    : blob.type?.includes("ogg")
    ? "audio.ogg"
    : "audio.webm"
  form.append("audio", blob, fname)
  if (languageHint) form.append("language", languageHint)
  const r = await fetch("/api/chat/stt", { method: "POST", body: form, signal })
  if (!r.ok) throw new AssistantAPIError(await readDetail(r, "STT failed"), r.status)
  return r.json()
}

// ---------- TTS ----------

export interface TTSAudio {
  kind: "audio"
  blob: Blob
  provider: string
}
export interface TTSBrowserHint {
  kind: "browser"
  language: Language
  voice_suggestion?: string
}
export type TTSResponse = TTSAudio | TTSBrowserHint

export async function synthesizeSpeech(
  text: string,
  language: Language = "auto",
  preferBrowser = false,
  signal?: AbortSignal
): Promise<TTSResponse> {
  const r = await fetch("/api/chat/tts", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text, language, prefer_browser: preferBrowser }),
    signal,
  })
  if (!r.ok) throw new AssistantAPIError(await readDetail(r, "TTS failed"), r.status)

  const ctype = r.headers.get("content-type") || ""
  if (ctype.includes("application/json")) {
    const j = await r.json()
    return {
      kind: "browser",
      language: j.language ?? language,
      voice_suggestion: j.voice_suggestion,
    }
  }
  const blob = await r.blob()
  return { kind: "audio", blob, provider: r.headers.get("x-tts-provider") || "server" }
}

// ---------- Streaming ----------

export async function* streamMessage(
  req: AssistantRequest,
  signal?: AbortSignal
): AsyncGenerator<StreamEvent, void, unknown> {
  const controller = new AbortController()
  let timedOut = false
  let idleTimer: ReturnType<typeof setTimeout>
  const timeout = () => { timedOut = true; controller.abort() }
  const resetIdle = () => { clearTimeout(idleTimer); idleTimer = setTimeout(timeout, 60_000) }
  const cancel = () => controller.abort()
  signal?.addEventListener("abort", cancel, { once: true })
  if (signal?.aborted) cancel()
  resetIdle()
  const totalTimer = setTimeout(timeout, 180_000)
  let reader: ReadableStreamDefaultReader<Uint8Array> | undefined
  try {
  const r = await fetch("/api/chat/message", {
    method: "POST",
    headers: { "Content-Type": "application/json", Accept: "text/event-stream" },
    credentials: "include",
    body: JSON.stringify({ ...req, stream: true }),
    signal: controller.signal,
  })
  if (!r.ok || !r.body) {
    throw new AssistantAPIError(await readDetail(r, "Stream failed"), r.status)
  }

  if (!r.headers.get("content-type")?.includes("text/event-stream")) {
    throw new AssistantAPIError("Unexpected chat response. Please retry.", 502, "invalid_stream")
  }
  reader = r.body.getReader()
  const decoder = new TextDecoder("utf-8")
  let buffer = ""

    while (true) {
      const { value, done } = await reader.read()
      if (done) break
      resetIdle()
      buffer += decoder.decode(value, { stream: true })
      buffer = buffer.replace(/\r\n/g, "\n")
      let idx: number
      while ((idx = buffer.indexOf("\n\n")) !== -1) {
        const frame = buffer.slice(0, idx)
        buffer = buffer.slice(idx + 2)
        const evt = parseFrame(frame)
        if (evt) {
          yield evt
          if (evt.type === "done" || evt.type === "error") return
        }
      }
    }
    const tail = (buffer + decoder.decode()).trim()
    if (tail) {
      const evt = parseFrame(tail)
      if (evt) {
        yield evt
        if (evt.type === "done" || evt.type === "error") return
      }
    }
    throw new AssistantAPIError("Connection ended before the answer finished. Please retry.", 502, "stream_interrupted")
  } catch (error) {
    if (timedOut) {
      throw new AssistantAPIError("जवाब आने में अधिक समय लग रहा है। कृपया दोबारा कोशिश करें। / The response timed out. Please retry.", 504, "stream_timeout")
    }
    throw error
  } finally {
    clearTimeout(idleTimer!)
    clearTimeout(totalTimer)
    signal?.removeEventListener("abort", cancel)
    controller.abort()
    if (reader) {
      void reader.cancel().catch(() => {})
      reader.releaseLock()
    }
  }
}

function parseFrame(frame: string): StreamEvent | null {
  let event = "message"
  const dataLines: string[] = []
  for (const line of frame.split("\n")) {
    if (line.startsWith(":")) continue
    if (line.startsWith("event:")) event = line.slice(6).trim()
    else if (line.startsWith("data:")) dataLines.push(line.slice(5).trim())
  }
  const raw = dataLines.join("\n")
  if (!raw) return null
  let data: any = {}
  try {
    data = JSON.parse(raw)
  } catch {
    return null
  }
  switch (event) {
    case "session":
      return { type: "session", session_id: data.session_id, language: data.language }
    case "token":
      return { type: "token", text: data.text ?? "" }
    case "tool_start":
      return { type: "tool_start", name: data.name }
    case "tool_end":
      return { type: "tool_end", name: data.name, ok: !!data.ok }
    case "done":
      return {
        type: "done",
        session_id: data.session_id,
        message_id: data.message_id,
        language: data.language,
        used_tools: data.used_tools ?? [],
        finish_reason: data.finish_reason,
        cached: data.cached,
        model: data.model,
        usage: data.usage,
      }
    case "error":
      return {
        type: "error",
        message: data.message ?? "Unknown error",
        code: data.code,
        status_code: data.status_code,
      }
    default:
      return null
  }
}

export { AssistantAPIError }
