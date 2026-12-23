import { HttpError, readJson, type Platform, type TokenSet } from './_lib.js'

/* Chaque réseau : lien de connexion, échange du code, rafraîchissement, publication, suivi. */

export interface PublishInput {
  videoUrl: string
  size: number
  caption: string // TikTok / Instagram
  title: string // YouTube
  description: string // YouTube
  ytFormat?: 'short' | 'video' // YouTube
  coverUrl?: string // image de miniature (Instagram, YouTube)
  tiktokCoverMs?: number // TikTok : image de la vidéo prise à ce moment
  tiktok?: TikTokOptions
}

/** Réglages TikTok choisis par la créatrice (exigés par TikTok pour publier directement). */
export interface TikTokOptions {
  privacy: string
  allowComment: boolean
  allowDuet: boolean
  allowStitch: boolean
  commercial: boolean
  yourBrand: boolean
  brandedContent: boolean
}

export interface PublishResult {
  done: boolean
  success?: boolean
  url?: string
  message?: string
  pendingId?: string // à suivre avec status()
}

interface Driver {
  envKeys: string[]
  authorizeUrl(redirect: string, state: string): string
  exchange(code: string, redirect: string): Promise<TokenSet>
  refresh(t: TokenSet): Promise<TokenSet | null>
  publish(t: TokenSet, input: PublishInput): Promise<PublishResult>
  status(t: TokenSet, id: string): Promise<PublishResult>
  /** Retire l'autorisation chez le réseau (déconnexion), pour qu'il redemande l'accord la prochaine fois. */
  revoke?(t: TokenSet): Promise<void>
}

const env = (k: string) => {
  const v = process.env[k]
  if (!v) throw new HttpError(`${k} manque sur Vercel.`, 500)
  return v
}

const form = (o: Record<string, string>) => new URLSearchParams(o)

function fail(prefix: string, res: Response, data: any): never {
  const msg =
    data?.error?.message ||
    data?.error_description ||
    data?.error?.message ||
    (typeof data?.error === 'string' ? data.error : '') ||
    data?.message ||
    data?.raw ||
    `HTTP ${res.status}`
  const e = data?.error
  if (e && typeof e === 'object') console.error(prefix, JSON.stringify(e).slice(0, 600))
  const code = e?.code ? ` (code ${e.code}${e.error_subcode ? `/${e.error_subcode}` : ''})` : ''
  throw new HttpError(`${prefix} : ${msg}${code}`, 502)
}

/* ====================== Instagram ====================== */
/* « Connexion unifiée » de Meta (Facebook Login for Business + configuration).
   Pas de Page Facebook nécessaire. Le jeton (SUAT) n'expire pas sauf réglage contraire. */

const IG_GRAPH = 'https://graph.facebook.com/v23.0'

