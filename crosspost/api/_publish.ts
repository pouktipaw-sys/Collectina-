import { head } from '@vercel/blob'
import { DRIVERS, type PublishResult, type TikTokOptions } from './_platforms.js'
import { getToken } from './_session.js'
import { HttpError, isOwnBlobUrl, isPlatform, type Platform } from './_lib.js'

/** Ce qu'il faut pour publier une vidéo sur UN réseau. */
export interface PublishBody {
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

/** Vérifie la demande (vidéo et miniature de CETTE personne, titre YouTube…). */
export function checkBody(uid: string, b: PublishBody): Platform {
  if (!isPlatform(b.platform)) throw new HttpError('Réseau inconnu.')
  if (!isOwnBlobUrl(b.videoUrl, uid)) throw new HttpError('Vidéo invalide.')
  if (b.coverUrl && !isOwnBlobUrl(b.coverUrl, uid)) throw new HttpError('Miniature invalide.')
  if (b.platform === 'youtube' && !b.title?.trim()) throw new HttpError('Le titre YouTube est obligatoire.')
  return b.platform
}

export async function publishOne(uid: string, b: PublishBody): Promise<PublishResult> {
  const p = checkBody(uid, b)
  const meta = await head(b.videoUrl)
  const token = await getToken(uid, p)
  return DRIVERS[p].publish(token, {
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
}

export async function statusOne(uid: string, p: Platform, id: string): Promise<PublishResult> {
  return DRIVERS[p].status(await getToken(uid, p), id)
}
