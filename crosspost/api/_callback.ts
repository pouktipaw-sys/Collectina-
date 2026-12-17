import { DRIVERS } from './_platforms.js'
import { appUrl, loadStore, redirectUri, saveStore, verifyState, type Platform } from './_lib.js'

/** Retour de la page « Autoriser » : on garde la connexion (chiffrée) et on revient dans l'app. */
export async function handleCallback(request: Request, p: Platform): Promise<Response> {
  const url = new URL(request.url)
  const back = (q: Record<string, string>) =>
    Response.redirect(`${appUrl(request)}/?${new URLSearchParams({ tab: 'connexions', ...q })}`, 302)
  try {
    const err = url.searchParams.get('error_description') || url.searchParams.get('error')
    if (err) return back({ erreur: `${p} : ${err}` })
    const state = verifyState(url.searchParams.get('state'))
    if (state.p !== p) throw new Error('Lien de connexion invalide.')
    const code = url.searchParams.get('code')
    if (!code) throw new Error('Pas de code reçu.')
    const token = await DRIVERS[p].exchange(code, redirectUri(request, p))
    const store = await loadStore()
    store[p] = token
    await saveStore(store)
    return back({ ok: p })
  } catch (e) {
    console.error(e)
    return back({ erreur: (e as Error).message })
  }
}
