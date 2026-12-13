import { useState } from 'react'
import { useLanguage } from './Language'
import { socialUnits, socialLessons, resolveLocalized } from './social-fluency/catalog'
import CurriculumIcon from './CurriculumIcon'
import './library-readable.css'
import './sou-social.css'

export default function SouSocialDirectory({ learning }) {
  const { language, t } = useLanguage()
  const current = Number(learning.last?.match(/^\/social\/(\d+)/)?.[1])
  const [unit, setUnit] = useState(socialLessons.find(x => x.lessonNumber === current)?.unitRoman ?? 'I')
  const [query, setQuery] = useState('')
  const q = query.trim().toLowerCase()
  const title = x => resolveLocalized(x.localizedTitle, language) || x.title
  const number = q.match(/^(?:chapter\s*|lesson\s*|第\s*)?(\d{1,3})(?:\s*[章課])?$/)
  const matches = x => !q || (number ? x.lessonNumber === Number(number[1]) :
    [x.title,x.ja,x.unitTitle,x.subunitTitle].filter(Boolean).join(' ').toLowerCase().includes(q))
  return <div className="aw-page aw-library-page rl-vertical-page sou-social-directory">
    <header className="aw-heading"><h1>{t('Social Fluency')}</h1></header>
    <label className="rl-vertical-search"><CurriculumIcon name="search" size={19}/><input type="search" value={query} onChange={e => setQuery(e.target.value)} placeholder={t('Find a chapter')} aria-label={t('Find a chapter')}/></label>
    {!q && <label className="sou-social-unit"><span>{language==='ja'?'ユニット':'Unit'}</span><select value={unit} onChange={e=>setUnit(e.target.value)}>{socialUnits.map(u=><option value={u.roman} key={u.roman}>{u.roman} · {title(u)}</option>)}</select></label>}
    {socialUnits.filter(u=>q||u.roman===unit).map(u=><section key={u.roman}>
      {u.subunits.filter(sub=>sub.lessons.some(matches)).map(sub=><section className="sou-social-subunit" key={sub.letter}>
        <h2>{title(sub)}</h2><div className="rl-vertical-lessons">{sub.lessons.filter(matches).map(x=>
          <a className={'rl-vertical-lesson'+(x.lessonNumber===current?' is-current':'')} href={'#/social/'+x.lessonNumber+'/study'} key={x.lessonNumber} aria-current={x.lessonNumber===current?'location':undefined}>
            <span className="rl-vertical-lesson-number">{x.id}</span><CurriculumIcon name={x.iconName} size={19}/><span className="rl-vertical-lesson-title">{title(x)}</span><span className="rl-vertical-arrow" aria-hidden="true">›</span>
          </a>)}</div>
      </section>)}
    </section>)}
    {q&&!socialLessons.some(matches)&&<p>{language==='ja'?'該当するレッスンがありません。':'No matching lessons.'}</p>}
    <div className="sou-social-links"><a href="#/lesson/98/study">{language==='ja'?'語彙 · 78テーマ':'Vocabulary · 78 topics'}</a><a href="#/courses?social&legacy=1">{language==='ja'?'以前のレッスン・学習履歴':'Previous course and learning history'}</a></div>
  </div>
}
