import { HttpError, appUrl, findUser, json, requireSession, safe, sessionCookie, sign, unsign } from '../_lib.js'

const YEAR_MS = 365 * 86_400_000

// POST : crée un lien de connexion rapide (valable 1 an) pour ouvrir son compte sur un autre appareil.
export function POST(request: Request) {
  return safe(async () => {
    const s = await requireSession(request)
    const t = sign({ k: 'link', uid: s.uid, email: s.email }, YEAR_MS)
    return json({ url: `${appUrl(request)}/api/auth/link?t=${t}` })
  })
}

// GET : ouvre la session depuis le lien, puis renvoie vers l'app.
export function GET(request: Request) {
  return safe(async () => {
    const data = unsign(new URL(request.url).searchParams.get('t'))
    if (!data || data.k !== 'link') throw new HttpError('Lien de connexion invalide ou expiré.', 401)
    const user = await findUser(data.email)
    if (!user || user.id !== data.uid) throw new HttpError('Compte introuvable.', 404)
    if (user.suspendedAt) throw new HttpError('Ce compte est suspendu.', 403)
    return new Response(null, {
      status: 302,
      headers: { location: `${appUrl(request)}/`, 'set-cookie': sessionCookie(user) },
    })
  })
}
