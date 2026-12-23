import { createCipheriv, createDecipheriv, createHmac, randomBytes, createHash, scryptSync, timingSafeEqual } from 'node:crypto'
import { del, head, list, put } from '@vercel/blob'

export type Platform = 'instagram' | 'youtube' | 'tiktok'
export const PLATFORMS: Platform[] = ['instagram', 'youtube', 'tiktok']
export const isPlatform = (p: unknown): p is Platform => PLATFORMS.includes(p as Platform)

export function json(data: unknown, status = 200): Response {
  return new Response(JSON.stringify(data), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' },
  })
}

export class HttpError extends Error {
  constructor(message: string, public status = 400) {
    super(message)
  }
}

/** Exécute un handler et transforme les erreurs en réponse JSON lisible. */
export async function safe(fn: () => Promise<Response>): Promise<Response> {
  try {
    return await fn()
  } catch (e) {
    const status = e instanceof HttpError ? e.status : 500
    console.error(e)
    return json({ error: (e as Error).message || 'Erreur inconnue' }, status)
  }
}

/* ---------- Chiffrement des jetons ---------- */

function key(): Buffer {
  const s = process.env.TOKEN_SECRET
  if (!s || s.length < 32) throw new HttpError('TOKEN_SECRET manque sur Vercel.', 500)
  return createHash('sha256').update(s).digest()
}

export function encrypt(plain: string): Buffer {
  const iv = randomBytes(12)
  const c = createCipheriv('aes-256-gcm', key(), iv)
  const body = Buffer.concat([c.update(plain, 'utf8'), c.final()])
  return Buffer.concat([iv, c.getAuthTag(), body])
}

export function decrypt(buf: Buffer): string {
  const d = createDecipheriv('aes-256-gcm', key(), buf.subarray(0, 12))
  d.setAuthTag(buf.subarray(12, 28))
  return Buffer.concat([d.update(buf.subarray(28)), d.final()]).toString('utf8')
}

/** "state" OAuth signé : empêche qu'une autre personne branche son compte à ta place. */
export function signState(data: Record<string, unknown>): string {
  const payload = Buffer.from(JSON.stringify({ ...data, exp: Date.now() + 15 * 60_000 })).toString('base64url')
  const sig = createHmac('sha256', key()).update(payload).digest('base64url')
  return `${payload}.${sig}`
}

export function verifyState(state: string | null): Record<string, any> {
  const [payload, sig] = (state || '').split('.')
  if (!payload || !sig) throw new HttpError('Lien de connexion invalide.')
  const expected = createHmac('sha256', key()).update(payload).digest('base64url')
  if (sig.length !== expected.length || !timingSafeEqual(Buffer.from(sig), Buffer.from(expected)))
    throw new HttpError('Lien de connexion invalide.')
  const data = JSON.parse(Buffer.from(payload, 'base64url').toString())
  if (data.exp < Date.now()) throw new HttpError('Lien de connexion expiré, recommence.')
  return data
}

/* ---------- Comptes utilisateurs ---------- */

export interface User {
  id: string
  email: string
  salt: string
  hash: string
  createdAt: number
  lastLoginAt?: number
  suspendedAt?: number // compte suspendu depuis la console Morjex
}

const emailKey = (email: string) => createHash('sha256').update(email.trim().toLowerCase()).digest('hex')

export function normalizeEmail(email: unknown): string {
  const e = String(email ?? '').trim().toLowerCase()
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(e) || e.length > 200) throw new HttpError('Adresse e-mail invalide.')
  return e
}

export function hashPassword(password: string, salt = randomBytes(16).toString('hex')) {
  return { salt, hash: scryptSync(password, salt, 64).toString('hex') }
}

export function checkPassword(user: User, password: string): boolean {
  const a = Buffer.from(hashPassword(password, user.salt).hash, 'hex')
  const b = Buffer.from(user.hash, 'hex')
  return a.length === b.length && timingSafeEqual(a, b)
}

/* Chaque sauvegarde crée un NOUVEAU fichier (<chemin>.v/<horodatage>.bin) et efface les anciens.
   On lit toujours le plus récent via list() (API, jamais en cache) : impossible de relire une vieille version
   depuis le cache du CDN, ce qui affichait « Non connecté » juste après une connexion. */
