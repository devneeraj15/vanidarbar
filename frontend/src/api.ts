import type { Language, UrduEngine } from './personas'

export interface Gem {
  word: string
  transliteration: string
  meaning: string
}

export interface Piece {
  transcript: string
  language: Language
  style: string
  native_script: string
  urdu_devanagari_nuqta?: string
  transliteration: string
  english_back_translation: string
  literary_gems: Gem[]
  form_ok: boolean
}

export interface Audio {
  tts_script: string | null
  audio_base64: string | null
  audio_mime: string | null
  tts_provider: string | null
  tts_voice: string | null
  tts_error?: string
}

export type Performance = Piece & Audio

async function send<T>(url: string, init?: RequestInit): Promise<T> {
  let response: Response
  try {
    response = await fetch(url, init)
  } catch {
    throw new Error('Could not reach the backend. Is it running on port 8000?')
  }
  const body = await response.json().catch(() => null)
  if (!response.ok || !body) {
    throw new Error(body?.error ?? 'The backend did not answer. Is it running on port 8000?')
  }
  return body as T
}

const post = <T>(url: string, body: unknown) =>
  send<T>(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })

export const health = () => send<{ sarvam_key_configured: boolean }>('/health')

export const transformText = (text: string, language: Language, style: string, urdu_engine: UrduEngine) =>
  post<Performance>('/api/transform-text', { text, language, style, urdu_engine })

export const speak = (piece: Piece, urdu_engine: UrduEngine) =>
  post<Audio>('/api/speak', {
    native_script: piece.native_script,
    urdu_devanagari_nuqta: piece.urdu_devanagari_nuqta,
    language: piece.language,
    style: piece.style,
    urdu_engine,
  })

export function transformAudio(audio: Blob, language: Language, style: string, urdu_engine: UrduEngine) {
  const form = new FormData()
  form.append('file', audio, audio.type.includes('mp4') ? 'rant.mp4' : 'rant.webm')
  form.append('language', language)
  form.append('style', style)
  form.append('urdu_engine', urdu_engine)
  return send<Performance>('/api/transform-audio', { method: 'POST', body: form })
}
