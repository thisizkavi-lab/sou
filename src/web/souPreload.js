import { loadRecordingGroup, socialRecordingGroup } from './recordedCourseAudio'
export const loadSocialLesson = () => import('./social-fluency/SocialFluencyLesson')
export function warmSocialLesson(number) {
  if (typeof navigator !== 'undefined' && navigator.connection?.saveData) return
  void loadSocialLesson().catch(() => {})
  if (Number.isInteger(number) && number >= 1 && number <= 145) {
    void import('./social-fluency/lib/data').then(module => module.loadLessonData(number)).catch(() => {})
    void loadRecordingGroup(socialRecordingGroup(number))
  }
}
export function warmSouRoute(route) {
  if (typeof navigator !== 'undefined' && navigator.connection?.saveData) return
  if (route.page === 'social-v2') warmSocialLesson(Number(route.id))
  else if (route.page === 'foundation') void import('./Foundation').catch(() => {})
  else if (route.page === 'vocabulary') void import('./Vocabulary').catch(() => {})
  else if (route.page === 'saved' || route.page === 'courses') void import('./Library').catch(() => {})
}
