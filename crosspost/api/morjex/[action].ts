import { handleMorjex } from '../_morjex.js'

// Une seule fonction pour toute l'API Morjex (limite de fonctions de l'offre Vercel gratuite) :
// GET stats | visits | users | security, POST users/<id> (actions sur un compte), POST visit (compteur public).
// /api/morjex/users/<id> arrive ici par la réécriture de vercel.json (?id=<id>) ; on accepte les deux formes d'adresse.
function route(request: Request): [string, string | null] {
  const url = new URL(request.url)
  const m = url.pathname.match(/^\/api\/morjex\/users\/([\w-]{1,64})\/?$/)
  if (m) return ['users', m[1]!]
  return [url.pathname.split('/').filter(Boolean).pop() || '', url.searchParams.get('id')]
}

export const GET = (request: Request) => handleMorjex(request, ...route(request))
export const POST = (request: Request) => handleMorjex(request, ...route(request))
