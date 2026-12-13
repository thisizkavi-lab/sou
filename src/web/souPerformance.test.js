import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { createPronunciationCache } from './pronunciationAudio.js'
const read = name => readFileSync(new URL(name, import.meta.url), 'utf8')
test('Sou pins current renderer and retains message-scene support, practice persistence and local typefaces', () => {
  const sync = read('../../scripts/sync-social-upstream.py')
  assert.match(sync, /6cb61af7b7bdabe4ac4a901dd94b822e476fc080/)
  assert.match(sync, /public\/fonts/)
  assert.match(sync, /isSpeechActive=\{!textMessage && isSpeechActive\}/)
  assert.match(sync, /useActivityValue/)
  assert.match(read('./IpaReference.jsx'), /useActivityValue\('ipa-/)
  assert.match(read('./ArticoWeb.jsx'), /save=\{saveSocial\}/)
  assert.match(read('./souPreload.js'), /loadRecordingGroup\(socialRecordingGroup\(number\)\)/)
  assert.match(read('../../index.html'), /rel="preload"[^>]*hanken-grotesk-latin\.woff2/)
  assert.doesNotMatch(read('../../index.html'), /href="https:\/\/fonts\.googleapis\.com\/css2/)
})
test('pronunciation cache reuses warmed audio, evicts older clips and clears resources', () => {
  const prior = globalThis.Audio
  class FakeAudio {
    paused = true
    pause() { this.paused = true }
    removeAttribute() { this.src = '' }
    load() {}
  }
  globalThis.Audio = FakeAudio
  try {
    const cache = createPronunciationCache()
    const first = cache.get('/a.mp3')
    assert.equal(cache.get('/a.mp3'), first)
    for (let i = 0; i < 6; i++) cache.get('/' + i + '.mp3')
    assert.notEqual(cache.get('/a.mp3'), first)
    assert.equal(first.src, '')
    const last = cache.get('/b.mp3')
    cache.clear()
    assert.equal(last.src, '')
  } finally {
    if (prior === undefined) delete globalThis.Audio
    else globalThis.Audio = prior
  }
})
