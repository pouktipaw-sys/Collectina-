import { HttpError, checkPassword, deleteUser, findUser, json, normalizeEmail, requireAuth, safe, saveUser, sessionCookie, sessionOf } from '../_lib.js'

// Change l'adresse e-mail du compte (mot de passe demandé). Réseaux connectés et historique conservés.
export function POST(request: Request) {
  return safe(async () => {
    const uid = await requireAuth(request)
    const s = sessionOf(request)!
    const b = (await request.json()) as { email?: string; password?: string }
    const user = await findUser(s.email)
    if (!user || user.id !== uid) throw new HttpError('Compte introuvable.', 404)
    if (!checkPassword(user, String(b.password ?? ''))) throw new HttpError('Mot de passe incorrect.', 401)
    const email = normalizeEmail(b.email)
    if (email === user.email) return json({ email })
    if (await findUser(email)) throw new HttpError('Un compte existe déjà avec cette adresse.', 409)
    const updated = { ...user, email }
    await saveUser(updated)
    await deleteUser(user.email)
    const res = json({ email })
    res.headers.append('set-cookie', sessionCookie(updated))
    return res
  })
}
