// Archived lessons use the device voice; no model or network download.
let active = null
export function prefetchKokoroSpeech() {}
export function stopKokoroSpeech() {
  if (!active) return
  const old = active; active = null; clearTimeout(old.timer)
  try { window.speechSynthesis.cancel() } catch {}
  old.callbacks.onCancel?.()
}
export async function speakKokoroSpeech(text, options = {}) {
  const value = String(text || '').trim()
  stopKokoroSpeech()
  if (!value || typeof window === 'undefined' || !window.speechSynthesis?.speak || !window.SpeechSynthesisUtterance) { options.onError?.(); return false }
  const synth = window.speechSynthesis, utterance = new window.SpeechSynthesisUtterance(value)
  utterance.lang = 'en-US'; utterance.rate = options.rate || 1
  const voices = synth.getVoices?.() || []
  utterance.voice = voices.find(v => v.lang === 'en-US' && v.localService) || voices.find(v => v.lang === 'en-US') || null
  const job = {callbacks: options, timer: null}; active = job
  const finish = callback => { if (active !== job) return; active = null; clearTimeout(job.timer); options[callback]?.() }
  utterance.onstart = () => { if (active === job) { clearTimeout(job.timer); options.onStart?.() } }
  utterance.onend = () => finish('onEnd'); utterance.onerror = () => finish('onError')
  options.onLoading?.()
  job.timer = setTimeout(() => { if(active === job) { finish('onError'); try { synth.cancel() } catch {} } }, 7000)
  try { synth.speak(utterance); return true } catch { finish('onError'); return false }
}
