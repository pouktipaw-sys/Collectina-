import { del } from '@vercel/blob'
import { UPLOAD_POST_API, checkAuth, isOwnBlobUrl, json, uploadPostKey } from './_lib.js'

const FINAL = ['completed', 'failed']

export async function GET(request: Request): Promise<Response> {
  const denied = checkAuth(request)
  if (denied) return denied
  const key = uploadPostKey()
  if (!key) return json({ error: 'UPLOAD_POST_API_KEY manque sur Vercel.' }, 500)

  const url = new URL(request.url)
  const requestId = url.searchParams.get('request_id')
  const jobId = url.searchParams.get('job_id')
  const videoUrl = url.searchParams.get('video')
  if (!requestId && !jobId) return json({ error: 'request_id ou job_id requis.' }, 400)

  const q = jobId ? `job_id=${encodeURIComponent(jobId)}` : `request_id=${encodeURIComponent(requestId!)}`
  const res = await fetch(`${UPLOAD_POST_API}/uploadposts/status?${q}`, {
    headers: { Authorization: `Apikey ${key}` },
  })
  const data = (await res.json().catch(() => ({}))) as Record<string, unknown>
  if (!res.ok) return json({ error: String(data.message || data.error || `Erreur ${res.status}`), status: res.status }, res.status)

  const status = String(data.status || 'pending')
  const results = Array.isArray(data.results) ? (data.results as { success?: boolean }[]) : []
  const allOk = results.length > 0 && results.every((r) => r.success)
  // Quand tout est publié, la vidéo temporaire est supprimée du stockage.
  // En cas d'erreur, on la garde pour pouvoir réessayer.
  if (FINAL.includes(status) && allOk && isOwnBlobUrl(videoUrl)) {
    await del(videoUrl).catch(() => undefined)
  }
  return json({ status, results })
}
