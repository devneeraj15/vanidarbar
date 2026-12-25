import { useEffect, useRef, useState } from 'react'

// Sarvam's speech to text takes up to 30 seconds per request.
export const MAX_SECONDS = 29

/** Records the mic. Calls onDone with the audio when stopped, or when time runs out. */
export function useRecorder(onDone: (audio: Blob) => void, onError: (message: string) => void) {
  const [recording, setRecording] = useState(false)
  const [seconds, setSeconds] = useState(0)
  const recorder = useRef<MediaRecorder | null>(null)
  const wanted = useRef(false) // false if released before the mic was ready

  useEffect(() => {
    if (!recording) return
    const started = Date.now()
    const timer = setInterval(() => {
      const elapsed = (Date.now() - started) / 1000
      setSeconds(elapsed)
      if (elapsed >= MAX_SECONDS) stop()
    }, 100)
    return () => clearInterval(timer)
  }, [recording])

  async function start() {
    if (wanted.current) return
    wanted.current = true
    setSeconds(0)
    try {
      if (!navigator.mediaDevices) throw new Error('no mic')
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      if (!wanted.current) {
        stream.getTracks().forEach((track) => track.stop())
        return
      }
      const chunks: Blob[] = []
      const active = new MediaRecorder(stream)
      active.ondataavailable = (event) => chunks.push(event.data)
      active.onstop = () => {
        stream.getTracks().forEach((track) => track.stop())
        onDone(new Blob(chunks, { type: active.mimeType }))
      }
      recorder.current = active
      active.start()
      setRecording(true)
    } catch {
      wanted.current = false
      onError('The microphone is not available. Allow it in the browser, or type your rant instead.')
    }
  }

  function stop() {
    wanted.current = false
    setRecording(false)
    if (recorder.current?.state === 'recording') recorder.current.stop()
    recorder.current = null
  }

  return { recording, seconds, start, stop }
}
