import { tiktokCreatorInfo } from './_platforms.js'
import { getToken } from './_session.js'
import { json, requireAuth, safe } from './_lib.js'

// Infos du compte TikTok (pseudo, visibilités possibles, durée max…) à afficher avant de publier.
export function GET(request: Request) {
  return safe(async () => {
    requireAuth(request)
    const info = await tiktokCreatorInfo(await getToken('tiktok'))
    return json({ ...info, audited: process.env.TIKTOK_AUDITED === 'true' })
  })
}
