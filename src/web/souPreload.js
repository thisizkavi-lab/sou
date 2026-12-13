export const loadSocialLesson = () => import('./social-fluency/SocialFluencyLesson')
export function warmSocialLesson(number) {
  if (typeof navigator !== 'undefined' && navigator.connection?.saveData) return
  void loadSocialLesson().catch(()=>{})
  if (Number.isInteger(number) && number >= 1 && number <= 145)
    void import('./social-fluency/lib/data').then(module => module.loadLessonData(number)).catch(()=>{})
}
