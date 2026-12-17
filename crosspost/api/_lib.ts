import { timingSafeEqual } from 'node:crypto'

export const UPLOAD_POST_API = 'https://api.upload-post.com/api'

export function json(data: unknown, status = 200): Response {
  return new Response(JSON.stringify(data), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' },
  })
}

/** Compare le mot de passe envoyé par l'app à APP_PASSWORD (comparaison à temps constant). */
export function passwordOk(given: string | null | undefined): boolean {
  const expected = process.env.APP_PASSWORD
  if (!expected || !given) return false
  const a = Buffer.from(given)
  const b = Buffer.from(expected)
  return a.length === b.length && timingSafeEqual(a, b)
}

export function checkAuth(request: Request): Response | null {
  if (!process.env.APP_PASSWORD) return json({ error: 'APP_PASSWORD n’est pas configuré sur Vercel.' }, 500)
  if (!passwordOk(request.headers.get('x-app-password'))) return json({ error: 'Mot de passe incorrect.' }, 401)
  return null
}

export function uploadPostKey(): string | null {
  return process.env.UPLOAD_POST_API_KEY || null
}

/** Accepte uniquement les vidéos stockées dans notre propre Blob Vercel. */
export function isOwnBlobUrl(url: unknown): url is string {
  if (typeof url !== 'string') return false
  try {
    const u = new URL(url)
    return u.protocol === 'https:' && u.hostname.endsWith('.public.blob.vercel-storage.com')
  } catch {
    return false
  }
}
