import { createCipheriv, createDecipheriv, createHmac, randomBytes, createHash, timingSafeEqual } from 'node:crypto'
import { get, put } from '@vercel/blob'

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

/* ---------- Mot de passe de l'app ---------- */

export function passwordOk(given: string | null | undefined): boolean {
  const expected = process.env.APP_PASSWORD
  if (!expected || !given) return false
  const a = createHash('sha256').update(given).digest()
  const b = createHash('sha256').update(expected).digest()
  return timingSafeEqual(a, b)
}

export function requireAuth(request: Request) {
  if (!process.env.APP_PASSWORD) throw new HttpError('APP_PASSWORD n’est pas configuré sur Vercel.', 500)
  if (!passwordOk(request.headers.get('x-app-password'))) throw new HttpError('Mot de passe incorrect.', 401)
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

const STORE_PATH = 'secure/connexions.bin'

export async function loadStore(): Promise<Store> {
  const r = await get(STORE_PATH, { access: 'public', useCache: false }).catch(() => null)
  if (!r || r.statusCode !== 200) return {}
  const buf = Buffer.from(await new Response(r.stream).arrayBuffer())
  try {
    return JSON.parse(decrypt(buf)) as Store
  } catch {
    return {} // clé changée : il faut se reconnecter
  }
}

export async function saveStore(store: Store): Promise<void> {
  await put(STORE_PATH, encrypt(JSON.stringify(store)), {
    access: 'public',
    addRandomSuffix: false,
    allowOverwrite: true,
    contentType: 'application/octet-stream',
    cacheControlMaxAge: 60,
  })
}

/* ---------- Divers ---------- */

export function appUrl(request: Request): string {
  return (process.env.APP_URL || new URL(request.url).origin).replace(/\/$/, '')
}

export const redirectUri = (request: Request, p: Platform) => `${appUrl(request)}/api/callback/${p}`

/** Accepte uniquement les vidéos de notre propre stockage Vercel Blob. */
export function isOwnBlobUrl(url: unknown): url is string {
  if (typeof url !== 'string') return false
  try {
    const u = new URL(url)
    return u.protocol === 'https:' && u.hostname.endsWith('.public.blob.vercel-storage.com') && u.pathname.startsWith('/videos/')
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
