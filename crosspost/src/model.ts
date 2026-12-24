import { t as tr } from './i18n'
export type Platform = 'tiktok' | 'instagram' | 'youtube'
export const PLATFORMS: Platform[] = ['tiktok', 'instagram', 'youtube']


export type NetStatus = 'brouillon' | 'validé' | 'programmé' | 'envoi' | 'publié' | 'erreur'

export interface NetState {
  on: boolean
  text: string // légende (TikTok, Instagram) ou description (YouTube)
  title: string // YouTube seulement
  format?: 'short' | 'video' // YouTube seulement (défaut : short)
  edited: boolean
  status: NetStatus
  message?: string
  url?: string
  pendingId?: string
}

export interface TikTokOptions {
  privacy: string // '' = pas encore choisi (TikTok interdit une valeur par défaut)
  allowComment: boolean
  allowDuet: boolean
  allowStitch: boolean
  commercial: boolean
  yourBrand: boolean
  brandedContent: boolean
  maxDuration?: number
}

export const newTikTokOptions = (): TikTokOptions => ({
  privacy: '',
  allowComment: false,
  allowDuet: false,
  allowStitch: false,
  commercial: false,
  yourBrand: false,
  brandedContent: false,
})

export interface Post {
  id: string
  createdAt: string
  fileName: string
  thumb?: string
  duration?: number
  width?: number
  height?: number
  videoUrl?: string
  tiktok?: TikTokOptions
  coverMode?: 'same' | 'each'
  covers?: Partial<Record<'all' | Platform, string>> // adresses des images de miniature
  tiktokCoverSec?: number // TikTok : moment de la vidéo utilisé comme miniature
  caption: string
  hashtags: string
  validated: boolean
  nets: Record<Platform, NetState>
  jobId?: string // envoi programmé en cours
  scheduledAt?: number
}

export const INFO: Record<Platform, { name: string; color: string; limit: number; open: string; icon: string }> = {
  tiktok: { name: 'TikTok', color: '#111', limit: 2200, open: 'https://www.tiktok.com/upload', icon: '♪' },
  instagram: { name: 'Instagram', color: '#e1306c', limit: 2200, open: 'https://www.instagram.com', icon: '◎' },
  youtube: { name: 'YouTube Shorts', color: '#ff0033', limit: 5000, open: 'https://studio.youtube.com', icon: '▶' },
}

export const YT_TITLE_MAX = 100
export const IG_MAX_TAGS = 30

