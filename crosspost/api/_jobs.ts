import { del, list } from '@vercel/blob'
import { publishOne, statusOne, type PublishBody } from './_publish.js'
import { isOwnBlobUrl, readEncrypted, removeEncrypted, writeEncrypted, type Platform } from './_lib.js'

/* Publications programmées : une fiche chiffrée par envoi, publiée par /api/cron à l'heure prévue. */

export interface JobResult {
  status: 'programmé' | 'envoi' | 'publié' | 'erreur'
  message?: string
  url?: string
  pendingId?: string
}
export interface Job {
  id: string // "<heure en ms>-<aléatoire>"
  uid: string
  postId: string
  at: number
  items: PublishBody[]
  cleanup: string[] // vidéo + miniatures à effacer une fois tout publié
  results: Partial<Record<Platform, JobResult>>
  state: 'waiting' | 'running' | 'done'
  lockedAt?: number
  doneAt?: number
}

const ROOT = 'secure/schedule/'
const pathOf = (uid: string, id: string) => `${ROOT}${uid}/${id}.bin`
const safeId = (s: string) => /^[\w-]{1,80}$/.test(s)

export const loadJob = (uid: string, id: string) => (safeId(uid) && safeId(id) ? readEncrypted<Job>(pathOf(uid, id)) : Promise.resolve(null))
export const saveJob = (j: Job) => writeEncrypted(pathOf(j.uid, j.id), j)
export const removeJob = (uid: string, id: string) => removeEncrypted(pathOf(uid, id))

/** Toutes les fiches (uid + id), sans les déchiffrer. */
export async function listJobs(uid?: string): Promise<{ uid: string; id: string; at: number }[]> {
  const prefix = uid ? `${ROOT}${uid}/` : ROOT
  const seen = new Map<string, { uid: string; id: string; at: number }>()
  let cursor: string | undefined
  do {
    const r = await list({ prefix, cursor, limit: 1000 })
    for (const b of r.blobs) {
      const m = b.pathname.slice(ROOT.length).match(/^([\w-]+)\/((\d+)-[\w]+)\.bin/)
      if (m) seen.set(`${m[1]}/${m[2]}`, { uid: m[1], id: m[2], at: Number(m[3]) })
    }
    cursor = r.hasMore ? r.cursor : undefined
  } while (cursor)
  return [...seen.values()]
}

const final = (r?: JobResult) => r?.status === 'publié' || r?.status === 'erreur'

/** Fait avancer une fiche : publie ce qui n'est pas parti, suit ce qui est en cours. */
export async function runJob(j: Job): Promise<Job> {
  for (const item of j.items) {
    const p = item.platform as Platform
    const cur = j.results[p]
    if (final(cur)) continue
    try {
      const r = cur?.pendingId ? await statusOne(j.uid, p, cur.pendingId) : await publishOne(j.uid, item)
      j.results[p] = r.done
        ? { status: r.success ? 'publié' : 'erreur', message: r.message, url: r.url ?? cur?.url }
        : { status: 'envoi', message: r.message, url: r.url, pendingId: r.pendingId ?? cur?.pendingId }
    } catch (e) {
      j.results[p] = { status: 'erreur', message: (e as Error).message }
    }
  }
  const all = j.items.map((i) => j.results[i.platform as Platform])
  if (all.every(final)) {
    j.state = 'done'
    j.doneAt = Date.now()
    if (all.every((r) => r?.status === 'publié')) {
      const urls = j.cleanup.filter((u) => isOwnBlobUrl(u, j.uid))
      if (urls.length) await del(urls).catch(() => undefined)
    }
  } else j.state = 'waiting'
  j.lockedAt = undefined
  return j
}
