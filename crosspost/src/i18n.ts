/* Langue de l'interface : choix enregistré sur l'appareil, sinon langue du navigateur. */
const KEY = 'crossloader:lang'
const saved = typeof localStorage !== 'undefined' ? localStorage.getItem(KEY) : null
export const EN = saved ? saved === 'en' : typeof navigator !== 'undefined' && !navigator.language.toLowerCase().startsWith('fr')
export const t = (fr: string, en: string) => (EN ? en : fr)
export function setLang(lang: 'fr' | 'en') {
  localStorage.setItem(KEY, lang)
  location.reload()
}
