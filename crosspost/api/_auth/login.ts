import { HttpError, checkPassword, findUser, json, normalizeEmail, safe, saveUser, sessionCookie } from '../_lib.js'
import { clientIp, loginBlocked, maskEmail, recordEvent } from '../_morjex.js'

// Connexion par e-mail et mot de passe.
export function POST(request: Request) {
  return safe(async () => {
    const ip = clientIp(request)
    if (loginBlocked(ip)) {
      recordEvent('login_rate_limited', ip)
      throw new HttpError('Trop de tentatives, réessaie dans quelques minutes.', 429)
    }
    const b = (await request.json()) as { email?: string; password?: string }
    const email = normalizeEmail(b.email)
    const user = await findUser(email)
    if (!user || !checkPassword(user, String(b.password ?? ''))) {
      recordEvent('login_failed', ip, maskEmail(email))
      throw new HttpError('E-mail ou mot de passe incorrect.', 401)
    }
    // Vérifié après le mot de passe : un tiers ne peut pas savoir si un compte est suspendu.
    if (user.suspendedAt) {
      recordEvent('login_suspended', ip, maskEmail(email))
      throw new HttpError('Ce compte est suspendu.', 403)
    }
    await saveUser({ ...user, lastLoginAt: Date.now() }).catch((e) => console.error('lastLoginAt', e))
    const res = json({ email })
    res.headers.append('set-cookie', sessionCookie(user))
    return res
  })
}