const versions = (path: string) => `${path}.v/`

async function fetchDecrypt<T>(url: string): Promise<T | null> {
  const r = await fetch(url, { cache: 'no-store' }).catch(() => null)
  if (!r || !r.ok) return null
  try {
    return JSON.parse(decrypt(Buffer.from(await r.arrayBuffer()))) as T
  } catch {
    return null
  }
}

export async function readEncrypted<T>(path: string): Promise<T | null> {
  const { blobs } = await list({ prefix: versions(path) })
  if (blobs.length) {
    const last = blobs.reduce((a, b) => (a.pathname > b.pathname ? a : b))
    return fetchDecrypt<T>(last.url)
  }
  // ancien format (un seul fichier réécrit) : on le lit en contournant le cache
  const h = await head(path).catch(() => null)
  return h ? fetchDecrypt<T>(`${h.url}?v=${h.uploadedAt.getTime()}-${randomBytes(4).toString('hex')}`) : null
}

export async function writeEncrypted(path: string, data: unknown): Promise<void> {
  const name = `${versions(path)}${Date.now()}-${randomBytes(4).toString('hex')}.bin`
  await put(name, encrypt(JSON.stringify(data)), {
    access: 'public',
    addRandomSuffix: false,
    contentType: 'application/octet-stream',
  })
  const { blobs } = await list({ prefix: versions(path) })
  const old = blobs.filter((b) => b.pathname < name).map((b) => b.url)
  const legacy = await head(path).catch(() => null)
  if (legacy) old.push(legacy.url)
  if (old.length) await del(old).catch(() => {})
}

async function removeEncrypted(path: string): Promise<void> {
  const { blobs } = await list({ prefix: versions(path) })
  const urls = blobs.map((b) => b.url)
  const legacy = await head(path).catch(() => null)
  if (legacy) urls.push(legacy.url)
  if (urls.length) await del(urls)
}

export const findUser = (email: string) => readEncrypted<User>(`secure/users/${emailKey(email)}.bin`)
export const saveUser = (u: User) => writeEncrypted(`secure/users/${emailKey(u.email)}.bin`, u)
export const deleteUser = (email: string) => removeEncrypted(`secure/users/${emailKey(email)}.bin`)

/* ---------- Sessions (cookie signé) ---------- */

const COOKIE = 'session'
const YEAR = 365 * 86_400

export function sign(data: Record<string, unknown>, ttlMs: number): string {
  const payload = Buffer.from(JSON.stringify({ ...data, exp: Date.now() + ttlMs })).toString('base64url')
  return `${payload}.${createHmac('sha256', key()).update(payload).digest('base64url')}`
}

export function unsign(token: string | null | undefined): Record<string, any> | null {
  const [payload, sig] = (token || '').split('.')
  if (!payload || !sig) return null
  const expected = createHmac('sha256', key()).update(payload).digest('base64url')
  if (sig.length !== expected.length || !timingSafeEqual(Buffer.from(sig), Buffer.from(expected))) return null
  try {
    const data = JSON.parse(Buffer.from(payload, 'base64url').toString())
    return data.exp > Date.now() ? data : null
  } catch {
    return null
  }
}

export function sessionCookie(user: User): string {
  const token = sign({ uid: user.id, email: user.email, k: 'session' }, YEAR * 1000)
  return `${COOKIE}=${token}; Path=/; Max-Age=${YEAR}; HttpOnly; Secure; SameSite=Lax`
}

export const clearCookie = () => `${COOKIE}=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax`

export function sessionOf(request: Request): { uid: string; email: string; iat: number } | null {
  const raw = request.headers.get('cookie') || ''
  const m = raw.match(/(?:^|;\s*)session=([^;]+)/)
  const data = unsign(m?.[1])
  return data?.k === 'session' && typeof data.uid === 'string'
    ? { uid: data.uid, email: data.email, iat: Number(data.exp) - YEAR * 1000 }
    : null
}

