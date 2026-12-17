import { randomUUID } from 'node:crypto'
import { HttpError, findUser, hashPassword, json, normalizeEmail, safe, saveUser, sessionCookie } from '../_lib.js'

// Création de compte.
export function POST(request: Request) {
  return safe(async () => {
    const b = (await request.json()) as { email?: string; password?: string }
    const email = normalizeEmail(b.email)
    const password = String(b.password ?? '')
    if (password.length < 8) throw new HttpError('Mot de passe : 8 caractères minimum.')
    if (await findUser(email)) throw new HttpError('Un compte existe déjà avec cette adresse.', 409)
    const user = { id: randomUUID(), email, createdAt: Date.now(), ...hashPassword(password) }
    await saveUser(user)
    const res = json({ email })
    res.headers.append('set-cookie', sessionCookie(user))
    return res
  })
}
