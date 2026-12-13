import test from 'node:test'
import assert from 'node:assert/strict'
import { emptyLearning, sanitizeLearning, parseCourseRoute, visit, learningItem } from './learning.js'
test('new social numbering has a separate namespace and old links still resolve', () => {
  assert.equal(parseCourseRoute('#/lesson/34/study').page,'lesson')
  assert.equal(parseCourseRoute('#/social/34/study').page,'social-v2')
  assert.equal(parseCourseRoute('#/social/145/practice?line=l145-st-1').line,'l145-st-1')
  assert.equal(parseCourseRoute('#/social/146/study').path,'/courses?foundation')
  assert.equal(parseCourseRoute('#/courses?social&legacy=1').path,'/courses?social&legacy=1')
  const last=visit(emptyLearning,'/social/145/practice?line=l145-st-1')
  assert.equal(sanitizeLearning(last).lastPractice,last.last)
  assert.equal(parseCourseRoute('',last.last).path,last.last)
})
test('new bookmarks and old local data survive together',()=>{
  const id='sf2:145:l145-st-1'
  const item={en:'Hello',ja:'こんにちは',socialChapter:'145',socialView:'practice'}
  const prior={...emptyLearning, last:'/lesson/34/study', positions:{'/lesson/34/study':123}, saved:[id], savedDetails:{[id]:item},activities:{'alphabet-round':'2','sf2-145-session-index':'4'}}
  const next=sanitizeLearning(prior)
  assert.equal(next.positions['/lesson/34/study'],123)
  assert.equal(next.savedDetails[id].socialChapter,'145')
  assert.equal(next.activities['alphabet-round'],'2')
  assert.equal(next.activities['sf2-145-session-index'],'4')
  assert.equal(learningItem('sf2:146:invalid',{...item,socialChapter:'146'}),null)
})
