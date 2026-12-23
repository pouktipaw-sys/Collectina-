import { DRIVERS } from './_platforms.js'
import { getToken } from './_session.js'
import { HttpError, isPlatform, json, requireAuth, safe } from './_lib.js'

// Suivi d'une publication en cours (Instagram prépare la vidéo, TikTok la traite).
export function GET(request: Request) {
  return safe(async () => {
    const uid = await requireAuth(request)
    const q = new URL(request.url).searchParams
    const p = q.get('platform')
    const id = q.get('id')
    if (!isPlatform(p) || !id || !/^[\w.~-]{1,200}$/.test(id)) throw new HttpError('Paramètres invalides.')
    return json(await DRIVERS[p].status(await getToken(uid, p), id))
  })
}
