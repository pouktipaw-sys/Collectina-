export type Platform = 'tiktok' | 'instagram' | 'youtube'
export const PLATFORMS: Platform[] = ['tiktok', 'instagram', 'youtube']

export type NetStatus = 'brouillon' | 'validé' | 'envoi' | 'programmé' | 'publié' | 'erreur'

export interface NetState {
  on: boolean
  text: string // légende (TikTok, Instagram) ou description (YouTube)
  title: string // YouTube seulement
  edited: boolean
  status: NetStatus
  message?: string
  url?: string
  requestId?: string
  jobId?: string
}

export interface Post {
  id: string
  createdAt: string
  fileName: string
  thumb?: string
  videoUrl?: string
  caption: string
  hashtags: string
  scheduledDate?: string
  validated: boolean
  nets: Record<Platform, NetState>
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

export function ytTitle(caption: string): string {
  const first = caption.trim().split('\n')[0] || 'Collectina'
  const suffix = ' #Shorts'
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
    nets.youtube = { ...nets.youtube, title: ytTitle(post.caption), text: join(post.caption, post.hashtags) }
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
    nets: { tiktok: net(), instagram: net(), youtube: net() },
  }
}

/** Problèmes qui empêchent de valider. */
export function problems(post: Post): string[] {
  const out: string[] = []
  const on = PLATFORMS.filter((p) => post.nets[p].on)
  if (!post.fileName && !post.videoUrl) out.push('Ajoute une vidéo.')
  if (!on.length) out.push('Choisis au moins un réseau.')
  for (const p of on) {
    const n = post.nets[p]
    if (n.text.length > INFO[p].limit) out.push(`${INFO[p].name} : texte trop long.`)
  }
  if (post.nets.instagram.on && countTags(post.nets.instagram.text) > IG_MAX_TAGS)
    out.push(`Instagram : ${IG_MAX_TAGS} hashtags maximum.`)
  if (post.nets.youtube.on) {
    const t = post.nets.youtube.title.trim()
    if (!t) out.push('YouTube : le titre est obligatoire.')
    if (t.length > YT_TITLE_MAX) out.push(`YouTube : titre limité à ${YT_TITLE_MAX} caractères.`)
  }
  if (post.scheduledDate && new Date(post.scheduledDate).getTime() < Date.now() + 60_000)
    out.push('La date programmée doit être dans le futur.')
  return out
}

const KEY = 'collectina-post:history'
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

export async function makeThumb(file: File): Promise<string | undefined> {
  return new Promise((resolve) => {
    const v = document.createElement('video')
    v.muted = true
    v.playsInline = true
    v.preload = 'metadata'
    v.src = URL.createObjectURL(file)
    const done = (r?: string) => {
      URL.revokeObjectURL(v.src)
      resolve(r)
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
