import { clearCookie, json } from '../_lib.js'

export function POST() {
  const res = json({ ok: true })
  res.headers.append('set-cookie', clearCookie())
  return res
}
