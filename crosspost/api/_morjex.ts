// API de la console Morjex pour crossloader. Accès avec la clé MORJEX_API_KEY (« Authorization: Bearer … »).
// Morjex ne voit jamais les mots de passe, les jetons des réseaux ni les vidéos.
//
// Visites : compteurs gardés en mémoire puis écrits par paquets dans Vercel Blob (fichiers chiffrés), pour
// économiser les opérations de stockage. Les jours passés sont regroupés en un fichier par jour.
// Le visiteur unique est une empreinte du jour (IP + navigateur, hachée), jamais l'IP elle-même ;
// les empreintes sont supprimées quand le jour est regroupé.
import { createHash, randomBytes, timingSafeEqual } from 'node:crypto'
import { del, list, put } from '@vercel/blob'
import {
  HttpError,
  PLATFORMS,
  decrypt,
  encrypt,
  findUser,
  json,
  loadAccess,
  saveAccess,
  saveUser,
  sessionOf,
  type User,
} from './_lib.js'

/* ---------- Clé et blocage ---------- */

const MIN_KEY = 32
const morjexKey = () => {
  const k = process.env.MORJEX_API_KEY?.trim()
  return k && k.length >= MIN_KEY ? k : null
}
const digest = (s: string) => createHash('sha256').update(s).digest()

export function checkMorjexKey(header: string | null, expected = morjexKey()): boolean {
  if (!expected) return false
  const m = header?.match(/^Bearer (\S+)$/)
  return Boolean(m) && timingSafeEqual(digest(m![1]!), digest(expected))
}

export const clientIp = (r: Request) => (r.headers.get('x-forwarded-for') || '').split(',')[0]!.trim() || 'inconnue'

const hits = new Map<string, number[]>()
function recent(key: string, windowMs: number) {
  const now = Date.now()
  const arr = (hits.get(key) ?? []).filter((t) => now - t < windowMs)
  hits.set(key, arr)
  return arr
}
/** 20 échecs de connexion en 15 min depuis une adresse : bloquée un moment. */
export const loginBlocked = (ip: string) => recent(`login:${ip}`, 15 * 60_000).length >= 20

/* ---------- Journal de sécurité (mémoire de l'instance) ---------- */

type EventType = 'login_failed' | 'login_rate_limited' | 'login_suspended' | 'morjex_key_refused' | 'morjex_action'
const events: { at: string; type: EventType; ip: string; detail: string }[] = []

export function maskEmail(email: string) {
  const at = email.lastIndexOf('@')
  return at < 1 ? '(email invalide)' : `${email[0]}***${email.slice(at)}`
}

export function recordEvent(type: EventType, ip: string, detail = '') {
  events.unshift({ at: new Date().toISOString(), type, ip: ip.slice(0, 64), detail: detail.slice(0, 200) })
  if (events.length > 300) events.length = 300
  if (type === 'login_failed') recent(`login:${ip}`, 15 * 60_000).push(Date.now())
}

/* ---------- Lecture des comptes ---------- */

interface Row {
  key: string // empreinte de l'e-mail (nom du fichier)
  user: User
  networks: string[]
}

const DAY = 86_400_000
const utcDay = (t = Date.now()) => new Date(t).toISOString().slice(0, 10)

async function listAll(prefix: string) {
  const out: { pathname: string; url: string }[] = []
  let cursor: string | undefined
  do {
    const r = await list({ prefix, cursor, limit: 1000 })
    out.push(...r.blobs)
    cursor = r.hasMore ? r.cursor : undefined
  } while (cursor)
  return out
}

/** Pour chaque fichier logique (versions <chemin>.v/…), l'adresse de la version la plus récente. */
function latest(blobs: { pathname: string; url: string }[], re: RegExp) {
  const best = new Map<string, { pathname: string; url: string; legacy: boolean }>()
  for (const b of blobs) {
    const m = b.pathname.match(re)
    if (!m) continue
    const legacy = !b.pathname.includes('.v/')
    const cur = best.get(m[1]!)
    if (!cur || (cur.legacy && !legacy) || (!legacy && b.pathname > cur.pathname)) best.set(m[1]!, { ...b, legacy })
  }
  return best
}

