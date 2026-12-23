/* Langue de l'interface : choix enregistré sur l'appareil, sinon langue du navigateur. */
const KEY = 'crossloader:lang'
const saved = typeof localStorage !== 'undefined' ? localStorage.getItem(KEY) : null
// /fr est la page française référencée par Google : toujours en français.
const FR_PAGE = typeof location !== 'undefined' && /^\/fr\/?$/.test(location.pathname)
export const EN = FR_PAGE ? false : saved ? saved === 'en' : typeof navigator !== 'undefined' && !navigator.language.toLowerCase().startsWith('fr')
export const t = (fr: string, en: string) => (EN ? en : fr)
export function setLang(lang: 'fr' | 'en') {
  localStorage.setItem(KEY, lang)
  if (FR_PAGE) location.href = '/'
  else location.reload()
}
if (typeof document !== 'undefined' && /^\/(fr\/?)?$/.test(location.pathname)) document.documentElement.lang = EN ? 'en' : 'fr'
