import { DRIVERS } from './_platforms.js'
import { HttpError, loadStore, saveStore, type Platform, type TokenSet } from './_lib.js'

/** Récupère la connexion d'un réseau, prolongée si besoin. */
export async function getToken(uid: string, p: Platform): Promise<TokenSet> {
  const store = await loadStore(uid)
  const t = store[p]
  if (!t) throw new HttpError(`Connecte d’abord ton compte ${p} (onglet Connexions).`, 409)
  const fresh = await DRIVERS[p].refresh(t)
  if (fresh) {
    store[p] = fresh
    await saveStore(uid, store)
    return fresh
  }
  return t
}