async function readUrl<T>(url: string, legacy: boolean): Promise<T | null> {
  const r = await fetch(legacy ? `${url}?v=${randomBytes(4).toString('hex')}` : url, { cache: 'no-store' }).catch(() => null)
  if (!r?.ok) return null
  try {
    return JSON.parse(decrypt(Buffer.from(await r.arrayBuffer()))) as T
  } catch {
    return null
  }
}

let rowsCache: { at: number; rows: Row[] } | null = null
async function allRows(fresh = false): Promise<Row[]> {
  if (!fresh && rowsCache && Date.now() - rowsCache.at < 60_000) return rowsCache.rows
  const [users, conns] = await Promise.all([listAll('secure/users/'), listAll('secure/connexions/')])
  const uFiles = latest(users, /^secure\/users\/([0-9a-f]{64})\.bin/)
  const cFiles = latest(conns, /^secure\/connexions\/([\w-]+)\.bin/)
  const rows = (
    await Promise.all(
      [...uFiles].map(async ([key, f]) => {
        const user = await readUrl<User>(f.url, f.legacy)
        if (!user) return null
        const c = cFiles.get(user.id.replace(/[^\w-]/g, ''))
        const store = c ? await readUrl<Record<string, unknown>>(c.url, c.legacy) : null
        return { key, user, networks: PLATFORMS.filter((p) => store?.[p]) } as Row
      }),
    )
  ).filter((r): r is Row => r !== null)
  rows.sort((a, b) => b.user.createdAt - a.user.createdAt)
  rowsCache = { at: Date.now(), rows }
  return rows
}

/* ---------- Visites ---------- */

const BOT = /bot|crawl|spider|slurp|preview|headless|lighthouse|facebookexternalhit|curl|wget|python|axios/i
type Chunk = { views: Record<string, number>; hashes: string[]; uids: string[] }
type Daily = { views: Record<string, number>; visitors: number; uids: string[] }
let buffer: { day: string; chunk: Chunk; seen: Set<string>; uids: Set<string> } | null = null
let lastFlush = Date.now()

