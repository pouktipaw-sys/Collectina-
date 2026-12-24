import { randomBytes } from 'node:crypto'
import { del } from '@vercel/blob'
import { checkBody, type PublishBody } from './_publish.js'
import { listJobs, loadJob, removeJob, saveJob, type Job } from './_jobs.js'
import { HttpError, isOwnBlobUrl, json, requireAuth, safe, type Platform } from './_lib.js'

const DAY = 24 * 3600 * 1000

// Liste des envois programmés de la personne (avec leur résultat).
export function GET(request: Request) {
  return safe(async () => {
    const uid = requireAuth(request)
    const jobs = (await Promise.all((await listJobs(uid)).map((j) => loadJob(uid, j.id)))).filter(Boolean) as Job[]
    return json({
      jobs: jobs.map((j) => ({ id: j.id, postId: j.postId, at: j.at, state: j.state, results: j.results })),
    })
  })
}

// Programmer un envoi.
export function POST(request: Request) {
  return safe(async () => {
    const uid = requireAuth(request)
    const b = (await request.json()) as { at?: number; postId?: string; items?: PublishBody[]; cleanup?: string[] }
    const at = Number(b.at)
    if (!Number.isFinite(at) || at < Date.now() + 60_000) throw new HttpError('Choisis une heure dans le futur (au moins dans 1 minute).')
    if (at > Date.now() + 60 * DAY) throw new HttpError('Programmation possible jusqu’à 60 jours à l’avance.')
    if (!Array.isArray(b.items) || !b.items.length || b.items.length > 3) throw new HttpError('Choisis au moins un réseau.')
    const seen = new Set<string>()
    for (const it of b.items) {
      const p = checkBody(uid, it)
      if (seen.has(p)) throw new HttpError('Réseau en double.')
      seen.add(p)
    }
    const cleanup = (Array.isArray(b.cleanup) ? b.cleanup : []).filter((u) => isOwnBlobUrl(u, uid))
    const id = `${Math.round(at)}-${randomBytes(5).toString('hex')}`
    const results: Job['results'] = {}
    for (const it of b.items) results[it.platform as Platform] = { status: 'programmé' }
    const job: Job = { id, uid, postId: String(b.postId ?? '').slice(0, 80), at: Math.round(at), items: b.items, cleanup, results, state: 'waiting' }
    await saveJob(job)
    return json({ id, at: job.at })
  })
}

// Annuler un envoi programmé (pas encore parti).
export function DELETE(request: Request) {
  return safe(async () => {
    const uid = requireAuth(request)
    const id = new URL(request.url).searchParams.get('id') ?? ''
    const job = await loadJob(uid, id)
    if (!job) throw new HttpError('Envoi programmé introuvable.', 404)
    if (job.state !== 'waiting' || Object.values(job.results).some((r) => r && r.status !== 'programmé'))
      throw new HttpError('Trop tard : l’envoi a déjà commencé.', 409)
    await removeJob(uid, id)
    const keep = new URL(request.url).searchParams.get('keepVideo') === '1'
    if (!keep && job.cleanup.length) await del(job.cleanup).catch(() => undefined)
    return json({ ok: true })
  })
}
