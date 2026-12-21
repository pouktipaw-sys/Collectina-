import { appUrl, findUser, json, normalizeEmail, safe, sendMail, sign } from '../_lib.js'

const HOUR_MS = 3_600_000

// Envoie un lien de réinitialisation (valable 1 h). Répond pareil que le compte existe ou non.
export function POST(request: Request) {
  return safe(async () => {
    const b = (await request.json()) as { email?: string }
    const email = normalizeEmail(b.email)
    const user = await findUser(email)
    if (user) {
      // h : empreinte du mot de passe actuel, pour que le lien ne serve qu'une fois.
      const t = sign({ k: 'reset', uid: user.id, email: user.email, h: user.hash.slice(0, 16) }, HOUR_MS)
      const url = `${appUrl(request)}/?reset=${t}`
      await sendMail(
        user.email,
        'Réinitialise ton mot de passe crossloader',
        `<p>Bonjour,</p>
<p>Pour choisir un nouveau mot de passe crossloader, clique sur ce lien (valable 1 heure) :</p>
<p><a href="${url}">Choisir un nouveau mot de passe</a></p>
<p>Si tu n’as rien demandé, ignore cet e-mail : ton mot de passe ne change pas.</p>`,
      )
    }
    return json({ ok: true })
  })
}
