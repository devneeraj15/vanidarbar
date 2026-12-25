import { useEffect, useRef, useState } from 'react'
import type { Performance } from './api'
import { styleLabel, VERSE } from './personas'

export function Stage({ show }: { show: Performance }) {
  const [gem, setGem] = useState<number | null>(null)
  const player = useRef<HTMLAudioElement>(null)
  const urdu = show.language === 'urdu'
  const verse = VERSE.has(show.style)
  const source = show.audio_base64 ? `data:${show.audio_mime};base64,${show.audio_base64}` : null

  useEffect(() => {
    // The browser may refuse to autoplay; the controls are there either way.
    player.current?.play().catch(() => {})
  }, [source])

  const open = gem === null ? null : show.literary_gems[gem]
  return (
    <article className="stage rounded-t-[8rem] rounded-b-2xl border border-gold/40 px-5 pt-14 pb-8 sm:rounded-t-[14rem] sm:px-12">
      <p className="mx-auto max-w-md text-center text-ash">“{show.transcript}”</p>
      <h2 className="mt-6 text-center font-display text-xl text-gold">{styleLabel(show.language, show.style)}</h2>

      <p
        lang={{ urdu: 'ur', hindi: 'hi', marathi: 'mr' }[show.language]}
        dir={urdu ? 'rtl' : 'ltr'}
        className={`mx-auto mt-4 max-w-3xl whitespace-pre-line text-balance ${verse ? 'text-center' : 'text-start'} ${
          urdu
            ? 'font-urdu text-2xl leading-[2.4] sm:text-4xl sm:leading-[2.4]'
            : 'font-deva text-2xl leading-relaxed font-medium sm:text-4xl sm:leading-relaxed'
        }`}
      >
        {show.native_script}
      </p>
      {!show.form_ok && (
        <p className="mt-3 text-center text-sm text-ash">The rhyme or rhythm came out loose this time. Transform it again for a tighter one.</p>
      )}

      <div className="mt-8 flex flex-wrap items-center justify-center gap-3">
        {source && <audio ref={player} controls src={source} className="h-10 w-full max-w-sm" />}
        {show.tts_provider && (
          <span className="rounded-full border border-gold/50 px-3 py-1 text-sm text-gold">{show.tts_provider}</span>
        )}
        {show.tts_error && <p role="alert" className="text-rust">{show.tts_error}</p>}
      </div>

      <dl className="mt-8 grid gap-6 border-t border-line pt-6 sm:grid-cols-2">
        <div>
          <dt className="text-sm text-gold">How it sounds</dt>
          <dd className="mt-1 whitespace-pre-line italic">{show.transliteration}</dd>
        </div>
        <div>
          <dt className="text-sm text-gold">What it literally says</dt>
          <dd className="mt-1 whitespace-pre-line">{show.english_back_translation}</dd>
        </div>
      </dl>

      {show.literary_gems.length > 0 && <h3 className="mt-8 text-sm text-gold">Literary gems: tap one for its meaning</h3>}
      <div className="mt-2 flex flex-wrap gap-2">
        {show.literary_gems.map((item, index) => (
          <button
            key={index}
            aria-expanded={gem === index}
            onClick={() => setGem(gem === index ? null : index)}
            className={`rounded-full border px-4 py-1 ${gem === index ? 'border-gold bg-gold/15' : 'border-line hover:border-gold'}`}
          >
            <bdi className={urdu ? 'font-urdu leading-loose' : 'font-deva'}>{item.word}</bdi>
            <span className="text-ash"> · {item.transliteration}</span>
          </button>
        ))}
      </div>
      {open && (
        <p aria-live="polite" className="mt-3">
          <bdi className={urdu ? 'font-urdu' : 'font-deva'}>{open.word}</bdi> · {open.transliteration} — {open.meaning}
        </p>
      )}
    </article>
  )
}
