import { head } from '@vercel/blob'
import { DRIVERS, type TikTokOptions } from './_platforms.js'
import { getToken } from './_session.js'
import { HttpError, isOwnBlobUrl, isPlatform, json, requireAuth, safe } from './_lib.js'

interface Body {
  platform: string
  videoUrl: string
  caption?: string
  title?: string
  description?: string
  ytFormat?: 'short' | 'video'
  coverUrl?: string
  tiktokCoverMs?: number
  tiktok?: TikTokOptions
}

// Publie la vidéo sur UN réseau (l'app appelle cette route une fois par réseau, en parallèle).
export function POST(request: Request) {
  return safe(async () => {
    const uid = await requireAuth(request)
    const b = (await request.json()) as Body
    if (!isPlatform(b.platform)) throw new HttpError('Réseau inconnu.')
    if (!isOwnBlobUrl(b.videoUrl, uid)) throw new HttpError('Vidéo invalide.')
    if (b.coverUrl && !isOwnBlobUrl(b.coverUrl, uid)) throw new HttpError('Miniature invalide.')
    if (b.platform === 'youtube' && !b.title?.trim()) throw new HttpError('Le titre YouTube est obligatoire.')
    const meta = await head(b.videoUrl)
    const token = await getToken(uid, b.platform)
    const result = await DRIVERS[b.platform].publish(token, {
      videoUrl: b.videoUrl,
      size: meta.size,
      caption: b.caption ?? '',
      title: b.title ?? '',
      description: b.description ?? '',
      ytFormat: b.ytFormat === 'video' ? 'video' : 'short',
      coverUrl: b.coverUrl || undefined,
      tiktokCoverMs: typeof b.tiktokCoverMs === 'number' && Number.isFinite(b.tiktokCoverMs) ? b.tiktokCoverMs : undefined,
      tiktok: b.tiktok,
    })
    return json(result)
  })
}
