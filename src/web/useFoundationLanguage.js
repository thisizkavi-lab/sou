import { useLanguage } from './Language'
export const useFoundationLanguage = useLanguage
export function foundationCopy(copy, language, t) {
  return copy[language] ?? Object.fromEntries(Object.entries(copy.en).map(([key, value]) => [key, t(value)]))
}