export function normalizeTags(raw: string): string {
  return raw
    .split(/[\s,]+/)
    .map((t) => t.trim().replace(/^#+/, ''))
    .filter(Boolean)
    .map((t) => `#${t}`)
    .join(' ')
}

export function countTags(text: string): number {
  return (text.match(/#[\p{L}\p{N}_]+/gu) || []).length
}

function join(caption: string, tags: string): string {
  return [caption.trim(), normalizeTags(tags)].filter(Boolean).join('\n\n')
}

export function ytTitle(caption: string, short = true): string {
  const first = caption.trim().split('\n')[0] || tr('Ma vidéo', 'My video')
  const suffix = short ? ' #Shorts' : ''
  const max = YT_TITLE_MAX - suffix.length
  const base = first.length > max ? first.slice(0, max - 1).trimEnd() + '…' : first
  return base + suffix
}

/** Remplit automatiquement les versions qui n'ont pas été retouchées à la main. */
export function autofill(post: Post): Post {
  const nets = { ...post.nets }
  if (!nets.tiktok.edited) nets.tiktok = { ...nets.tiktok, text: join(post.caption, post.hashtags) }
  if (!nets.instagram.edited) {
    const tags = normalizeTags(post.hashtags).split(' ').filter(Boolean).slice(0, IG_MAX_TAGS).join(' ')
    nets.instagram = { ...nets.instagram, text: join(post.caption, tags) }
  }
  if (!nets.youtube.edited)
    nets.youtube = {
      ...nets.youtube,
      title: ytTitle(post.caption, nets.youtube.format !== 'video'),
      text: join(post.caption, post.hashtags),
    }
  return { ...post, nets }
}

export function newPost(): Post {
  const net = (): NetState => ({ on: true, text: '', title: '', edited: false, status: 'brouillon' })
  return {
    id: crypto.randomUUID(),
    createdAt: new Date().toISOString(),
    fileName: '',
    caption: '',
    hashtags: '',
    validated: false,
    tiktok: newTikTokOptions(),
    nets: { tiktok: net(), instagram: net(), youtube: net() },
  }
}

/** Problèmes qui empêchent de valider. */
export function problems(post: Post, opts: { tiktokConnected?: boolean } = {}): string[] {
  const out: string[] = []
  const on = PLATFORMS.filter((p) => post.nets[p].on)
  if (!post.fileName && !post.videoUrl) out.push(tr('Ajoute une vidéo.', 'Add a video.'))
  if (!on.length) out.push(tr('Choisis au moins un réseau.', 'Choose at least one network.'))
  for (const p of on) {
    const n = post.nets[p]
    if (n.text.length > INFO[p].limit) out.push(tr(`${INFO[p].name} : texte trop long.`, `${INFO[p].name}: text too long.`))
  }
  if (post.nets.instagram.on && countTags(post.nets.instagram.text) > IG_MAX_TAGS)
    out.push(tr(`Instagram : ${IG_MAX_TAGS} hashtags maximum.`, `Instagram: ${IG_MAX_TAGS} hashtags maximum.`))
  if (post.nets.tiktok.on && opts.tiktokConnected) {
    const o = post.tiktok ?? newTikTokOptions()
    if (!o.privacy) out.push(tr('TikTok : choisis qui peut voir la vidéo.', 'TikTok: choose who can view the video.'))
    if (o.commercial && !o.yourBrand && !o.brandedContent)
      out.push(tr('TikTok : indique si c’est ta marque ou un contenu sponsorisé.', 'TikTok: say whether it is your brand or branded content.'))
    if (o.commercial && o.brandedContent && o.privacy === 'SELF_ONLY')
      out.push(tr('TikTok : un contenu sponsorisé ne peut pas être en « Moi uniquement ».', 'TikTok: branded content cannot be set to “Only me”.'))
    if (o.maxDuration && post.duration && post.duration > o.maxDuration)
      out.push(tr(`TikTok : vidéo trop longue (${Math.round(post.duration)} s, maximum ${o.maxDuration} s).`, `TikTok: video too long (${Math.round(post.duration)} s, maximum ${o.maxDuration} s).`))
  }
  if (post.nets.youtube.on) {
    const t = post.nets.youtube.title.trim()
    if (!t) out.push(tr('YouTube : le titre est obligatoire.', 'YouTube: a title is required.'))
    if (t.length > YT_TITLE_MAX) out.push(tr(`YouTube : titre limité à ${YT_TITLE_MAX} caractères.`, `YouTube: title limited to ${YT_TITLE_MAX} characters.`))
  }
  return out
}

let KEY = 'unclic:history'
/** Historique séparé pour chaque compte sur cet appareil. */
export function setHistoryUser(uid: string) {
  KEY = `unclic:history:${uid}`
}
export function loadHistory(): Post[] {
  try {
    return JSON.parse(localStorage.getItem(KEY) || '[]') as Post[]
  } catch {
    return []
  }
}
export function saveToHistory(post: Post): Post[] {
  const list = loadHistory().filter((p) => p.id !== post.id)
  list.unshift(post)
  const trimmed = list.slice(0, 60)
  try {
    localStorage.setItem(KEY, JSON.stringify(trimmed))
  } catch {
    // stockage plein : on retire les miniatures des plus anciennes
    localStorage.setItem(KEY, JSON.stringify(trimmed.map((p, i) => (i > 10 ? { ...p, thumb: undefined } : p))))
  }
  return trimmed
}
export function removeFromHistory(id: string): Post[] {
  const list = loadHistory().filter((p) => p.id !== id)
  localStorage.setItem(KEY, JSON.stringify(list))
  return list
}

export async function makeThumb(file: File): Promise<{ thumb?: string; duration?: number; width?: number; height?: number }> {
  return new Promise((resolve) => {
    const v = document.createElement('video')
    v.muted = true
    v.playsInline = true
    v.preload = 'metadata'
    v.src = URL.createObjectURL(file)
    let finished = false
    const done = (thumb?: string) => {
      if (finished) return
      finished = true
      URL.revokeObjectURL(v.src)
      resolve({
        thumb,
        duration: Number.isFinite(v.duration) ? v.duration : undefined,
        width: v.videoWidth || undefined,
        height: v.videoHeight || undefined,
      })
    }
    v.onloadeddata = () => {
      v.currentTime = Math.min(1, (v.duration || 2) / 2)
    }
    v.onseeked = () => {
      const c = document.createElement('canvas')
      const w = 180
      c.width = w
      c.height = Math.round((w * v.videoHeight) / (v.videoWidth || 1)) || 320
      c.getContext('2d')?.drawImage(v, 0, 0, c.width, c.height)
      done(c.toDataURL('image/jpeg', 0.7))
    }
    v.onerror = () => done(undefined)
    setTimeout(() => done(undefined), 8000)
  })
}

/** Pourquoi YouTube risque de classer la vidéo en « vidéo » et non en Short. */
export function shortsWarning(post: Post): string | null {
  if (post.nets.youtube.format === 'video') return null
  const why: string[] = []
  if (post.width && post.height && post.width > post.height) why.push(tr('elle est horizontale (il faut du vertical ou du carré)', 'it is horizontal (it must be vertical or square)'))
  if (post.duration && post.duration > 180) why.push(tr(`elle dure ${Math.round(post.duration)} s (3 min maximum)`, `it is ${Math.round(post.duration)} s long (3 min maximum)`))
  return why.length ? tr(`YouTube la publiera comme vidéo classique, pas en Short : ${why.join(' et ')}.`, `YouTube will post it as a regular video, not a Short: ${why.join(' and ')}.`) : null
}

/** Passe la version YouTube en Short ou en vidéo classique (ajoute ou retire #Shorts du titre). */
export function setYtFormat(n: NetState, format: 'short' | 'video'): NetState {
  const bare = n.title.replace(/\s*#shorts\b/gi, '').trim()
  let title = bare
  if (format === 'short') {
    const max = YT_TITLE_MAX - ' #Shorts'.length
    title = (bare.length > max ? bare.slice(0, max - 1).trimEnd() + '…' : bare) + ' #Shorts'
  }
  return { ...n, format, title }
}

/** Miniature à envoyer à un réseau (TikTok n'accepte qu'une image tirée de la vidéo). */
export function coverFor(post: Post, p: Platform): string | undefined {
  if (p === 'tiktok') return undefined
  return (post.coverMode ?? 'same') === 'same' ? post.covers?.all : post.covers?.[p]
}

export function coverUrls(post: Post): string[] {
  return Object.values(post.covers ?? {}).filter((u): u is string => Boolean(u))
}

/** Convertit une photo en JPEG (2 Mo max, côté max 1920 px) : format accepté par Instagram et YouTube. */
export async function toCoverJpeg(file: File): Promise<Blob> {
  const url = URL.createObjectURL(file)
  try {
    const img = await new Promise<HTMLImageElement>((ok, ko) => {
      const i = new Image()
      i.onload = () => ok(i)
      i.onerror = () => ko(new Error('Image illisible : choisis un JPG ou un PNG.'))
      i.src = url
    })
    let max = 1920
    for (let q = 0.92; ; q -= 0.08) {
      const scale = Math.min(1, max / Math.max(img.naturalWidth, img.naturalHeight))
      const c = document.createElement('canvas')
      c.width = Math.round(img.naturalWidth * scale)
      c.height = Math.round(img.naturalHeight * scale)
      c.getContext('2d')!.drawImage(img, 0, 0, c.width, c.height)
      const blob = await new Promise<Blob | null>((ok) => c.toBlob(ok, 'image/jpeg', q))
      if (!blob) throw new Error('Conversion de l’image impossible.')
      if (blob.size <= 2 * 1024 * 1024 || q < 0.5) return blob
      if (q < 0.7) max = 1280
    }
  } finally {
    URL.revokeObjectURL(url)
  }
}

/** Reporte dans une publication le résultat d'un envoi programmé (fait par le serveur). */
export function mergeJob(post: Post, job: { id: string; results: Partial<Record<Platform, { status: string; message?: string; url?: string }>> }): Post {
  if (post.jobId !== job.id) return post
  const nets = { ...post.nets }
  for (const p of PLATFORMS) {
    const r = job.results[p]
    if (!r) continue
    nets[p] = { ...nets[p], status: r.status as NetStatus, message: r.message ?? nets[p].message, url: r.url ?? nets[p].url, pendingId: undefined }
  }
  return { ...post, nets }
}

/** Met à jour l'historique avec les envois programmés, sans changer l'ordre. */
export function applyJobs(jobs: Parameters<typeof mergeJob>[1][]): Post[] {
  const list = loadHistory().map((p) => {
    const j = p.jobId && jobs.find((x) => x.id === p.jobId)
    return j ? mergeJob(p, j) : p
  })
  try {
    localStorage.setItem(KEY, JSON.stringify(list))
  } catch {
    /* stockage plein : tant pis, l'affichage reste à jour */
  }
  return list
}
