import { handleCallback } from '../_callback.js'
import { isPlatform, json } from '../_lib.js'

// Retour des pages « Autoriser » : /api/callback/instagram, /youtube, /tiktok
export function GET(request: Request) {
  const p = new URL(request.url).pathname.split('/').pop()
  if (!isPlatform(p)) return json({ error: 'Réseau inconnu.' }, 404)
  return handleCallback(request, p)
}
