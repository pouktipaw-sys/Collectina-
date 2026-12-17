import { del } from '@vercel/blob'
import { HttpError, isOwnBlobUrl, json, requireAuth, safe } from './_lib.js'

// Supprime la vidéo temporaire une fois publiée partout.
export function POST(request: Request) {
  return safe(async () => {
    const uid = requireAuth(request)
    const { videoUrl } = (await request.json()) as { videoUrl?: string }
    if (!isOwnBlobUrl(videoUrl, uid)) throw new HttpError('Vidéo invalide.')
    await del(videoUrl)
    return json({ ok: true })
  })
}
