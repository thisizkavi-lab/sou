import { useContext, useState, useMemo } from 'react'
import { CourseMemory } from './CourseMemory'
import Glyph from './Glyph'
import KokoroSpeakButton from './KokoroSpeakButton'

export default function SouStudyBookmarks({ lesson, lang }) {
  const memory = useContext(CourseMemory)
  const [query,setQuery]=useState('')
  const [open,setOpen]=useState(false)
  const entries=useMemo(()=>{
    const seen=new Set(), result=[]
    const add=(x,view)=>{
      const en=x.practiceKind==='vocab'?(x.vocabWord||x.en):x.en
      if(typeof en!=='string'||!en.trim()||typeof x.id!=='string'||!/^[A-Za-z0-9_.:-]{1,160}$/.test(x.id))return
      const key=en.trim().toLowerCase()
      if(seen.has(key))return
      seen.add(key)
      const meaning=x.vocabShortGloss||x.shortGloss||x.meaning
      result.push({id:'sf2:'+lesson.lessonNumber+':'+x.id,en,ja:typeof meaning==='string'?meaning:meaning?.ja||'',socialChapter:String(lesson.lessonNumber),socialView:view})
    }
    lesson.practicePhrases.forEach(x=>add(x,'practice'))
    const walk=x=>{
      if(!x||typeof x!=='object')return
      if(Array.isArray(x)){x.forEach(walk);return}
      if(typeof x.spokenText==='string')add(x,'study')
      Object.values(x).forEach(walk)
    }
    walk(lesson.sections)
    return result
  },[lesson])
  if(!memory||!entries.length)return null
  const ja=lang==='ja'
  const q=query.trim().toLowerCase()
  return <section className="sou-study-bookmarks">
    <button type="button" aria-expanded={open} className="ip-secondary" onClick={()=>setOpen(!open)}><Glyph name="save" size={16}/>{ja?'単語・フレーズを保存':'Save words & phrases'} · {entries.length}</button>
    {open&&<div><input type="search" aria-label={ja?'単語・フレーズを検索':'Find words and phrases'} placeholder={ja?'検索':'Search'} value={query} onChange={e=>setQuery(e.target.value)}/><div className="sou-study-bookmark-list">{entries.filter(x=>(x.en+' '+x.ja).toLowerCase().includes(q)).map(x=><div key={x.id} className="sou-study-bookmark-row"><div><strong lang="en">{x.en}</strong>{ja&&x.ja&&<small>{x.ja}</small>}</div><KokoroSpeakButton text={x.en} socialChapter={x.socialChapter} recordingKey={x.id.split(':').slice(2).join(':')} japanese={ja}/><button type="button" className="sou-bookmark" aria-pressed={memory.savedIds.has(x.id)} aria-label={(ja?'保存: ':'Save: ')+x.en} onClick={()=>memory.save(x)}><Glyph name={memory.savedIds.has(x.id)?'check':'save'} size={16}/></button></div>)}</div></div>}
  </section>
}
