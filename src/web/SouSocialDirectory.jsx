import { useState, useSyncExternalStore } from 'react'
import { useLanguage } from './Language'
import { socialUnits, socialLessons, resolveLocalized } from './social-fluency/catalog'
import { chapterLabels, navigationLabel } from './social-fluency/navigationLabels'
import SocialMap from './social-fluency/SocialMap'
import { warmSocialLesson } from './souPreload'
import CurriculumIcon from './CurriculumIcon'
import './library-readable.css'
const queryWidth='(max-width: 600px)'
const subscribe=fn=>{const m=window.matchMedia(queryWidth);m.addEventListener('change',fn);return()=>m.removeEventListener('change',fn)}
export default function SouSocialDirectory({ learning }) {
  const { language, t } = useLanguage()
  const compact = useSyncExternalStore(subscribe,()=>window.matchMedia(queryWidth).matches,()=>false)
  const current = Number(learning.last?.match(/^\/social\/(\d+)/)?.[1])
  const [unit, setUnit] = useState(socialLessons.find(x=>x.lessonNumber===current)?.unitRoman ?? 'I')
  const [search,setSearch]=useState('')
  const q=search.trim().toLowerCase()
  const title=x=>resolveLocalized(x.localizedTitle,language)||x.title
  const number=q.match(/^(?:chapter\s*|lesson\s*|第\s*)?(\d{1,3})(?:\s*[章課])?$/)
  const match=x=>!q||(number?x.lessonNumber===Number(number[1]):[x.title,x.ja,x.unitTitle,x.subunitTitle,...Object.values(x.localizedTitle??{}),...(chapterLabels[x.lessonNumber]??[])].join(' ').toLowerCase().includes(q))
  const vocabMatch=!q||'vocabulary 語彙'.includes(q)||q==='146'
  const rows=lessons=>lessons.map(x=><a className={'rl-vertical-lesson'+(x.lessonNumber===current?' is-current':'')} href={'#/social/'+x.lessonNumber+'/study'} key={x.id} onPointerEnter={()=>warmSocialLesson(x.lessonNumber)} onFocus={()=>warmSocialLesson(x.lessonNumber)} title={title(x)} aria-current={x.lessonNumber===current?'location':undefined}><span className="rl-vertical-lesson-number">{x.id}</span><span className="rl-vertical-lesson-title">{compact?navigationLabel(chapterLabels[x.lessonNumber],language,title(x)):title(x)}</span><span className="rl-vertical-arrow" aria-hidden="true"/></a>)
  const searchBox=<label className="rl-vertical-search"><CurriculumIcon name="search" size={18}/><input type="search" value={search} onChange={e=>setSearch(e.target.value)} placeholder={t('Find a chapter')} aria-label={t('Find a chapter')}/></label>
  return <div className={'aw-page aw-library-page rl-vertical-page'+(compact?' rl-compact-map':'')}>
    <div className="rl-map-header"><header className="aw-heading"><h1>{t('Social Fluency')}</h1></header>{!compact&&searchBox}</div>
    <div className="rl-vertical-social">
    {compact&&<div className="rl-social-find">{searchBox}<a className="rl-phone-vocabulary" href="#/lesson/98/study"><CurriculumIcon name="book" size={16}/>{language==='ja'?'語彙':'Vocabulary'}</a></div>}
    {q?<div className="rl-chapter-results">{socialUnits.map(u=>({u,lessons:u.subunits.flatMap(s=>s.lessons).filter(match)})).filter(x=>x.lessons.length).map(({u,lessons})=><section key={u.roman}><h2><span>{u.roman}</span> {title(u)}</h2>{rows(lessons)}</section>)}{!socialLessons.some(match)&&!vocabMatch&&<p>{t('No chapters match. Try a shorter search.')}</p>}</div>:<SocialMap compact={compact} socialLang={language} selectedUnit={unit} onUnitChange={setUnit} lessonRows={rows}/>}
    {vocabMatch&&<div className="rl-course-extras"><a className="rl-vertical-lesson" href="#/lesson/98/study"><span className="rl-vertical-lesson-number">146</span><CurriculumIcon name="book" size={19}/><span className="rl-vertical-lesson-title">{language==='ja'?'語彙 · 78テーマ':'Vocabulary · 78 topics'}</span><span className="rl-vertical-arrow"/></a></div>}
    </div>
  </div>
}
