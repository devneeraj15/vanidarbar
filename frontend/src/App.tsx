import { useEffect, useRef, useState } from 'react'
import { health, speak, transformAudio, transformText, type Performance, type Piece } from './api'
import { LANGUAGES, STARTERS, styleLabel, type Language, type UrduEngine } from './personas'
import { Stage } from './Stage'
import { MAX_SECONDS, useRecorder } from './useRecorder'

const HISTORY_KEY = 'vaanidarbar.history'
const HISTORY_SIZE = 20
const TAP_MS = 400 // a shorter press means "tap to start, tap to stop"

function loadHistory(): Piece[] {
  try {
    const saved = JSON.parse(localStorage.getItem(HISTORY_KEY) ?? '[]')
    return Array.isArray(saved) ? saved : []
  } catch {
    return []
  }
}

/** The writing without its audio, which is too big for localStorage. */
function pieceOf(show: Performance): Piece {
  const { transcript, language, style, native_script, urdu_devanagari_nuqta } = show
  const { transliteration, english_back_translation, literary_gems, form_ok } = show
  return {
    transcript, language, style, native_script, urdu_devanagari_nuqta,
    transliteration, english_back_translation, literary_gems, form_ok,
  }
}

export default function App() {
  const [language, setLanguage] = useState<Language>('urdu')
  const [styles, setStyles] = useState<Record<Language, string>>({ urdu: 'nawab', hindi: 'doha', marathi: 'puneri' })
  const [engine, setEngine] = useState<UrduEngine>('sarvam')
  const [text, setText] = useState('')
  const [rant, setRant] = useState('') // the last transcript, for "Transform Same Rant"
  const [show, setShow] = useState<Performance | null>(null)
  const [history, setHistory] = useState<Piece[]>(loadHistory)
  const [busy, setBusy] = useState('')
  const [error, setError] = useState('')
  const pressedAt = useRef(0)
  const style = styles[language]

  useEffect(() => {
    health()
      .then((status) => {
        if (!status.sarvam_key_configured) setError('SARVAM_API_KEY is missing. Add it to backend/.env and restart the backend.')
      })
      .catch((problem: Error) => setError(problem.message))
  }, [])

  useEffect(() => {
    try {
      localStorage.setItem(HISTORY_KEY, JSON.stringify(history))
    } catch {
      // Storage is full or blocked: history just won't survive a reload.
    }
  }, [history])

  async function run(message: string, work: () => Promise<Performance>, remember = true) {
    setBusy(message)
    setError('')
    try {
      const result = await work()
      setShow(result)
      setRant(result.transcript)
      if (remember) setHistory((past) => [pieceOf(result), ...past].slice(0, HISTORY_SIZE))
    } catch (problem) {
      setError((problem as Error).message)
    } finally {
      setBusy('')
    }
  }

  const perform = (words: string) =>
    run(`Composing in the voice of ${styleLabel(language, style)}. Verse takes longest.`, () =>
      transformText(words, language, style, engine))

  const replay = (piece: Piece, voice: UrduEngine) =>
    run('Clearing the throat…', async () => ({ ...piece, ...(await speak(piece, voice)) }), false)

  const mic = useRecorder(
    (audio) =>
      run(`Listening, then composing as ${styleLabel(language, style)}…`, () =>
        transformAudio(audio, language, style, engine)),
    setError,
  )

  function pickEngine(next: UrduEngine) {
    setEngine(next)
    if (show?.language === 'urdu') replay(show, next)
  }

  const pill = (active: boolean) =>
    `rounded-full border px-4 py-1.5 ${active ? 'border-gold bg-gold text-obsidian font-semibold' : 'border-line text-ivory hover:border-gold'}`

  return (
    <main className="mx-auto max-w-5xl px-4 py-6 sm:px-6">
      <header className="flex flex-wrap items-end justify-between gap-4 border-b border-line pb-4">
        <h1 className="font-display text-3xl text-gold">VaaniDarbar</h1>
        <nav aria-label="Language" className="flex flex-wrap gap-x-6 gap-y-2">
          {(Object.keys(LANGUAGES) as Language[]).map((id) => (
            <button
              key={id}
              aria-pressed={language === id}
              onClick={() => setLanguage(id)}
              className={`border-b-2 pb-1 text-lg ${language === id ? 'border-gold text-gold' : 'border-transparent text-ash hover:text-ivory'}`}
            >
              {LANGUAGES[id].tab}
            </button>
          ))}
        </nav>
      </header>

      <div className="mt-4 flex flex-wrap items-center gap-2">
        {LANGUAGES[language].styles.map(({ id, label }) => (
          <button key={id} aria-pressed={style === id} onClick={() => setStyles({ ...styles, [language]: id })} className={pill(style === id)}>
            {label}
          </button>
        ))}
        {language === 'urdu' && (
          <label className="ml-auto flex items-center gap-2 text-ash">
            Urdu voice
            <select
              value={engine}
              disabled={!!busy}
              onChange={(event) => pickEngine(event.target.value as UrduEngine)}
              className="rounded-md border border-line bg-velvet px-2 py-1 text-ivory"
            >
              <option value="sarvam">Sarvam Bulbul v4</option>
              <option value="edge">Edge Urdu TTS</option>
            </select>
          </label>
        )}
      </div>

      <section aria-label="Your rant" className="mt-8 grid items-center gap-6 sm:grid-cols-[auto_1fr]">
        <div className="text-center">
          <button
            disabled={!!busy}
            aria-label={mic.recording ? 'Stop recording' : 'Hold to blabber'}
            onPointerDown={(event) => {
              event.currentTarget.setPointerCapture(event.pointerId)
              if (mic.recording) return mic.stop()
              pressedAt.current = Date.now()
              mic.start()
            }}
            onPointerUp={() => {
              if (pressedAt.current && Date.now() - pressedAt.current > TAP_MS) mic.stop()
              pressedAt.current = 0
            }}
            onKeyDown={(event) => {
              if (event.repeat || (event.key !== 'Enter' && event.key !== ' ')) return
              event.preventDefault()
              if (mic.recording) mic.stop()
              else mic.start()
            }}
            className={`grid size-32 touch-none place-items-center rounded-full border-4 border-gold select-none ${mic.recording ? 'recording bg-gold text-obsidian' : 'bg-velvet text-gold hover:bg-gold/10'}`}
          >
            <svg viewBox="0 0 24 24" className="size-12" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" aria-hidden>
              <rect x="9" y="3" width="6" height="11" rx="3" />
              <path d="M5 11a7 7 0 0 0 14 0M12 18v3" />
            </svg>
          </button>
          <p className="mt-2 text-sm text-ash tabular-nums">
            {mic.recording ? `${mic.seconds.toFixed(1)}s of ${MAX_SECONDS}s` : 'Hold to blabber, or tap to start and stop'}
          </p>
        </div>

        <div>
          <form
            className="flex flex-wrap gap-2"
            onSubmit={(event) => {
              event.preventDefault()
              if (text.trim()) perform(text.trim())
            }}
          >
            <input
              value={text}
              maxLength={1000}
              onChange={(event) => setText(event.target.value)}
              aria-label="Type your rant"
              placeholder="Or type your rant in plain English"
              className="min-w-0 flex-1 basis-60 rounded-lg border border-line bg-velvet px-4 py-2 placeholder:text-ash"
            />
            <button disabled={!!busy || !text.trim()} className="rounded-lg bg-gold px-5 py-2 font-semibold text-obsidian">
              Transform
            </button>
          </form>
          <div className="mt-3 flex flex-col items-start gap-2">
            {STARTERS.map((starter) => (
              <button
                key={starter}
                disabled={!!busy}
                onClick={() => {
                  setText(starter)
                  perform(starter)
                }}
                className="rounded-2xl border border-line px-4 py-1.5 text-left text-ash hover:border-gold hover:text-ivory"
              >
                {starter}
              </button>
            ))}
          </div>
          {rant && (
            <button
              disabled={!!busy}
              onClick={() => perform(rant)}
              className="mt-4 rounded-lg border border-gold px-5 py-2 font-semibold text-gold hover:bg-gold/10"
            >
              Transform Same Rant as {styleLabel(language, style)}
            </button>
          )}
        </div>
      </section>

      <div aria-live="polite" className="mt-6 min-h-7 text-center">
        {busy && <p className="animate-pulse text-gold">{busy}</p>}
        {error && <p role="alert" className="text-rust">{error}</p>}
      </div>

      <div className={`mt-2 ${busy ? 'opacity-50' : ''}`}>{show && <Stage key={show.native_script} show={show} />}</div>

      {history.length > 0 && (
        <section className="mt-10">
          <div className="flex items-baseline justify-between">
            <h2 className="font-display text-xl text-gold">Past gems</h2>
            <button onClick={() => setHistory([])} className="text-sm text-ash hover:text-ivory">
              Clear history
            </button>
          </div>
          <ul className="mt-3 divide-y divide-line border-y border-line">
            {history.map((piece, index) => (
              <li key={index}>
                <button disabled={!!busy} onClick={() => replay(piece, engine)} className="flex w-full flex-wrap gap-x-4 py-3 text-left hover:text-gold">
                  <span className="w-36 shrink-0 text-gold">{styleLabel(piece.language, piece.style)}</span>
                  <span className="min-w-0 flex-1 truncate">{piece.transcript}</span>
                </button>
              </li>
            ))}
          </ul>
        </section>
      )}
    </main>
  )
}