/* ---------- Comptes suspendus et sessions fermées (console Morjex) ----------
   Les sessions sont des cookies signés (sans base) : pour fermer celles d'un compte, on retient
   « sessions ouvertes avant telle date refusées ». État gardé 60 s en mémoire pour limiter les lectures. */

export interface AccessState {
  suspended: Record<string, { at: number; email: string }>
  revokedBefore: Record<string, number>
}
const ACCESS_PATH = 'secure/morjex/access.bin'
let accessCache: { at: number; state: AccessState } | null = null

export async function loadAccess(fresh = false): Promise<AccessState> {
  if (!fresh && accessCache && Date.now() - accessCache.at < 60_000) return accessCache.state
  const state = (await readEncrypted<AccessState>(ACCESS_PATH)) ?? { suspended: {}, revokedBefore: {} }
  accessCache = { at: Date.now(), state }
  return state
}

export async function saveAccess(state: AccessState): Promise<void> {
  await writeEncrypted(ACCESS_PATH, state)
  accessCache = { at: Date.now(), state }
}

export async function sessionAllowed(s: { uid: string; iat: number }): Promise<boolean> {
  const a = await loadAccess()
  if (a.suspended[s.uid]) return false
  const before = a.revokedBefore[s.uid]
  return !before || s.iat >= before
}

/** Renvoie la session de la personne connectée, ou refuse la requête (compte suspendu ou session fermée compris). */
export async function requireSession(request: Request): Promise<{ uid: string; email: string; iat: number }> {
  const s = sessionOf(request)
  if (!s || !(await sessionAllowed(s))) throw new HttpError('Connecte-toi à ton compte.', 401)
  return s
}

/** Renvoie l'identifiant de la personne connectée, ou refuse la requête. */
export async function requireAuth(request: Request): Promise<string> {
  return (await requireSession(request)).uid
}

/* ---------- Stockage des connexions (chiffré dans Vercel Blob) ---------- */

export interface TokenSet {
  access_token: string
  refresh_token?: string
  expires_at?: number // ms
  refresh_expires_at?: number
  user_id?: string
  name?: string
  connected_at: number
}
export type Store = Partial<Record<Platform, TokenSet>>

const storePath = (uid: string) => `secure/connexions/${uid.replace(/[^\w-]/g, '')}.bin`

export async function loadStore(uid: string): Promise<Store> {
  return (await readEncrypted<Store>(storePath(uid))) ?? {}
}

export async function saveStore(uid: string, store: Store): Promise<void> {
  await writeEncrypted(storePath(uid), store)
}

/* ---------- Divers ---------- */

export function appUrl(request: Request): string {
  return (process.env.APP_URL || new URL(request.url).origin).replace(/\/$/, '')
}

export const redirectUri = (request: Request, p: Platform) => `${appUrl(request)}/api/callback/${p}`

/** Accepte uniquement les vidéos de CETTE personne dans notre stockage Vercel Blob. */
export function isOwnBlobUrl(url: unknown, uid: string): url is string {
  if (typeof url !== 'string') return false
  try {
    const u = new URL(url)
    return (
      u.protocol === 'https:' &&
      u.hostname.endsWith('.public.blob.vercel-storage.com') &&
      u.pathname.startsWith(`/videos/${uid}/`)
    )
  } catch {
    return false
  }
}

export async function readJson(res: Response): Promise<any> {
  const text = await res.text()
  try {
    return JSON.parse(text)
  } catch {
    return { raw: text.slice(0, 300) }
  }
}

/* ---------- E-mails (Resend) ---------- */

export async function sendMail(to: string, subject: string, html: string): Promise<void> {
  const key = process.env.RESEND_API_KEY
  if (!key) throw new HttpError('L’envoi d’e-mails n’est pas encore configuré. Réessaie plus tard.', 503)
  const res = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { authorization: `Bearer ${key}`, 'content-type': 'application/json' },
    body: JSON.stringify({ from: process.env.MAIL_FROM || 'crossloader <noreply@crossloader.online>', to, subject, html }),
  })
  if (!res.ok) {
    console.error('Resend', res.status, (await res.text()).slice(0, 300))
    throw new HttpError('L’e-mail n’a pas pu partir. Réessaie dans un moment.', 502)
  }
}
