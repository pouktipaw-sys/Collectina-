import { DRIVERS } from './_platforms.js'
import { HttpError, isPlatform, json, redirectUri, requireAuth, safe, signState } from './_lib.js'

// Renvoie le lien vers la page « Autoriser » du réseau.
export function POST(request: Request) {
  return safe(async () => {
    const uid = await requireAuth(request)
    const { platform } = (await request.json()) as { platform?: string }
    if (!isPlatform(platform)) throw new HttpError('Réseau inconnu.')
    const state = signState({ p: platform, uid })
    return json({ url: DRIVERS[platform].authorizeUrl(redirectUri(request, platform), state) })
  })
}
