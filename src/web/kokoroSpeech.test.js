import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { speakKokoroSpeech, stopKokoroSpeech } from './kokoroSpeech.js'
test('archived speech uses no external model or network', async () => {
  assert.doesNotMatch(readFileSync(new URL('./kokoroSpeech.js', import.meta.url), 'utf8'), /https?:|from_pretrained|import\(|fetch\(|onnx|webgpu|wasm/i)
  let error = false
  assert.equal(await speakKokoroSpeech('Hello', {onError:()=>error=true}), false)
  assert.equal(error,true)
  stopKokoroSpeech()
})
