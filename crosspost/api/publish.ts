import { publishOne, type PublishBody } from './_publish.js'
import { json, requireAuth, safe } from './_lib.js'

// Publie la vidéo sur UN réseau (l'app appelle cette route une fois par réseau, en parallèle).
export function POST(request: Request) {
  return safe(async () => {
    const uid = requireAuth(request)
    return json(await publishOne(uid, (await request.json()) as PublishBody))
  })
}
