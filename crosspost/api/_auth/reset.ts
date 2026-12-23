import { HttpError, findUser, hashPassword, json, safe, saveUser, sessionCookie, unsign } from '../_lib.js'

// Enregistre le nouveau mot de passe depuis le lien reçu par e-mail, puis connecte la personne.
export function POST(request: Request) {
  return safe(async () => {
    const b = (await request.json()) as { token?: string; password?: string }
    const data = unsign(b.token)
    if (!data || data.k !== 'reset') throw new HttpError('Lien invalide ou expiré : redemande un e-mail.', 401)
    const password = String(b.password ?? '')
    if (password.length < 8) throw new HttpError('Mot de passe : 8 caractères minimum.')
    const user = await findUser(data.email)
    if (!user || user.id !== data.uid || user.hash.slice(0, 16) !== data.h)
      throw new HttpError('Lien déjà utilisé ou expiré : redemande un e-mail.', 401)
    if (user.suspendedAt) throw new HttpError('Ce compte est suspendu.', 403)
    const updated = { ...user, ...hashPassword(password) }
    await saveUser(updated)
    const res = json({ email: user.email })
    res.headers.append('set-cookie', sessionCookie(updated))
    return res
  })
}