const instagram: Driver = {
  envKeys: ['META_APP_ID', 'META_APP_SECRET', 'META_CONFIG_ID'],
  authorizeUrl(redirect, state) {
    const q = form({
      client_id: env('META_APP_ID'),
      config_id: env('META_CONFIG_ID'),
      redirect_uri: redirect,
      response_type: 'code',
      override_default_response_type: 'true',
      state,
    })
    return `https://www.facebook.com/v23.0/dialog/oauth?${q}`
  },
  async exchange(code, redirect) {
    const res = await fetch(
      `${IG_GRAPH}/oauth/access_token?${form({
        client_id: env('META_APP_ID'),
        client_secret: env('META_APP_SECRET'),
        redirect_uri: redirect,
        code,
      })}`,
    )
    const data = await readJson(res)
    if (!res.ok || !data.access_token) fail('Instagram (code)', res, data)
    const t: TokenSet = {
      access_token: data.access_token,
      expires_at: data.expires_in ? Date.now() + data.expires_in * 1000 : undefined,
      connected_at: Date.now(),
    }
    const acc = await fetch(`${IG_GRAPH}/me/assigned_instagram_accounts?${form({ fields: 'id,username', access_token: t.access_token })}`)
    const accData = await readJson(acc)
    if (!acc.ok) fail('Instagram (compte)', acc, accData)
    let ig = accData.data?.[0]
    if (!ig?.id) {
      // Autre piste : compte Instagram relié à une Page Facebook.
      const pages = await readJson(
        await fetch(`${IG_GRAPH}/me/accounts?${form({ fields: 'instagram_business_account{id,username}', access_token: t.access_token })}`),
      )
      ig = pages.data?.map((p: any) => p.instagram_business_account).find((a: any) => a?.id)
      if (!ig) console.error('Instagram : aucun compte', JSON.stringify({ assigned: accData, pages }).slice(0, 800))
    }
    if (!ig?.id) throw new HttpError('Aucun compte Instagram partagé avec l’app : reconnecte-toi et coche ton compte Instagram.', 400)
    t.user_id = String(ig.id)
    t.name = ig.username ? `@${ig.username}` : undefined
    return t
  },
  async refresh() {
    return null // jeton système : pas de rafraîchissement
  },
  async publish(t, input) {
    const res = await fetch(`${IG_GRAPH}/${t.user_id}/media`, {
      method: 'POST',
      body: form({
        media_type: 'REELS',
        video_url: input.videoUrl,
        caption: input.caption,
        share_to_feed: 'true',
        ...(input.coverUrl ? { cover_url: input.coverUrl } : {}),
        access_token: t.access_token,
      }),
    })
    const data = await readJson(res)
    if (!res.ok || !data.id) fail('Instagram', res, data)
    // Instagram prépare la vidéo (souvent 30 s à 2 min) : on suit avec status().
    return { done: false, pendingId: data.id }
  },
  async status(t, containerId) {
    const res = await fetch(`${IG_GRAPH}/${containerId}?fields=status_code,status&access_token=${t.access_token}`)
    const data = await readJson(res)
    if (!res.ok) fail('Instagram', res, data)
    if (data.status_code === 'IN_PROGRESS') return { done: false, pendingId: containerId }
    if (data.status_code === 'ERROR' || data.status_code === 'EXPIRED')
      return { done: true, success: false, message: `Instagram a refusé la vidéo (${data.status || data.status_code}).` }
    if (data.status_code === 'PUBLISHED') return { done: true, success: true }
    // FINISHED : on publie
    const pub = await fetch(`${IG_GRAPH}/${t.user_id}/media_publish`, {
      method: 'POST',
      body: form({ creation_id: containerId, access_token: t.access_token }),
    })
    const pdata = await readJson(pub)
    if (!pub.ok || !pdata.id) fail('Instagram (publication)', pub, pdata)
    const link = await readJson(await fetch(`${IG_GRAPH}/${pdata.id}?fields=permalink&access_token=${t.access_token}`))
    return { done: true, success: true, url: link.permalink }
  },
}

/* ====================== YouTube ====================== */