export function normalizePath(raw: string): string | null {
  let p = raw.split(/[?#]/)[0] || '/'
  if (!p.startsWith('/') || p.length > 300 || /^\/(api|assets)(\/|$)/.test(p)) return null
  p = p.split('/').map((s) => (/^([0-9a-f-]{16,}|\d+|[A-Za-z0-9_-]{24,})$/.test(s) ? ':id' : s)).join('/')
  return (p.length > 1 ? p.replace(/\/+$/, '') : p).slice(0, 120)
}

async function flush() {
  if (!buffer) return
  const b = buffer
  buffer = null
  lastFlush = Date.now()
  const name = `stats/visits/${b.day}/${Date.now()}-${randomBytes(4).toString('hex')}.bin`
  try {
    await put(name, encrypt(JSON.stringify(b.chunk)), { access: 'public', addRandomSuffix: false, contentType: 'application/octet-stream' })
  } catch (e) {
    console.error('visites', e)
  }
}

export async function recordVisit(request: Request) {
  const ua = request.headers.get('user-agent') || ''
  if (!ua || BOT.test(ua)) return
  const body = (await request.json().catch(() => ({}))) as { path?: unknown }
  const path = normalizePath(String(body.path ?? '/'))
  if (!path) return
  const day = utcDay()
  if (buffer && buffer.day !== day) await flush()
  buffer ??= { day, chunk: { views: {}, hashes: [], uids: [] }, seen: new Set(), uids: new Set() }
  buffer.chunk.views[path] = (buffer.chunk.views[path] ?? 0) + 1
  const h = createHash('sha256').update(`${day}|${clientIp(request)}|${ua}|${process.env.TOKEN_SECRET ?? ''}`).digest('hex').slice(0, 24)
  if (!buffer.seen.has(h)) (buffer.seen.add(h), buffer.chunk.hashes.push(h))
  const s = sessionOf(request)
  if (s && !buffer.uids.has(s.uid)) (buffer.uids.add(s.uid), buffer.chunk.uids.push(s.uid))
  const total = Object.values(buffer.chunk.views).reduce((t, n) => t + n, 0)
  // Écrit par paquets : au plus toutes les 2 minutes, ou dès 25 pages vues.
  if (total >= 25 || Date.now() - lastFlush > 120_000) await flush()
}

function mergeChunks(chunks: Chunk[], base?: Daily | null): Daily {
  const views: Record<string, number> = { ...(base?.views ?? {}) }
  const hashes = new Set<string>()
  const uids = new Set(base?.uids ?? [])
  for (const c of chunks) {
    for (const [p, n] of Object.entries(c.views)) views[p] = (views[p] ?? 0) + n
    c.hashes.forEach((h) => hashes.add(h))
    c.uids.forEach((u) => uids.add(u))
  }
  return { views, visitors: (base?.visitors ?? 0) + hashes.size, uids: [...uids] }
}

async function dailyData(days = 30) {
  if (buffer) await flush()
  const today = utcDay()
  const files = await listAll('stats/')
  const partial = new Map<string, { pathname: string; url: string }[]>()
  const daily = new Map<string, { pathname: string; url: string }>()
  for (const f of files) {
    const m = f.pathname.match(/^stats\/(visits|daily)\/(\d{4}-\d{2}-\d{2})/)
    if (!m) continue
    if (m[1] === 'daily') daily.set(m[2]!, f)
    else partial.set(m[2]!, [...(partial.get(m[2]!) ?? []), f])
  }
  const read = async (url: string) => {
    const r = await fetch(url, { cache: 'no-store' }).catch(() => null)
    if (!r?.ok) return null
    try {
      return JSON.parse(decrypt(Buffer.from(await r.arrayBuffer())))
    } catch {
      return null
    }
  }
  const out = new Map<string, Daily>()
  const since = utcDay(Date.now() - (days + 7) * DAY)
  const allDays = new Set([...partial.keys(), ...daily.keys()])
  for (const day of [...allDays].sort()) {
    if (day < since) continue
    const base = daily.has(day) ? ((await read(daily.get(day)!.url)) as Daily | null) : null
    const parts = partial.get(day) ?? []
    const chunks = (await Promise.all(parts.map((p) => read(p.url)))).filter(Boolean) as Chunk[]
    const merged = mergeChunks(chunks, base)
    out.set(day, merged)
    // Jour terminé : on regroupe en un seul fichier et on efface les empreintes.
    if (day < today && parts.length) {
      try {
        await put(`stats/daily/${day}.bin`, encrypt(JSON.stringify(merged)), {
          access: 'public',
          addRandomSuffix: false,
          allowOverwrite: true,
          contentType: 'application/octet-stream',
        })
        await del(parts.map((p) => p.url))
      } catch (e) {
        console.error('regroupement', day, e)
      }
    }
  }
  return out
}

export async function visitStats() {
  const data = await dailyData(30)
  const list30 = Array.from({ length: 30 }, (_, i) => utcDay(Date.now() - (29 - i) * DAY))
  const daily = list30.map((day) => {
    const d = data.get(day)
    return { day, views: d ? Object.values(d.views).reduce((t, n) => t + n, 0) : 0, visitors: d?.visitors ?? 0 }
  })
  const sum = (n: number, k: 'views' | 'visitors') => daily.slice(-n).reduce((t, d) => t + d[k], 0)
  const pages: Record<string, number> = {}
  for (const day of list30) for (const [p, v] of Object.entries(data.get(day)?.views ?? {})) pages[p] = (pages[p] ?? 0) + v
  return {
    today: { views: sum(1, 'views'), visitors: sum(1, 'visitors') },
    last7d: { views: sum(7, 'views'), visitors: sum(7, 'visitors') },
    last30d: { views: sum(30, 'views'), visitors: sum(30, 'visitors') },
    daily,
    topPages: Object.entries(pages).sort((a, b) => b[1] - a[1]).slice(0, 10).map(([path, views]) => ({ path, views })),
    activeUids: (n: number) => {
      const s = new Set<string>()
      for (const day of list30.slice(-n)) data.get(day)?.uids.forEach((u) => s.add(u))
      return s
    },
  }
}

/* ---------- Réponses pour Morjex ---------- */

async function stats() {
  const [rows, visits, access] = await Promise.all([allRows(), visitStats(), loadAccess(true)])
  const now = Date.now()
  const since = (d: number) => rows.filter((r) => r.user.createdAt >= now - d * DAY).length
  const net = (p: string) => rows.filter((r) => r.networks.includes(p)).length
  const today = visits.activeUids(1).size
  return {
    users: {
      total: rows.length,
      admins: 0,
      suspended: Object.keys(access.suspended).length,
      premium: 0,
      new24h: since(1),
      new7d: since(7),
      new30d: since(30),
    },
    sessions: { active: today, connectedUsers: today, activeUsers7d: visits.activeUids(7).size, connectedHint: 'venus aujourd’hui' },
    extra: [
      { label: 'Comptes suspendus', value: Object.keys(access.suspended).length, warn: Object.keys(access.suspended).length > 0 },
      { label: 'TikTok reliés', value: net('tiktok') },
      { label: 'Instagram reliés', value: net('instagram') },
      { label: 'YouTube reliés', value: net('youtube') },
      { label: 'Inscriptions sur 30 jours', value: since(30) },
      { label: 'Connexions sur 7 jours', value: rows.filter((r) => (r.user.lastLoginAt ?? 0) >= now - 7 * DAY).length },
    ],
    signups: Array.from({ length: 14 }, (_, i) => {
      const day = utcDay(now - (13 - i) * DAY)
      return { day, count: rows.filter((r) => utcDay(r.user.createdAt) === day).length }
    }),
    generatedAt: new Date().toISOString(),
  }
}

async function users(url: URL) {
  const q = (url.searchParams.get('q') || '').trim().toLowerCase().slice(0, 100)
  const filter = url.searchParams.get('filter') || 'all'
  const page = Math.max(1, Math.min(10_000, Number(url.searchParams.get('page')) || 1))
  const [rows, access, visits] = await Promise.all([allRows(), loadAccess(true), visitStats()])
  const active = visits.activeUids(1)
  let L = rows.filter((r) => !q || r.user.email.includes(q))
  if (filter === 'suspended') L = L.filter((r) => access.suspended[r.user.id])
  if (filter === 'connected') L = L.filter((r) => active.has(r.user.id))
  if (filter === 'admins' || filter === 'premium') L = []
  const PAGE = 50
  return {
    count: L.length,
    page,
    pages: Math.max(1, Math.ceil(L.length / PAGE)),
    features: { roles: false },
    users: L.slice((page - 1) * PAGE, page * PAGE).map((r) => ({
      id: r.key,
      email: r.user.email,
      displayName: r.user.email.split('@')[0],
      role: 'USER',
      createdAt: new Date(r.user.createdAt).toISOString(),
      lastLoginAt: r.user.lastLoginAt ? new Date(r.user.lastLoginAt).toISOString() : null,
      suspendedAt: access.suspended[r.user.id] ? new Date(access.suspended[r.user.id]!.at).toISOString() : null,
      activeSessions: null, // sessions = cookies signés : nombre inconnu
      riotIds: r.networks.map((p) => ({ tiktok: 'TikTok', instagram: 'Instagram', youtube: 'YouTube' })[p] ?? p),
    })),
  }
}

async function userAction(id: string | null, request: Request) {
  const b = (await request.json().catch(() => ({}))) as { action?: string }
  const row = (await allRows(true)).find((r) => r.key === id)
  if (!row) throw new HttpError('Compte introuvable.', 404)
  const user = (await findUser(row.user.email)) ?? row.user
  const access = await loadAccess(true)
  let detail: string
  if (b.action === 'suspend') {
    access.suspended[user.id] = { at: Date.now(), email: user.email }
    await saveAccess(access)
    await saveUser({ ...user, suspendedAt: Date.now() })
    detail = 'suspendu (sessions fermées)'
  } else if (b.action === 'unsuspend') {
    delete access.suspended[user.id]
    access.revokedBefore[user.id] = Date.now() // les anciennes sessions restent fermées
    await saveAccess(access)
    const { suspendedAt: _s, ...rest } = user
    await saveUser(rest)
    detail = 'réactivé'
  } else if (b.action === 'revokeSessions') {
    access.revokedBefore[user.id] = Date.now()
    await saveAccess(access)
    detail = 'déconnecté partout'
  } else if (b.action === 'setRole') {
    throw new HttpError('crossloader n’a pas de rôle administrateur.', 400)
  } else throw new HttpError('Action inconnue.', 400)
  rowsCache = null
  recordEvent('morjex_action', `morjex ${clientIp(request)}`, `${maskEmail(user.email)} : ${detail}`)
  return { ok: true, detail, note: 'Prend effet en moins d’une minute.' }
}

async function security() {
  const [rows, access] = await Promise.all([allRows(), loadAccess(true)])
  const since = Date.now() - 3600_000
  const fails = new Map<string, number>()
  for (const e of events) if (e.type === 'login_failed' && Date.parse(e.at) >= since) fails.set(e.ip, (fails.get(e.ip) ?? 0) + 1)
  const url = process.env.APP_URL || ''
  return {
    features: { roles: false },
    checks: [
      { id: 'secret', ok: (process.env.TOKEN_SECRET?.length ?? 0) >= 32, label: 'Clé de chiffrement des comptes (TOKEN_SECRET)' },
      { id: 'blob', ok: Boolean(process.env.BLOB_READ_WRITE_TOKEN), label: 'Stockage chiffré (Vercel Blob)' },
      { id: 'mail', ok: Boolean(process.env.RESEND_API_KEY), label: 'Envoi d’e-mails (mot de passe oublié)' },
      { id: 'https', ok: !url || url.startsWith('https://'), label: 'Adresse publique en HTTPS' },
      { id: 'tiktok', ok: process.env.TIKTOK_AUDITED === 'true', label: 'Application TikTok validée (publication publique)' },
    ],
    admins: [],
    suspended: Object.entries(access.suspended).map(([uid, s]) => ({
      id: uid,
      email: s.email,
      displayName: s.email.split('@')[0],
      suspendedAt: new Date(s.at).toISOString(),
    })),
    suspiciousIps: [...fails].filter(([, n]) => n >= 5).map(([ip, failures]) => ({ ip, failures })),
    events: events.slice(0, 200),
    totalUsers: rows.length,
    note: 'Le journal est gardé en mémoire par chaque serveur Vercel : il est partiel et repart de zéro souvent.',
  }
}

/** Routeur de /api/morjex/<action> (une seule fonction Vercel). */
export async function handleMorjex(request: Request, action: string, id: string | null = null): Promise<Response> {
  try {
    if (action === 'visit' && request.method === 'POST') {
      const ip = clientIp(request)
      if (recent(`visit:${ip}`, 60_000).push(Date.now()) > 120) return json({ ok: false }, 429)
      await recordVisit(request)
      return json({ ok: true }, 202)
    }
    if (!morjexKey()) throw new HttpError('Console Morjex désactivée : MORJEX_API_KEY absente ou trop courte.', 503)
    const ip = clientIp(request)
    if (recent(`morjex:${ip}`, 15 * 60_000).length >= 10) throw new HttpError('Trop de tentatives.', 429)
    if (!checkMorjexKey(request.headers.get('authorization'))) {
      recordEvent('morjex_key_refused', ip)
      recent(`morjex:${ip}`, 15 * 60_000).push(Date.now())
      throw new HttpError('Clé Morjex invalide.', 401)
    }
    const url = new URL(request.url)
    if (request.method === 'GET' && action === 'stats') return json(await stats())
    if (request.method === 'GET' && action === 'visits') {
      const { activeUids: _a, ...v } = await visitStats()
      return json(v)
    }
    if (request.method === 'GET' && action === 'users') return json(await users(url))
    if (request.method === 'POST' && action === 'users') return json(await userAction(id, request))
    if (request.method === 'GET' && action === 'security') return json(await security())
    return json({ error: 'Introuvable.', message: 'Introuvable.' }, 404)
  } catch (e) {
    const status = e instanceof HttpError ? e.status : 500
    if (status === 500) console.error('morjex', e)
    const message = status === 500 ? 'Erreur interne.' : (e as Error).message
    return json({ error: message, message }, status)
  }
}
