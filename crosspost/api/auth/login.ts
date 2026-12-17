import { HttpError, checkPassword, findUser, json, normalizeEmail, safe, sessionCookie } from '../_lib.js'

// Connexion par e-mail et mot de passe.
export function POST(request: Request) {
  return safe(async () => {
    const b = (await request.json()) as { email?: string; password?: string }
    const email = normalizeEmail(b.email)
    const user = await findUser(email)
    if (!user || !checkPassword(user, String(b.password ?? ''))) throw new HttpError('E-mail ou mot de passe incorrect.', 401)
    const res = json({ email })
    res.headers.append('set-cookie', sessionCookie(user))
    return res
  })
}
