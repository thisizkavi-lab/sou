import { breadcrumbItems } from './breadcrumbPaths'
import { levelZero } from './pathway'
import './breadcrumbs.css'

export default function Breadcrumbs({ route, lessonOnly, ...context }) {
  const social = { label: context.t?.('Social Fluency') ?? 'Social Fluency', href: '#/courses?social' }
  const foundation = { label: context.t?.(levelZero.title) ?? levelZero.title, href: '#' + levelZero.overview }
  const directory = [social, foundation].find(item => item.href === '#' + route.path)
  const trail = directory ? [{ label: directory.label }] : route.page === 'social-v2' ? [{ label: (context.language === 'ja' ? 'レッスン ' : 'Lesson ') + route.id }] : breadcrumbItems(route, context)
  const items = lessonOnly ? trail.slice(-1) : trail
  if (lessonOnly && ['lesson', 'vocabulary', 'social-v2'].includes(route.page)) items.unshift(social)
  if (lessonOnly && route.page === 'foundation') items.unshift(foundation)
  return <nav className="aw-breadcrumbs" aria-label={context.language === 'ja' ? '現在の位置' : 'Breadcrumb'}>
    <ol>{items.map((item, index) => <li key={index}>
      {index > 0 && <span className="aw-breadcrumb-separator" aria-hidden="true">/</span>}
      {item.href ? <a href={item.href}>{item.label}</a> : <span aria-current="page">{item.label}</span>}
    </li>)}</ol>
  </nav>
}
