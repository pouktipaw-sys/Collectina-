import { DRIVERS } from './_platforms.js'
import { HttpError, PLATFORMS, isAdmin, siteStats, sessionOf, isPlatform, json, loadStore, redirectUri, requireAuth, safe, saveStore } from './_lib.js'

// État des connexions + ce qui manque dans les réglages Vercel.
export function GET(request: Request) {
  return safe(async () => {
    const uid = requireAuth(request)
    const store = await loadStore(uid)
    const out: Record<string, unknown> = {}
    for (const p of PLATFORMS) {
      const t = store[p]
      out[p] = {
        missing: DRIVERS[p].envKeys.filter((k) => !process.env[k]),
        connected: Boolean(t),
        name: t?.name ?? null,
        expiresAt: t?.refresh_token ? (t.refresh_expires_at ?? null) : (t?.expires_at ?? null),
        redirectUri: redirectUri(request, p),
      }
    }
    return json({
      platforms: out,
      server: {
        blob: Boolean(process.env.BLOB_READ_WRITE_TOKEN),
        tokenSecret: Boolean(process.env.TOKEN_SECRET),
        tiktokAudited: process.env.TIKTOK_AUDITED === 'true',
      },
      email: sessionOf(request)?.email ?? null,
      uid,
      stats: isAdmin(sessionOf(request)?.email) ? await siteStats().catch(() => undefined) : undefined,
    })
  })
}

// Déconnecter un réseau.
export function DELETE(request: Request) {
  return safe(async () => {
    const uid = requireAuth(request)
    const p = new URL(request.url).searchParams.get('platform')
    if (!isPlatform(p)) throw new HttpError('Réseau inconnu.')
    const store = await loadStore(uid)
    const t = store[p]
    // on retire aussi l'accès chez le réseau ; si ça échoue, on déconnecte quand même
    if (t && DRIVERS[p].revoke) await DRIVERS[p].revoke!(t).catch((e) => console.error('revoke', p, e))
    delete store[p]
    await saveStore(uid, store)
    return json({ ok: true })
  })
}
