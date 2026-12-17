import { handleCallback } from '../_callback.js'

export function GET(request: Request) {
  return handleCallback(request, 'instagram')
}
