import * as link from '../_auth/link.js'
import * as login from '../_auth/login.js'
import * as logout from '../_auth/logout.js'
import * as signup from '../_auth/signup.js'
import * as forgot from '../_auth/forgot.js'
import * as reset from '../_auth/reset.js'
import * as email from '../_auth/email.js'
import { json } from '../_lib.js'

// Une seule fonction pour /api/auth/signup, /login, /logout, /link, /forgot et /reset (limite de l'offre Vercel gratuite).
const action = (request: Request) => new URL(request.url).pathname.split('/').pop()

export function POST(request: Request) {
  switch (action(request)) {
    case 'signup':
      return signup.POST(request)
    case 'login':
      return login.POST(request)
    case 'logout':
      return logout.POST()
    case 'link':
      return link.POST(request)
    case 'forgot':
      return forgot.POST(request)
    case 'reset':
      return reset.POST(request)
    case 'email':
      return email.POST(request)
    default:
      return json({ error: 'Introuvable.' }, 404)
  }
}

export function GET(request: Request) {
  return action(request) === 'link' ? link.GET(request) : json({ error: 'Introuvable.' }, 404)
}
