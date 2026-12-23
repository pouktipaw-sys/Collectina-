import { del } from '@vercel/blob'
import { HttpError, isOwnBlobUrl, json, requireAuth, safe } from './_lib.js'

// Supprime la vidéo (et les miniatures) temporaires une fois publiées partout.
export function POST(request: Request) {
  return safe(async () => {
    const uid = await requireAuth(request)
    const { videoUrl, urls } = (await request.json()) as { videoUrl?: string; urls?: string[] }
    const list = [videoUrl, ...(Array.isArray(urls) ? urls : [])].filter(Boolean)
    if (!list.length || !list.every((u) => isOwnBlobUrl(u, uid))) throw new HttpError('Fichier invalide.')
    await del(list as string[])
    return json({ ok: true })
  })
}
