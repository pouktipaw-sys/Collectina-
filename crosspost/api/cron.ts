import { timingSafeEqual } from 'node:crypto'
import { waitUntil } from '@vercel/functions'
import { listJobs, loadJob, removeJob, runJob, saveJob } from './_jobs.js'
import { json, safe, writeEncrypted } from './_lib.js'

const DAY = 24 * 3600 * 1000

// Réveil appelé toutes les 5 minutes (cron-job.org) : publie les envois programmés arrivés à l'heure.
export function GET(request: Request) {
  return safe(async () => {
    const key = new URL(request.url).searchParams.get('key') ?? ''
    const secret = process.env.CRON_SECRET ?? ''
    const ok = secret.length >= 16 && key.length === secret.length && timingSafeEqual(Buffer.from(key), Buffer.from(secret))
    if (!ok) return json({ error: 'Accès refusé.' }, 401)
    const start = Date.now()
    await writeEncrypted('secure/cron-last.bin', { at: start }).catch(() => undefined)
    const due = (await listJobs()).filter((j) => j.at <= start).sort((a, b) => a.at - b.at)
    // On répond tout de suite (cron-job.org coupe à 30 s) et on publie en arrière-plan.
    waitUntil(work(due, start).catch((e) => console.error('cron', e)))
    return json({ ok: true, due: due.length })
  })
}

async function work(due: { uid: string; id: string; at: number }[], start: number) {
    for (const ref of due) {
      if (Date.now() - start > 200_000) break // on garde de la marge : le reste partira au prochain réveil
      const job = await loadJob(ref.uid, ref.id)
      console.log('cron job', ref.id, job ? job.state : 'introuvable', job ? JSON.stringify(job.results) : '')
      if (!job) continue
      if (job.state === 'done') {
        if (Date.now() - (job.doneAt ?? job.at) > 7 * DAY) await removeJob(job.uid, job.id)
        continue
      }
      if (job.state === 'running' && job.lockedAt && Date.now() - job.lockedAt < 10 * 60_000) continue
      job.state = 'running'
      job.lockedAt = Date.now()
      await saveJob(job)
      const done = await runJob(job)
      console.log('cron résultat', ref.id, done.state, JSON.stringify(done.results))
      await saveJob(done)
    }
}