/** Pose la miniature ; renvoie un message si YouTube la refuse (la vidéo reste publiée). */
async function setYoutubeThumb(t: TokenSet, videoId: string, coverUrl: string): Promise<string | null> {
  try {
    const img = await fetch(coverUrl)
    if (!img.ok) return 'Miniature introuvable : la vidéo est publiée sans.'
    const res = await fetch(`https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=${videoId}`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${t.access_token}`, 'Content-Type': img.headers.get('content-type') || 'image/jpeg' },
      body: Buffer.from(await img.arrayBuffer()),
    })
    if (res.ok) return null
    const data = await readJson(res)
    const why = data?.error?.message || `HTTP ${res.status}`
    return `Miniature refusée par YouTube (${why}). Pour les miniatures perso, ta chaîne doit être validée par téléphone : youtube.com/verify.`
  } catch {
    return 'Miniature non envoyée : la vidéo est publiée sans.'
  }
}

const youtube: Driver = {
  envKeys: ['GOOGLE_CLIENT_ID', 'GOOGLE_CLIENT_SECRET'],
  authorizeUrl(redirect, state) {
    const q = form({
      client_id: env('GOOGLE_CLIENT_ID'),
      redirect_uri: redirect,
      response_type: 'code',
      scope: 'https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly',
      access_type: 'offline',
      prompt: 'select_account consent',
      include_granted_scopes: 'true',
      state,
    })
    return `https://accounts.google.com/o/oauth2/v2/auth?${q}`
  },
  async revoke(t) {
    const token = t.refresh_token || t.access_token
    await fetch(`https://oauth2.googleapis.com/revoke?${form({ token })}`, { method: 'POST' })
  },
  async exchange(code, redirect) {
    const res = await fetch('https://oauth2.googleapis.com/token', {
      method: 'POST',
      body: form({
        code,
        client_id: env('GOOGLE_CLIENT_ID'),
        client_secret: env('GOOGLE_CLIENT_SECRET'),
        redirect_uri: redirect,
        grant_type: 'authorization_code',
      }),
    })
    const data = await readJson(res)
    if (!res.ok) fail('YouTube (code)', res, data)
    const t: TokenSet = {
      access_token: data.access_token,
      refresh_token: data.refresh_token,
      expires_at: Date.now() + data.expires_in * 1000,
      connected_at: Date.now(),
    }
    const ch = await readJson(
      await fetch('https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true', {
        headers: { Authorization: `Bearer ${t.access_token}` },
      }),
    )
    t.name = ch.items?.[0]?.snippet?.title
    t.user_id = ch.items?.[0]?.id
    return t
  },
  async refresh(t) {
    if (t.expires_at && t.expires_at - Date.now() > 5 * 60_000) return null
    if (!t.refresh_token) throw new HttpError('YouTube : reconnecte ton compte.', 401)
    const res = await fetch('https://oauth2.googleapis.com/token', {
      method: 'POST',
      body: form({
        client_id: env('GOOGLE_CLIENT_ID'),
        client_secret: env('GOOGLE_CLIENT_SECRET'),
        refresh_token: t.refresh_token,
        grant_type: 'refresh_token',
      }),
    })
    const data = await readJson(res)
    if (!res.ok) throw new HttpError('YouTube : la connexion a expiré, reconnecte ton compte.', 401)
    return { ...t, access_token: data.access_token, expires_at: Date.now() + data.expires_in * 1000 }
  },
  async publish(t, input) {
    const init = await fetch('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status', {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${t.access_token}`,
        'Content-Type': 'application/json; charset=UTF-8',
        'X-Upload-Content-Length': String(input.size),
        'X-Upload-Content-Type': 'video/*',
      },
      body: JSON.stringify({
        snippet: { title: input.title.slice(0, 100), description: input.description.slice(0, 5000), categoryId: '22' },
        status: { privacyStatus: 'public', selfDeclaredMadeForKids: false },
      }),
    })
    if (!init.ok) fail('YouTube', init, await readJson(init))
    const location = init.headers.get('location')
    if (!location) throw new HttpError('YouTube : pas d’adresse d’envoi.', 502)

    const video = await fetch(input.videoUrl)
    if (!video.ok || !video.body) throw new HttpError('Vidéo introuvable dans le stockage.', 502)
    const up = await fetch(location, {
      method: 'PUT',
      headers: { 'Content-Type': 'video/*', 'Content-Length': String(input.size) },
      body: video.body,
      // @ts-expect-error : option Node nécessaire pour envoyer un flux
      duplex: 'half',
    })
    const data = await readJson(up)
    if (!up.ok || !data.id) fail('YouTube (envoi)', up, data)
    const locked = data.status?.privacyStatus && data.status.privacyStatus !== 'public'
    const notes: string[] = []
    if (locked)
      notes.push('Mise en ligne en PRIVÉ par YouTube (app pas encore vérifiée par Google) : passe-la en public dans YouTube Studio.')
    if (input.coverUrl) {
      const thumbNote = await setYoutubeThumb(t, data.id, input.coverUrl)
      if (thumbNote) notes.push(thumbNote)
    }
    return {
      done: true,
      success: true,
      url: input.ytFormat === 'video' ? `https://youtube.com/watch?v=${data.id}` : `https://youtube.com/shorts/${data.id}`,
      message: notes.length ? notes.join(' ') : undefined,
    }
  },
  async status() {
    return { done: true, success: true }
  },
}

/* ====================== TikTok ====================== */

const TT = 'https://open.tiktokapis.com/v2'
const MB = 1024 * 1024

const tiktok: Driver = {
  envKeys: ['TIKTOK_CLIENT_KEY', 'TIKTOK_CLIENT_SECRET'],
  authorizeUrl(redirect, state) {
    const q = form({
      client_key: env('TIKTOK_CLIENT_KEY'),
      scope: 'user.info.basic,video.publish',
      response_type: 'code',
      redirect_uri: redirect,
      state,
      // toujours afficher la page d'autorisation (et « Changer de compte »), même si une session TikTok est ouverte
      disable_auto_auth: '1',
    })
    return `https://www.tiktok.com/v2/auth/authorize/?${q}`
  },
  async revoke(t) {
    await fetch(`${TT}/oauth/revoke/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: form({ client_key: env('TIKTOK_CLIENT_KEY'), client_secret: env('TIKTOK_CLIENT_SECRET'), token: t.access_token }),
    })
  },
  async exchange(code, redirect) {
    const res = await fetch(`${TT}/oauth/token/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: form({
        client_key: env('TIKTOK_CLIENT_KEY'),
        client_secret: env('TIKTOK_CLIENT_SECRET'),
        code,
        grant_type: 'authorization_code',
        redirect_uri: redirect,
      }),
    })
    const data = await readJson(res)
    if (!res.ok || !data.access_token) fail('TikTok (code)', res, data)
    const t: TokenSet = {
      access_token: data.access_token,
      refresh_token: data.refresh_token,
      expires_at: Date.now() + data.expires_in * 1000,
      refresh_expires_at: Date.now() + data.refresh_expires_in * 1000,
      user_id: data.open_id,
      connected_at: Date.now(),
    }
    const me = await readJson(
      await fetch(`${TT}/user/info/?fields=display_name`, { headers: { Authorization: `Bearer ${t.access_token}` } }),
    )
    t.name = me.data?.user?.display_name
    return t
  },
  async refresh(t) {
    if (t.expires_at && t.expires_at - Date.now() > 5 * 60_000) return null
    if (!t.refresh_token) throw new HttpError('TikTok : reconnecte ton compte.', 401)
    const res = await fetch(`${TT}/oauth/token/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: form({
        client_key: env('TIKTOK_CLIENT_KEY'),
        client_secret: env('TIKTOK_CLIENT_SECRET'),
        grant_type: 'refresh_token',
        refresh_token: t.refresh_token,
      }),
    })
    const data = await readJson(res)
    if (!res.ok || !data.access_token) throw new HttpError('TikTok : la connexion a expiré, reconnecte ton compte.', 401)
    return {
      ...t,
      access_token: data.access_token,
      refresh_token: data.refresh_token ?? t.refresh_token,
      expires_at: Date.now() + data.expires_in * 1000,
      refresh_expires_at: data.refresh_expires_in ? Date.now() + data.refresh_expires_in * 1000 : t.refresh_expires_at,
    }
  },
  async publish(t, input) {
    const auth = { Authorization: `Bearer ${t.access_token}`, 'Content-Type': 'application/json; charset=UTF-8' }
    const o = input.tiktok
    if (!o?.privacy) throw new HttpError('TikTok : choisis qui peut voir la vidéo.')
    // TikTok demande de relire les infos du compte juste avant chaque publication.
    const info = await tiktokCreatorInfo(t)
    if (!info.privacy_level_options.includes(o.privacy)) throw new HttpError('TikTok : visibilité non disponible pour ce compte.')
    if (process.env.TIKTOK_AUDITED !== 'true' && o.privacy !== 'SELF_ONLY')
      throw new HttpError('TikTok : tant que l’app n’est pas vérifiée, seule la visibilité « Moi uniquement » est possible.')
    if (o.commercial && !o.yourBrand && !o.brandedContent)
      throw new HttpError('TikTok : précise s’il s’agit de ta marque ou d’un contenu sponsorisé.')
    if (o.commercial && o.brandedContent && o.privacy === 'SELF_ONLY')
      throw new HttpError('TikTok : un contenu sponsorisé ne peut pas être privé.')
    const privacy = o.privacy

    // Découpage : une seule partie jusqu'à 64 Mo, sinon des parties de 10 Mo (la dernière prend le reste).
    const chunk = input.size <= 64 * MB ? input.size : 10 * MB
    const count = Math.max(1, Math.floor(input.size / chunk))

    const initRes = await fetch(`${TT}/post/publish/video/init/`, {
      method: 'POST',
      headers: auth,
      body: JSON.stringify({
        post_info: {
          title: input.caption.slice(0, 2200),
          privacy_level: privacy,
          disable_duet: info.duet_disabled || !o.allowDuet,
          disable_comment: info.comment_disabled || !o.allowComment,
          disable_stitch: info.stitch_disabled || !o.allowStitch,
          brand_content_toggle: o.commercial && o.brandedContent,
          brand_organic_toggle: o.commercial && o.yourBrand,
          ...(input.tiktokCoverMs != null ? { video_cover_timestamp_ms: Math.max(0, Math.round(input.tiktokCoverMs)) } : {}),
        },
        source_info: { source: 'FILE_UPLOAD', video_size: input.size, chunk_size: chunk, total_chunk_count: count },
      }),
    })
    const init = await readJson(initRes)
    if (init.error?.code === 'unaudited_client_can_only_post_to_private_accounts')
      throw new HttpError('TikTok : tant que l’app n’est pas vérifiée, ton compte TikTok doit être en mode privé.', 403)
    if (!initRes.ok || init.error?.code !== 'ok') fail('TikTok', initRes, init)
    const { publish_id, upload_url } = init.data

    for (let i = 0; i < count; i++) {
      const start = i * chunk
      const end = i === count - 1 ? input.size - 1 : start + chunk - 1
      const part = await fetch(input.videoUrl, { headers: { Range: `bytes=${start}-${end}` } })
      if (!part.ok) throw new HttpError('Vidéo introuvable dans le stockage.', 502)
      const bytes = new Uint8Array(await part.arrayBuffer())
      const up = await fetch(upload_url, {
        method: 'PUT',
        headers: {
          'Content-Type': 'video/mp4',
          'Content-Length': String(bytes.length),
          'Content-Range': `bytes ${start}-${end}/${input.size}`,
        },
        body: bytes,
      })
      if (!up.ok) fail('TikTok (envoi)', up, await readJson(up))
    }
    return {
      done: false,
      pendingId: publish_id,
      message: 'Envoyée à TikTok : la vidéo peut mettre quelques minutes à apparaître sur ton profil.',
    }
  },
  async status(t, publishId) {
    const res = await fetch(`${TT}/post/publish/status/fetch/`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${t.access_token}`, 'Content-Type': 'application/json; charset=UTF-8' },
      body: JSON.stringify({ publish_id: publishId }),
    })
    const data = await readJson(res)
    if (!res.ok || data.error?.code !== 'ok') fail('TikTok', res, data)
    const s = data.data?.status
    const privateNote =
      process.env.TIKTOK_AUDITED === 'true'
        ? 'Publiée ! Elle peut mettre quelques minutes à apparaître sur ton profil.'
        : 'Publiée en « Moi uniquement » (app pas encore vérifiée par TikTok).'
    if (s === 'PUBLISH_COMPLETE') return { done: true, success: true, message: privateNote }
    if (s === 'SEND_TO_USER_INBOX') return { done: true, success: true, message: 'Envoyée dans tes brouillons TikTok.' }
    if (s === 'FAILED') return { done: true, success: false, message: `TikTok : ${data.data?.fail_reason || 'échec'}` }
    return { done: false, pendingId: publishId }
  },
}

export interface CreatorInfo {
  creator_nickname: string
  creator_username: string
  creator_avatar_url: string
  privacy_level_options: string[]
  comment_disabled: boolean
  duet_disabled: boolean
  stitch_disabled: boolean
  max_video_post_duration_sec: number
}

export async function tiktokCreatorInfo(t: TokenSet): Promise<CreatorInfo> {
  const res = await fetch(`${TT}/post/publish/creator_info/query/`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${t.access_token}`, 'Content-Type': 'application/json; charset=UTF-8' },
  })
  const data = await readJson(res)
  if (data.error?.code === 'spam_risk_too_many_posts') throw new HttpError('TikTok : limite de publications du jour atteinte, réessaie demain.', 429)
  if (data.error?.code === 'spam_risk_user_banned_from_posting') throw new HttpError('TikTok : ce compte ne peut pas publier pour le moment.', 403)
  if (!res.ok || data.error?.code !== 'ok') fail('TikTok', res, data)
  return { privacy_level_options: [], ...data.data }
}

export const DRIVERS: Record<Platform, Driver> = { instagram, youtube, tiktok }
