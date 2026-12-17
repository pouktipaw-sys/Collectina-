import { UPLOAD_POST_API, checkAuth, isOwnBlobUrl, json, uploadPostKey } from './_lib.js'

type Platform = 'tiktok' | 'instagram' | 'youtube'
interface PublishBody {
  requestId: string
  videoUrl: string
  platforms: Platform[]
  tiktokCaption?: string
  instagramCaption?: string
  youtubeTitle?: string
  youtubeDescription?: string
  scheduledDate?: string // "2026-12-24T18:00" (heure locale)
  timezone?: string
}

const ALLOWED: Platform[] = ['tiktok', 'instagram', 'youtube']

export async function POST(request: Request): Promise<Response> {
  const denied = checkAuth(request)
  if (denied) return denied
  const key = uploadPostKey()
  const user = process.env.UPLOAD_POST_USER
  if (!key || !user) return json({ error: 'UPLOAD_POST_API_KEY ou UPLOAD_POST_USER manque sur Vercel.' }, 500)

  const b = (await request.json()) as PublishBody
  const platforms = (b.platforms || []).filter((p) => ALLOWED.includes(p))
  if (!platforms.length) return json({ error: 'Aucun réseau choisi.' }, 400)
  if (!isOwnBlobUrl(b.videoUrl)) return json({ error: 'Vidéo invalide.' }, 400)
  if (!b.requestId || !/^[\w-]{8,80}$/.test(b.requestId)) return json({ error: 'Identifiant invalide.' }, 400)

  const youtubeTitle = (b.youtubeTitle || '').trim()
  if (platforms.includes('youtube') && !youtubeTitle) return json({ error: 'Le titre YouTube est obligatoire.' }, 400)

  const payload: Record<string, unknown> = {
    user,
    platform: platforms,
    video: b.videoUrl,
    title: youtubeTitle || b.tiktokCaption || b.instagramCaption || 'Collectina',
    request_id: b.requestId,
    async_upload: true,
  }
  if (platforms.includes('tiktok')) {
    payload.tiktok_title = b.tiktokCaption || ''
    payload.privacy_level = 'PUBLIC_TO_EVERYONE'
  }
  if (platforms.includes('instagram')) {
    payload.instagram_description = b.instagramCaption || ''
    payload.media_type = 'REELS'
  }
  if (platforms.includes('youtube')) {
    payload.youtube_title = youtubeTitle
    payload.youtube_description = b.youtubeDescription || ''
    payload.privacyStatus = 'public'
  }
  if (b.scheduledDate) {
    payload.scheduled_date = b.scheduledDate
    payload.timezone = b.timezone || 'Europe/Paris'
    delete payload.async_upload
  }

  const res = await fetch(`${UPLOAD_POST_API}/upload`, {
    method: 'POST',
    headers: {
      Authorization: `Apikey ${key}`,
      'content-type': 'application/json',
      'Idempotency-Key': b.requestId,
    },
    body: JSON.stringify(payload),
  })
  const data = (await res.json().catch(() => ({}))) as Record<string, unknown>
  if (!res.ok || data.success === false) {
    const msg = (data.message || data.error || `Erreur Upload-Post (${res.status})`) as string
    return json({ error: String(msg), status: res.status, details: data }, res.status >= 400 ? res.status : 502)
  }
  return json({
    requestId: (data.request_id as string) || b.requestId,
    jobId: (data.job_id as string) || null,
    scheduledDate: (data.scheduled_date as string) || null,
    results: data.results ?? null, // présent si Upload-Post a répondu tout de suite
  })
}
