import { useEffect, useRef, useState } from 'react'
import * as api from './api'
import {
  INFO,
  IG_MAX_TAGS,
  PLATFORMS,
  YT_TITLE_MAX,
  autofill,
  countTags,
  loadHistory,
  makeThumb,
  coverFor,
  coverUrls,
  toCoverJpeg,
  shortsWarning,
  setYtFormat,
  newPost,
  problems,
  removeFromHistory,
  saveToHistory,
  setHistoryUser,
  type NetState,
  type NetStatus,
  type TikTokOptions,
  newTikTokOptions,
  type Platform,
  type Post,
} from './model'

type View = 'edit' | 'history' | 'connexions'
type Step = 1 | 2 | 3 | 4

const STATUS_LABEL: Record<NetStatus, string> = {
  brouillon: 'Brouillon',
  validé: 'Validé',
  envoi: 'En cours…',
  publié: 'Publié ✅',
  erreur: 'Erreur ❌',
}

export default function App() {
  const [authed, setAuthed] = useState<boolean | null>(null)
  const [conns, setConns] = useState<api.Connections | null>(null)
  const params = new URLSearchParams(location.search)
  const [view, setView] = useState<View>(params.get('tab') === 'connexions' ? 'connexions' : 'edit')
  const [post, setPost] = useState<Post>(newPost)
  const [step, setStep] = useState<Step>(1)
  const [history, setHistory] = useState<Post[]>([])
  const [flash] = useState(() => ({ ok: params.get('ok'), erreur: params.get('erreur') }))

  const reload = () => api.connections().then(setConns)

  const enter = (c: api.Connections) => {
    setHistoryUser(c.uid)
    setHistory(loadHistory())
    setConns(c)
    setAuthed(true)
  }

  useEffect(() => {
    if (params.has('tab')) history_replace()
    api
      .connections()
      .then(enter)
      .catch(() => setAuthed(false))
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const persist = (p: Post) => {
    setPost(p)
    if (p.fileName || p.videoUrl) setHistory(saveToHistory(p))
  }

  const open = (p: Post) => {
    setPost(p)
    setStep(p.validated ? 4 : 1)
    setView('edit')
  }

  if (authed === null) return <div className="app"><p className="muted center-text">Chargement…</p></div>
  if (!authed) return <Auth onOk={enter} />

  const notConnected = conns ? PLATFORMS.filter((p) => !conns.platforms[p].connected) : []

  return (
    <div className="app">
      <header className="top">
        <Logo />
        <nav>
          <button className={view === 'edit' ? 'tab on' : 'tab'} onClick={() => setView('edit')}>
            Publier
          </button>
          <button className={view === 'history' ? 'tab on' : 'tab'} onClick={() => setView('history')}>
            Historique
          </button>
          <button className={view === 'connexions' ? 'tab on' : 'tab'} onClick={() => setView('connexions')}>
            Comptes{notConnected.length ? ' ⚠️' : ''}
          </button>
        </nav>
      </header>

      {view === 'connexions' ? (
        <Connexions
          conns={conns}
          reload={reload}
          flash={flash}
          onLogout={async () => {
            await api.logout()
            setAuthed(false)
            setConns(null)
            setPost(newPost())
          }}
        />
      ) : view === 'history' ? (
        <History
          list={history}
          onOpen={open}
          onDelete={(id) => setHistory(removeFromHistory(id))}
          onNew={() => {
            setPost(newPost())
            setStep(1)
            setView('edit')
          }}
        />
      ) : (
        <>
          {notConnected.length > 0 && (
            <div className="card warn">
              Pas encore connecté : {notConnected.map((p) => INFO[p].name).join(', ')}.{' '}
              <button className="link" onClick={() => setView('connexions')}>
                Connecter mes comptes →
              </button>
            </div>
          )}
          <Editor
            post={post}
            step={step}
            setStep={setStep}
            update={persist}
            conns={conns}
            onNew={() => {
              setPost(newPost())
              setStep(1)
            }}
          />
        </>
      )}
      <Legal />
    </div>
  )
}

function history_replace() {
  window.history.replaceState(null, '', location.pathname)
}

/* ---------------- Compte ---------------- */

function Logo({ big = false }: { big?: boolean }) {
  return (
    <h1 className={big ? 'logo big' : 'logo'}>
      <img className="logo-mark" src="/logo-192.png" alt="" />crossloader
    </h1>
  )
}

const EN = typeof navigator !== 'undefined' && !navigator.language.toLowerCase().startsWith('fr')
const t = (fr: string, en: string) => (EN ? en : fr)

function Auth({ onOk }: { onOk: (c: api.Connections) => void }) {
  const resetToken = new URLSearchParams(location.search).get('reset')
  const [mode, setMode] = useState<'login' | 'signup' | 'forgot' | 'reset'>(resetToken ? 'reset' : 'signup')
  const [email, setEmail] = useState('')
  const [pw, setPw] = useState('')
  const [err, setErr] = useState('')
  const [info, setInfo] = useState('')
  const [busy, setBusy] = useState(false)
  const go = (m: typeof mode) => {
    setMode(m)
    setErr('')
    setInfo('')
  }
  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    setBusy(true)
    setErr('')
    setInfo('')
    try {
      if (mode === 'forgot') {
        await api.forgot(email)
        setInfo(t('Si un compte existe avec cette adresse, un e-mail vient de partir. Regarde aussi dans les spams.', 'If an account exists for this address, an e-mail is on its way. Check your spam folder too.'))
        return
      }
      if (mode === 'reset') {
        await api.resetPassword(resetToken ?? '', pw)
        history_replace()
      } else await (mode === 'signup' ? api.signup(email, pw) : api.login(email, pw))
      onOk(await api.connections())
    } catch (x) {
      setErr((x as Error).message)
    } finally {
      setBusy(false)
    }
  }
  const label =
    mode === 'signup'
      ? t('Créer mon compte', 'Create my account')
      : mode === 'login'
        ? t('Se connecter', 'Log in')
        : mode === 'forgot'
          ? t('Envoyer le lien', 'Send the link')
          : t('Enregistrer le mot de passe', 'Save the password')
  return (
    <div className="app login">
      <Logo big />
      <p className="tagline">{t('Publie ta vidéo sur TikTok, Instagram et YouTube Shorts en un seul clic.', 'Publish your video to TikTok, Instagram Reels and YouTube Shorts in one click.')}</p>
      <div className="platforms-row">
        {PLATFORMS.map((p) => (
          <span key={p} className="chip">
            <NetBadge p={p} /> {INFO[p].name}
          </span>
        ))}
      </div>
      <form className="card" onSubmit={submit}>
        {mode === 'signup' || mode === 'login' ? (
          <div className="seg">
            <button type="button" className={mode === 'signup' ? 'on' : ''} onClick={() => go('signup')}>
              {t('Créer un compte', 'Sign up')}
            </button>
            <button type="button" className={mode === 'login' ? 'on' : ''} onClick={() => go('login')}>
              {t('Se connecter', 'Log in')}
            </button>
          </div>
        ) : (
          <h2>{mode === 'forgot' ? t('Mot de passe oublié', 'Forgot password') : t('Nouveau mot de passe', 'New password')}</h2>
        )}
        {mode === 'forgot' && <p className="hint">{t('Indique ton e-mail : on t’envoie un lien pour choisir un nouveau mot de passe.', 'Enter your e-mail: we will send you a link to choose a new password.')}</p>}
        {mode !== 'reset' && (
          <>
            <label>{t('E-mail', 'E-mail')}</label>
            <input type="email" autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} />
          </>
        )}
        {mode !== 'forgot' && (
          <>
            <label>{mode === 'reset' ? t('Nouveau mot de passe', 'New password') : t('Mot de passe', 'Password')}</label>
            <input
              type="password"
              autoComplete={mode === 'login' ? 'current-password' : 'new-password'}
              value={pw}
              onChange={(e) => setPw(e.target.value)}
            />
          </>
        )}
        {(mode === 'signup' || mode === 'reset') && (
          <p className="hint">{t('8 caractères minimum. Tu restes connecté·e sur cet appareil.', 'At least 8 characters. You stay logged in on this device.')}</p>
        )}
        {err && <p className="error">{err}</p>}
        {info && <p className="ok-text">{info}</p>}
        <button
          className="btn primary"
          disabled={busy || (mode !== 'reset' && !email) || (mode !== 'forgot' && !pw)}
        >
          {busy ? '…' : label}
        </button>
        {mode === 'login' && (
          <button type="button" className="link" onClick={() => go('forgot')}>
            {t('Mot de passe oublié ?', 'Forgot password?')}
          </button>
        )}
        {(mode === 'forgot' || mode === 'reset') && (
          <button
            type="button"
            className="link"
            onClick={() => {
              if (mode === 'reset') history_replace()
              go('login')
            }}
          >
            {t('← Retour à la connexion', '← Back to log in')}
          </button>
        )}
      </form>
      <div className="card how">
        <h2>{t('Comment ça marche', 'How it works')}</h2>
        <ol>
          <li>{t('Crée ton compte avec ton e-mail.', 'Create an account with your e-mail address.')}</li>
          <li>{t('Connecte tes comptes avec les pages de connexion officielles de TikTok, Instagram et YouTube.', 'Connect your accounts with the official TikTok, Instagram and YouTube log-in pages.')}</li>
          <li>{t('Envoie une vidéo, écris une légende par réseau, choisis la confidentialité et la miniature.', 'Upload one video, write a caption for each network, choose the privacy settings and a cover.')}</li>
          <li>{t('Vérifie et confirme : crossloader publie sur chaque réseau via leurs API officielles.', 'Review and confirm: crossloader posts the video to each network through their official APIs.')}</li>
        </ol>
        <p className="hint">{t('Rien n’est publié sans ta confirmation. Tu peux déconnecter un compte à tout moment.', 'Nothing is ever posted without your explicit confirmation. You can disconnect any account at any time.')}</p>
      </div>
      <div className="card how">
        <h2>{t('Publie tes vidéos courtes partout sans les renvoyer', 'Cross-post short videos without re-uploading')}</h2>
        <ul>
          <li><b>TikTok</b> : {t('légende, confidentialité, commentaires, duo, collage, contenu commercial.', 'caption, privacy level, comments, duet and stitch settings, commercial content disclosure.')}</li>
          <li><b>Instagram Reels</b> : {t('légende, hashtags et miniature.', 'caption, hashtags and cover image.')}</li>
          <li><b>YouTube Shorts</b> : {t('titre, description, Short ou vidéo classique, miniature.', 'title, description, Short or regular video, thumbnail.')}</li>
        </ul>
      </div>
      <div className="card how faq">
        <h2>{t('Questions fréquentes', 'Frequently asked questions')}</h2>
        {FAQ.map(([qfr, afr, qen, aen]) => (
          <div key={qen}>
            <h3>{t(qfr, qen)}</h3>
            <p>{t(afr, aen)}</p>
          </div>
        ))}
      </div>
      <Legal />
    </div>
  )
}

const FAQ: [string, string, string, string][] = [
  ['C’est quoi crossloader ?', 'Une app web qui publie la même vidéo courte sur TikTok, Instagram Reels et YouTube Shorts en une seule fois, au lieu de l’envoyer trois fois.',
   'What is crossloader?', 'crossloader is a web app that lets creators publish the same short video to TikTok, Instagram Reels and YouTube Shorts in one step, instead of uploading it three times.'],
  ['crossloader utilise les API officielles ?', 'Oui. Tes comptes se connectent par les pages officielles de TikTok, Instagram (Meta) et YouTube (Google), et les vidéos passent par leurs API officielles. crossloader ne te demande jamais tes mots de passe.',
   'Does crossloader use the official APIs?', 'Yes. Accounts are connected through the official TikTok, Instagram (Meta) and YouTube (Google) log-in pages, and videos are posted through their official APIs. crossloader never asks for your social media passwords.'],
  ['Je peux écrire une légende différente par réseau ?', 'Oui. Tu écris une légende principale et tes hashtags, puis tu ajustes la légende, le titre et les réglages pour TikTok, Instagram et YouTube avant de publier.',
   'Can I write a different caption for each network?', 'Yes. You write one main caption and hashtags, then adjust the caption, title and settings for TikTok, Instagram and YouTube before posting.'],
  ['Je peux choisir la miniature ?', 'Oui. La même photo partout ou une par réseau, et l’image de la vidéo à utiliser pour TikTok.',
   'Can I choose the cover image?', 'Yes. You can use the same cover photo everywhere or one per network, and pick the TikTok cover frame from the video.'],
  ['Quelque chose peut être publié sans mon accord ?', 'Non. Rien n’est publié sans ta confirmation, et tu peux déconnecter un compte à tout moment.',
   'Is anything posted without my approval?', 'No. Nothing is ever posted without your explicit confirmation, and you can disconnect any account at any time.'],
]

function Legal() {
  return (
    <p className="legal">
      {EN ? (
        <>
          <a href="/guide">Guide</a> · <a href="/privacy">Privacy Policy</a> · <a href="/terms">Terms of Service</a>
        </>
      ) : (
        <>
          <a href="/guide">Guide</a> · <a href="/confidentialite">Confidentialité</a> · <a href="/conditions">Conditions</a>
        </>
      )}
    </p>
  )
}

/* ---------------- Comptes ---------------- */

const SETUP: Record<Platform, { site: string; vars: string; note?: string }> = {
  instagram: {
    site: 'developers.facebook.com',
    vars: 'META_APP_ID, META_APP_SECRET et META_CONFIG_ID',
    note: 'Il faut un compte Instagram Professionnel (Créateur ou Entreprise).',
  },
  youtube: {
    site: 'console.cloud.google.com',
    vars: 'GOOGLE_CLIENT_ID et GOOGLE_CLIENT_SECRET',
    note: 'Phase de test : YouTube met les vidéos en privé, à passer en public dans YouTube Studio.',
  },
  tiktok: {
    site: 'developers.tiktok.com',
    vars: 'TIKTOK_CLIENT_KEY et TIKTOK_CLIENT_SECRET',
    note: 'Phase de test : vidéos publiées en « Moi uniquement », et le compte TikTok doit être en mode privé.',
  },
}

function Connexions({
  conns,
  reload,
  flash,
  onLogout,
}: {
  conns: api.Connections | null
  reload: () => Promise<void>
  flash: { ok: string | null; erreur: string | null }
  onLogout: () => void
}) {
  const [busy, setBusy] = useState<Platform | null>(null)
  const [err, setErr] = useState('')
  const [link, setLink] = useState('')
  if (!conns) return <p className="muted">Chargement…</p>

  const go = async (p: Platform) => {
    setBusy(p)
    setErr('')
    try {
      location.href = (await api.connectUrl(p)).url
    } catch (x) {
      setErr((x as Error).message)
      setBusy(null)
    }
  }
  const off = async (p: Platform) => {
    if (!window.confirm(`Déconnecter ${INFO[p].name} ?`)) return
    setBusy(p)
    try {
      await api.disconnect(p)
      await reload()
    } catch (x) {
      setErr((x as Error).message)
    } finally {
      setBusy(null)
    }
  }

  return (
    <section className="stack">
      {flash.ok && <div className="card ok">Compte {INFO[flash.ok as Platform]?.name ?? flash.ok} connecté 🎉</div>}
      {flash.erreur && <div className="card warn">{flash.erreur}</div>}
      {err && <div className="card warn">{err}</div>}
      {(!conns.server.blob || !conns.server.tokenSecret) && (
        <div className="card warn">Réglage serveur manquant : {!conns.server.blob && 'stockage Blob '}{!conns.server.tokenSecret && 'TOKEN_SECRET'}</div>
      )}
      {PLATFORMS.map((p) => {
        const c = conns.platforms[p]
        return (
          <div className="card" key={p}>
            <div className="recap-head">
              <NetBadge p={p} /> <b>{INFO[p].name}</b>
              <span className={`pill ${c.connected ? 'publié' : ''}`}>{c.connected ? 'Connecté' : 'Non connecté'}</span>
            </div>
            {c.connected && c.name && <p className="small">Compte : {c.name}</p>}
            {c.missing.length > 0 ? (
              <p className="small muted">
                {INFO[p].name} n’est pas encore disponible sur crossloader. (Administration : voir le{' '}
                <a href="/guide">guide de configuration</a>, variables {SETUP[p].vars}.)
              </p>
            ) : (
              <div className="row wrap">
                {c.connected ? (
                  <>
                    <span className="btn small connected-state">✓ Connecté</span>
                    <button className="btn small" disabled={busy !== null} onClick={() => go(p)}>
                      {busy === p ? 'Ouverture…' : 'Changer de compte'}
                    </button>
                    <button className="btn small" disabled={busy !== null} onClick={() => off(p)}>
                      Déconnecter
                    </button>
                  </>
                ) : (
                  <button className="btn small primary" disabled={busy !== null} onClick={() => go(p)}>
                    {busy === p ? 'Ouverture…' : 'Connecter'}
                  </button>
                )}
              </div>
            )}
            {SETUP[p].note && !(p === 'tiktok' && conns.server.tiktokAudited) && <p className="hint">{SETUP[p].note}</p>}
          </div>
        )
      })}
      <div className="card">
        <b>Mon compte</b>
        <p className="small muted">{conns.email}</p>
        <p className="small">
          Lien de connexion rapide : ouvre-le sur ton téléphone ou un autre ordi pour y retrouver ton compte sans rien
          taper. Garde-le pour toi.
        </p>
        {link ? (
          <CopyField value={link} />
        ) : (
          <button className="btn small" onClick={async () => setLink((await api.quickLink()).url)}>
            Créer mon lien de connexion rapide
          </button>
        )}
        <ChangeEmail />
        <button className="link" onClick={onLogout}>
          Se déconnecter
        </button>
      </div>
    </section>
  )
}

function ChangeEmail() {
  const [open, setOpen] = useState(false)
  const [email, setEmail] = useState('')
  const [pw, setPw] = useState('')
  const [err, setErr] = useState('')
  const [busy, setBusy] = useState(false)
  if (!open)
    return (
      <button className="link" onClick={() => setOpen(true)}>
        Changer d’adresse e-mail
      </button>
    )
  return (
    <form
      className="stack"
      onSubmit={async (e) => {
        e.preventDefault()
        setBusy(true)
        setErr('')
        try {
          await api.changeEmail(email, pw)
          location.reload()
        } catch (x) {
          setErr((x as Error).message)
          setBusy(false)
        }
      }}
    >
      <label>Nouvelle adresse e-mail</label>
      <input type="email" autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} />
      <label>Mot de passe actuel</label>
      <input type="password" autoComplete="current-password" value={pw} onChange={(e) => setPw(e.target.value)} />
      <p className="hint">Tes réseaux connectés et ton historique sont conservés. Ton ancien lien de connexion rapide ne marchera plus.</p>
      {err && <p className="error">{err}</p>}
      <div className="row">
        <button type="button" className="btn small" onClick={() => setOpen(false)}>
          Annuler
        </button>
        <button className="btn small primary" disabled={!email || !pw || busy}>
          {busy ? '…' : 'Changer'}
        </button>
      </div>
    </form>
  )
}

function CopyField({ value }: { value: string }) {
  const [ok, setOk] = useState(false)
  return (
    <div className="row">
      <input readOnly value={value} onFocus={(e) => e.target.select()} />
      <button
        className="btn small"
        onClick={async () => {
          await navigator.clipboard.writeText(value)
          setOk(true)
          setTimeout(() => setOk(false), 1500)
        }}
      >
        {ok ? 'Copié' : 'Copier'}
      </button>
    </div>
  )
}

/* ---------------- Éditeur ---------------- */

function Steps({ step, setStep, validated }: { step: Step; setStep: (s: Step) => void; validated: boolean }) {
  const labels = ['Vidéo', 'Versions', 'Validation', 'Publication']
  return (
    <ol className="steps">
      {labels.map((l, i) => {
        const s = (i + 1) as Step
        const locked = validated ? s < 4 : s === 4
        return (
          <li key={l} className={s === step ? 'on' : s < step ? 'done' : ''}>
            <button disabled={locked} onClick={() => setStep(s)}>
              <span>{s}</span>
              {l}
            </button>
          </li>
        )
      })}
    </ol>
  )
}

interface EditorProps {
  post: Post
  step: Step
  setStep: (s: Step) => void
  update: (p: Post) => void
  conns: api.Connections | null
  onNew: () => void
}

function Editor({ post, step, setStep, update, conns, onNew }: EditorProps) {
  // La vidéo choisie reste liée à SA publication (jamais envoyée avec une autre).
  const fileRef = useRef<{ postId: string; file: File } | null>(null)
  const [preview, setPreview] = useState<string | null>(null)
  const postRef = useRef(post)
  postRef.current = post

  useEffect(() => () => void (preview && URL.revokeObjectURL(preview)), [preview])
  useEffect(() => {
    if (fileRef.current && fileRef.current.postId !== post.id) {
      fileRef.current = null
      setPreview(null)
    }
  }, [post.id])

  const pick = async (file: File) => {
    const postId = post.id
    fileRef.current = { postId, file }
    setPreview(URL.createObjectURL(file))
    update({ ...post, fileName: file.name, videoUrl: undefined })
    const { thumb, duration, width, height } = await makeThumb(file)
    if (postRef.current.id === postId) update({ ...postRef.current, thumb, duration, width, height })
  }

  const setText = (caption: string, hashtags: string) => update(autofill({ ...post, caption, hashtags }))

  return (
    <main>
      <Steps step={step} setStep={setStep} validated={post.validated} />

      {step === 1 && (
        <section className="stack">
          <VideoPicker preview={preview} post={post} onPick={pick} />
          <CoverCard post={post} update={update} uid={conns?.uid} />
          <div className="card">
            <label>Légende principale</label>
            <textarea
              rows={4}
              placeholder="Ex : Ma routine du matin en 30 secondes ☀️"
              value={post.caption}
              onChange={(e) => setText(e.target.value, post.hashtags)}
            />
            <label>Hashtags</label>
            <input
              placeholder="routine matin astuce"
              value={post.hashtags}
              onChange={(e) => setText(post.caption, e.target.value)}
            />
            <p className="hint">Sépare-les par des espaces, le # est ajouté tout seul.</p>
          </div>
          <button
            className="btn primary"
            disabled={!post.fileName || !post.caption.trim()}
            onClick={() => (update(autofill(post)), setStep(2))}
          >
            Suivant : les versions →
          </button>
        </section>
      )}

      {step === 2 && (
        <section className="stack">
          {PLATFORMS.map((p) => (
            <NetCard
              key={p}
              p={p}
              extra={
                p === 'tiktok' && post.nets.tiktok.on ? (
                  <TikTokSettings
                    connected={Boolean(conns?.platforms.tiktok.connected)}
                    duration={post.duration}
                    o={post.tiktok ?? newTikTokOptions()}
                    onChange={(o) => update({ ...post, tiktok: o })}
                  />
                ) : null
              }
              n={post.nets[p]}
              onChange={(n) => update({ ...post, nets: { ...post.nets, [p]: n } })}
              onReset={() => update(autofill({ ...post, nets: { ...post.nets, [p]: { ...post.nets[p], edited: false } } }))}
            />
          ))}
          <div className="row">
            <button className="btn" onClick={() => setStep(1)}>
              ← Retour
            </button>
            <button className="btn primary" onClick={() => setStep(3)}>
              Passer à la validation →
            </button>
          </div>
        </section>
      )}

      {step === 3 && (
        <Validation
          post={post}
          tiktokConnected={Boolean(conns?.platforms.tiktok.connected)}
          update={update}
          onBack={() => setStep(2)}
          onValidate={() => {
            const nets = { ...post.nets }
            for (const p of PLATFORMS) if (nets[p].on) nets[p] = { ...nets[p], status: 'validé' }
            update({ ...post, validated: true, nets })
            setStep(4)
          }}
        />
      )}

      {step === 4 && (
        <>
          {!post.videoUrl && !preview && <VideoPicker preview={preview} post={post} onPick={pick} />}
          <Publication post={post} update={update} conns={conns} file={fileRef.current?.postId === post.id ? fileRef.current.file : null} onNew={onNew} />
        </>
      )}
    </main>
  )
}

function CoverCard({ post, update, uid }: { post: Post; update: (p: Post) => void; uid?: string }) {
  const mode = post.coverMode ?? 'same'
  const postRef = useRef(post)
  postRef.current = post
  const setCover = (key: 'all' | Platform, url?: string) =>
    update({ ...postRef.current, covers: { ...postRef.current.covers, [key]: url } })
  const slots: { key: 'all' | Platform; label: string }[] =
    mode === 'same'
      ? [{ key: 'all', label: 'Instagram et YouTube' }]
      : [
          { key: 'instagram', label: 'Instagram' },
          { key: 'youtube', label: 'YouTube' },
        ]
  return (
    <div className="card">
      <label>Miniature (facultatif)</label>
      <div className="seg">
        <button type="button" className={mode === 'same' ? 'on' : ''} onClick={() => update({ ...post, coverMode: 'same' })}>
          La même partout
        </button>
        <button type="button" className={mode === 'each' ? 'on' : ''} onClick={() => update({ ...post, coverMode: 'each' })}>
          Une par réseau
        </button>
      </div>
      {slots.map((sl) => (
        <CoverSlot key={sl.key} label={sl.label} url={post.covers?.[sl.key]} uid={uid} onChange={(u) => setCover(sl.key, u)} />
      ))}
      <div className="lab">
        <label>TikTok : image tirée de la vidéo</label>
      </div>
      <div className="row">
        <input
          type="number"
          min={0}
          step={0.5}
          max={post.duration ? Math.floor(post.duration) : undefined}
          placeholder="ex : 2"
          value={post.tiktokCoverSec ?? ''}
          onChange={(e) =>
            update({ ...post, tiktokCoverSec: e.target.value === '' ? undefined : Math.max(0, Number(e.target.value)) })
          }
        />
        <span className="hint">secondes</span>
      </div>
      <p className="hint">
        TikTok n’accepte pas de photo envoyée par une app : choisis le moment de la vidéo à utiliser. YouTube : la
        miniature perso demande une chaîne validée par téléphone, et les Shorts l’affichent surtout sur ta chaîne.
      </p>
    </div>
  )
}

function CoverSlot({
  label,
  url,
  uid,
  onChange,
}: {
  label: string
  url?: string
  uid?: string
  onChange: (url?: string) => void
}) {
  const input = useRef<HTMLInputElement>(null)
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState('')
  const pick = async (file: File) => {
    if (!uid) return
    setBusy(true)
    setErr('')
    try {
      onChange(await api.uploadCover(uid, await toCoverJpeg(file)))
    } catch (x) {
      setErr((x as Error).message)
    } finally {
      setBusy(false)
    }
  }
  return (
    <div className="cover-slot">
      {url ? <img src={url} alt="" /> : <div className="cover-empty">🖼️</div>}
      <div className="stack">
        <b className="small">{label}</b>
        <div className="row">
          <button type="button" className="btn small" disabled={busy || !uid} onClick={() => input.current?.click()}>
            {busy ? 'Envoi…' : url ? 'Changer' : 'Choisir une photo'}
          </button>
          {url && (
            <button type="button" className="link" onClick={() => onChange(undefined)}>
              Retirer
            </button>
          )}
        </div>
        {err && <p className="error">{err}</p>}
      </div>
      <input
        ref={input}
        type="file"
        accept="image/jpeg,image/png,image/webp,image/heic"
        hidden
        onChange={(e) => {
          const f = e.target.files?.[0]
          e.target.value = ''
          if (f) void pick(f)
        }}
      />
    </div>
  )
}

function VideoPicker({ preview, post, onPick }: { preview: string | null; post: Post; onPick: (f: File) => void }) {
  const [drag, setDrag] = useState(false)
  const input = useRef<HTMLInputElement>(null)
  return (
    <div
      className={'card drop' + (drag ? ' drag' : '')}
      onDragOver={(e) => (e.preventDefault(), setDrag(true))}
      onDragLeave={() => setDrag(false)}
      onDrop={(e) => {
        e.preventDefault()
        setDrag(false)
        const f = e.dataTransfer.files[0]
        if (f?.type.startsWith('video/')) onPick(f)
      }}
    >
      {preview ? (
        <div className="frame">
          <video src={preview} controls playsInline />
        </div>
      ) : post.fileName ? (
        <p className="muted">
          Vidéo « {post.fileName} » : choisis-la à nouveau pour l’envoyer.
        </p>
      ) : (
        <p className="muted">Glisse ta vidéo ici (mp4, mov)</p>
      )}
      <input
        ref={input}
        type="file"
        accept="video/mp4,video/quicktime,video/webm"
        hidden
        onChange={(e) => e.target.files?.[0] && onPick(e.target.files[0])}
      />
      <button className="btn" onClick={() => input.current?.click()}>
        {preview ? 'Changer de vidéo' : 'Choisir une vidéo'}
      </button>
    </div>
  )
}

function Counter({ n, max }: { n: number; max: number }) {
  return <span className={n > max ? 'count over' : 'count'}>{`${n} / ${max}`}</span>
}

function NetBadge({ p }: { p: Platform }) {
  return (
    <span className="badge" style={{ background: INFO[p].color }}>
      {INFO[p].icon}
    </span>
  )
}

function NetCard({
  p,
  n,
  extra,
  onChange,
  onReset,
}: {
  p: Platform
  n: NetState
  extra?: React.ReactNode
  onChange: (n: NetState) => void
  onReset: () => void
}) {
  const info = INFO[p]
  const tags = countTags(n.text)
  return (
    <div className={'card net' + (n.on ? '' : ' off')}>
      <label className="check">
        <input type="checkbox" checked={n.on} onChange={(e) => onChange({ ...n, on: e.target.checked })} />
        <NetBadge p={p} /> <b>{info.name}</b>
      </label>
      {n.on && (
        <>
          {p === 'youtube' && (
            <>
              <div className="lab">
                <label>Titre</label>
                <Counter n={n.title.length} max={YT_TITLE_MAX} />
              </div>
              <input value={n.title} onChange={(e) => onChange({ ...n, title: e.target.value, edited: true })} />
              <div className="lab">
                <label>Format</label>
              </div>
              <div className="row">
                {(['short', 'video'] as const).map((f) => (
                  <button
                    key={f}
                    type="button"
                    className={'btn' + ((n.format ?? 'short') === f ? ' primary' : '')}
                    onClick={() => onChange(setYtFormat(n, f))}
                  >
                    {f === 'short' ? 'Short' : 'Vidéo classique'}
                  </button>
                ))}
              </div>
              <p className="hint">
                {(n.format ?? 'short') === 'short'
                  ? 'Ajoute #Shorts. YouTube en fait un Short si la vidéo est verticale (ou carrée) et dure 3 min maximum.'
                  : 'Publiée comme une vidéo YouTube normale (onglet Vidéos).'}
              </p>
            </>
          )}
          <div className="lab">
            <label>{p === 'youtube' ? 'Description' : 'Légende'}</label>
            <Counter n={n.text.length} max={info.limit} />
          </div>
          <textarea rows={5} value={n.text} onChange={(e) => onChange({ ...n, text: e.target.value, edited: true })} />
          {p === 'instagram' && (
            <p className={tags > IG_MAX_TAGS ? 'hint over' : 'hint'}>
              {tags} / {IG_MAX_TAGS} hashtags
            </p>
          )}
          {n.edited && (
            <button className="link" onClick={onReset}>
              ↺ Reprendre la légende principale
            </button>
          )}
          {extra}
        </>
      )}
    </div>
  )
}

function Validation({
  post,
  tiktokConnected,
  update,
  onBack,
  onValidate,
}: {
  post: Post
  tiktokConnected: boolean
  update: (p: Post) => void
  onBack: () => void
  onValidate: () => void
}) {
  const issues = problems(post, { tiktokConnected })
  return (
    <section className="stack">
      <h2>Récap avant validation</h2>
      {PLATFORMS.filter((p) => post.nets[p].on).map((p) => (
        <div className="card recap" key={p}>
          <div className="recap-head">
            <NetBadge p={p} /> <b>{INFO[p].name}</b>
          </div>
          {p === 'youtube' && <p className="title">{post.nets[p].title}</p>}
          {p !== 'tiktok' && coverFor(post, p) && <img className="recap-cover" src={coverFor(post, p)} alt="Miniature" />}
          {p === 'tiktok' && post.tiktokCoverSec != null && (
            <p className="hint">Miniature : image de la vidéo à {post.tiktokCoverSec} s</p>
          )}
          {p === 'youtube' && shortsWarning(post) && <p className="hint">⚠️ {shortsWarning(post)}</p>}
          {p === 'tiktok' && post.tiktok?.privacy && (
            <p className="hint">
              Visible par : {PRIVACY_LABEL[post.tiktok.privacy] ?? post.tiktok.privacy}
              {post.tiktok.commercial && ` · ${post.tiktok.brandedContent ? 'Partenariat rémunéré' : 'Contenu promotionnel'}`}
            </p>
          )}
          <p className="pre">{post.nets[p].text || <i className="muted">(vide)</i>}</p>
        </div>
      ))}
      {issues.length > 0 && (
        <div className="card warn">
          <ul>
            {issues.map((i) => (
              <li key={i}>{i}</li>
            ))}
          </ul>
        </div>
      )}
      <div className="row">
        <button className="btn" onClick={onBack}>
          ← Modifier
        </button>
        <button className="btn primary huge" disabled={issues.length > 0} onClick={onValidate}>
          Je valide ✅
        </button>
      </div>
    </section>
  )
}

/* ---------------- Publication ---------------- */

function Publication({
  post,
  update,
  conns,
  file,
  onNew,
}: {
  post: Post
  update: (p: Post) => void
  conns: api.Connections | null
  file: File | null
  onNew: () => void
}) {
  const [progress, setProgress] = useState<number | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const postRef = useRef(post)
  postRef.current = post

  // Mise à jour d'un réseau à partir de la version la plus récente de la publication.
  const patch = (p: Platform, n: Partial<NetState>) => {
    const cur = postRef.current
    const next = { ...cur, nets: { ...cur.nets, [p]: { ...cur.nets[p], ...n } } }
    postRef.current = next
    update(next)
    return next
  }

  const on = PLATFORMS.filter((p) => post.nets[p].on)
  const connected = (p: Platform) => Boolean(conns?.platforms[p].connected)

  const apply = (p: Platform, r: api.PublishResult) => {
    if (!r.done) return patch(p, { status: 'envoi', pendingId: r.pendingId, message: r.message, url: r.url })
    return patch(p, {
      status: r.success ? 'publié' : 'erreur',
      pendingId: undefined,
      message: r.message,
      url: r.url ?? postRef.current.nets[p].url,
    })
  }

  const maybeCleanup = () => {
    const cur = postRef.current
    if (cur.videoUrl && PLATFORMS.filter((p) => cur.nets[p].on).every((p) => cur.nets[p].status === 'publié')) {
      api.cleanup(cur.videoUrl, coverUrls(cur)).catch(() => undefined)
    }
  }

  // Suivi en direct : Instagram prépare la vidéo, TikTok la traite.
  const pendingKey = on.map((p) => post.nets[p].pendingId || '').join('|')
  useEffect(() => {
    const ids = on.filter((p) => post.nets[p].status === 'envoi' && post.nets[p].pendingId)
    if (!ids.length) return
    let stop = false
    const tick = async () => {
      for (const p of ids) {
        const n = postRef.current.nets[p]
        if (stop || n.status !== 'envoi' || !n.pendingId) continue
        try {
          const r = await api.status(p, n.pendingId)
          if (!stop) apply(p, { ...r, message: r.message ?? n.message })
        } catch (x) {
          if (!stop) patch(p, { status: 'erreur', message: (x as Error).message })
        }
      }
      maybeCleanup()
    }
    const t = setInterval(() => void tick(), 15000)
    return () => {
      stop = true
      clearInterval(t)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [pendingKey])

  const send = async (targets: Platform[]) => {
    const names = targets.map((p) => INFO[p].name).join(', ')
    if (!window.confirm(`Publier maintenant sur ${names} ?`)) return
    setBusy(true)
    setError('')
    try {
      let videoUrl = postRef.current.videoUrl
      if (!videoUrl) {
        if (!file) throw new Error('Choisis à nouveau la vidéo ci-dessus pour l’envoyer.')
        setProgress(0)
        videoUrl = await api.uploadVideo(conns!.uid, file, (pct) => setProgress(Math.round(pct)))
        const next = { ...postRef.current, videoUrl }
        postRef.current = next
        update(next)
        setProgress(null)
      }
      for (const p of targets) patch(p, { status: 'envoi', message: undefined, pendingId: undefined, url: undefined })
      const n = postRef.current.nets
      await Promise.all(
        targets.map(async (p) => {
          try {
            const r = await api.publish({
              platform: p,
              videoUrl: videoUrl!,
              caption: n[p].text,
              title: p === 'youtube' ? n.youtube.title : undefined,
              description: p === 'youtube' ? n.youtube.text : undefined,
              ytFormat: p === 'youtube' ? (n.youtube.format ?? 'short') : undefined,
              coverUrl: coverFor(postRef.current, p),
              tiktokCoverMs:
                p === 'tiktok' && postRef.current.tiktokCoverSec != null ? postRef.current.tiktokCoverSec * 1000 : undefined,
              tiktok: p === 'tiktok' ? postRef.current.tiktok : undefined,
            })
            apply(p, r)
          } catch (x) {
            patch(p, { status: 'erreur', message: (x as Error).message })
          }
        }),
      )
      maybeCleanup()
    } catch (x) {
      setError((x as Error).message)
    } finally {
      setBusy(false)
      setProgress(null)
    }
  }

  const ready = on.filter((p) => ['validé', 'erreur'].includes(post.nets[p].status) && connected(p))
  const allDone = on.length > 0 && on.every((p) => post.nets[p].status === 'publié')

  return (
    <section className="stack">
      <div className="card center">
        {post.thumb && <img className="thumb" src={post.thumb} alt="" />}
        {ready.length > 0 && !busy && (
          <button className="btn primary huge" onClick={() => send(ready)}>
            🚀 Publier partout
          </button>
        )}
        {on.includes('tiktok') && ready.includes('tiktok') && !busy && <TikTokDeclaration o={post.tiktok} />}
        {progress !== null && (
          <div className="progress">
            <div style={{ width: `${progress}%` }} />
            <span>Envoi de la vidéo… {progress}%</span>
          </div>
        )}
        {busy && progress === null && <p className="muted">Publication en cours, ne ferme pas la page…</p>}
        {allDone && <p className="yay">Tout est en ligne ! 🎉</p>}
        {error && <p className="error">{error}</p>}
      </div>

      {on.map((p) => {
        const n = post.nets[p]
        return (
          <div className="card net-status" key={p}>
            <div className="recap-head">
              <NetBadge p={p} /> <b>{INFO[p].name}</b>
              <span className={`pill ${n.status}`}>{connected(p) || n.status === 'publié' ? STATUS_LABEL[n.status] : 'Non connecté'}</span>
            </div>
            {n.message && <p className={n.status === 'erreur' ? 'error small' : 'hint'}>{n.message}</p>}
            <div className="row wrap">
              {n.url && (
                <a className="btn small" href={n.url} target="_blank" rel="noreferrer">
                  Voir la publication
                </a>
              )}
              {n.status === 'erreur' && !busy && connected(p) && (
                <button className="btn small primary" onClick={() => send([p])}>
                  Réessayer
                </button>
              )}
            </div>
            <details>
              <summary>Mode manuel (secours)</summary>
              <div className="row wrap">
                <CopyButton text={p === 'youtube' ? `${n.title}\n\n${n.text}` : n.text} />
                <a className="btn small" href={INFO[p].open} target="_blank" rel="noreferrer">
                  Ouvrir {INFO[p].name}
                </a>
                {n.status !== 'publié' && (
                  <button className="btn small" onClick={() => patch(p, { status: 'publié', message: undefined })}>
                    Marquer publié ✔
                  </button>
                )}
              </div>
            </details>
          </div>
        )
      })}

      <button className="btn" onClick={onNew}>
        + Nouvelle publication
      </button>
    </section>
  )
}

const PRIVACY_LABEL: Record<string, string> = {
  PUBLIC_TO_EVERYONE: 'Tout le monde',
  MUTUAL_FOLLOW_FRIENDS: 'Amis',
  FOLLOWER_OF_CREATOR: 'Abonnés',
  SELF_ONLY: 'Moi uniquement',
}

/** Réglages exigés par TikTok avant toute publication directe. */
function TikTokSettings({
  connected,
  duration,
  o,
  onChange,
}: {
  connected: boolean
  duration?: number
  o: TikTokOptions
  onChange: (o: TikTokOptions) => void
}) {
  const [info, setInfo] = useState<api.CreatorInfo | null>(null)
  const [err, setErr] = useState('')
  const oRef = useRef(o)
  oRef.current = o
  useEffect(() => {
    if (!connected) return
    api
      .tiktokInfo()
      .then((i) => {
        setInfo(i)
        if (oRef.current.maxDuration !== i.max_video_post_duration_sec)
          onChange({ ...oRef.current, maxDuration: i.max_video_post_duration_sec })
      })
      .catch((x) => setErr((x as Error).message))
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [connected])

  if (!connected) return <p className="hint">Connecte TikTok (onglet Comptes) pour régler la publication.</p>
  if (err) return <p className="error small">{err}</p>
  if (!info) return <p className="hint">Chargement du compte TikTok…</p>

  const set = (patch: Partial<TikTokOptions>) => onChange({ ...o, ...patch })
  const allowed = (v: string) => info.audited || v === 'SELF_ONLY'
  const tooLong = duration && duration > info.max_video_post_duration_sec

  return (
    <div className="tt">
      <div className="tt-who">
        {info.creator_avatar_url && <img src={info.creator_avatar_url} alt="" />}
        <span>
          Publier sur <b>{info.creator_nickname}</b>
          {info.creator_username && <span className="muted"> @{info.creator_username}</span>}
        </span>
      </div>
      {tooLong && (
        <p className="error small">
          Vidéo trop longue pour ce compte : {Math.round(duration!)} s (maximum {info.max_video_post_duration_sec} s).
        </p>
      )}
      <label>Qui peut voir cette vidéo ?</label>
      <select value={o.privacy} onChange={(e) => set({ privacy: e.target.value })}>
        <option value="" disabled>
          Choisis…
        </option>
        {info.privacy_level_options.map((v) => (
          <option key={v} value={v} disabled={!allowed(v) || (v === 'SELF_ONLY' && o.commercial && o.brandedContent)}>
            {PRIVACY_LABEL[v] ?? v}
            {!allowed(v) ? ' · bientôt 🔜' : ''}
            {v === 'SELF_ONLY' && o.commercial && o.brandedContent ? ' (impossible pour un partenariat)' : ''}
          </option>
        ))}
      </select>
      {info.privacy_level_options.some((v) => !allowed(v)) && (
        <p className="soon-note">
          <span className="soon">Bientôt</span> Publication publique : ça arrive ! En attendant, tes vidéos TikTok sont en « Moi uniquement ».
        </p>
      )}
      <label>Autoriser les utilisateurs à</label>
      <div className="row wrap">
        <label className={'check' + (info.comment_disabled ? ' dis' : '')}>
          <input type="checkbox" disabled={info.comment_disabled} checked={o.allowComment && !info.comment_disabled} onChange={(e) => set({ allowComment: e.target.checked })} />
          Commenter
        </label>
        <label className={'check' + (info.duet_disabled ? ' dis' : '')}>
          <input type="checkbox" disabled={info.duet_disabled} checked={o.allowDuet && !info.duet_disabled} onChange={(e) => set({ allowDuet: e.target.checked })} />
          Duo
        </label>
        <label className={'check' + (info.stitch_disabled ? ' dis' : '')}>
          <input type="checkbox" disabled={info.stitch_disabled} checked={o.allowStitch && !info.stitch_disabled} onChange={(e) => set({ allowStitch: e.target.checked })} />
          Collage
        </label>
      </div>
      <label className="check">
        <input
          type="checkbox"
          checked={o.commercial}
          onChange={(e) => set({ commercial: e.target.checked, yourBrand: false, brandedContent: false })}
        />
        Contenu commercial (pub, marque, partenariat)
      </label>
      {o.commercial && (
        <div className="tt-sub">
          <label className="check">
            <input type="checkbox" checked={o.yourBrand} onChange={(e) => set({ yourBrand: e.target.checked })} />
            Ta marque (tu fais la promo de ta propre activité)
          </label>
          <label className="check">
            <input
              type="checkbox"
              checked={o.brandedContent}
              onChange={(e) =>
                set({ brandedContent: e.target.checked, privacy: e.target.checked && o.privacy === 'SELF_ONLY' ? '' : o.privacy })
              }
            />
            Contenu sponsorisé (partenariat avec une marque)
          </label>
          {(o.yourBrand || o.brandedContent) && (
            <p className="hint">
              Ta vidéo sera étiquetée « {o.brandedContent ? 'Partenariat rémunéré' : 'Contenu promotionnel'} ».
            </p>
          )}
          {!o.yourBrand && !o.brandedContent && <p className="hint over">Choisis au moins une option.</p>}
        </div>
      )}
    </div>
  )
}

function TikTokDeclaration({ o }: { o?: TikTokOptions }) {
  const branded = o?.commercial && o.brandedContent
  return (
    <p className="hint">
      En publiant sur TikTok, tu acceptes la{' '}
      {branded && (
        <>
          <a href="https://www.tiktok.com/legal/page/global/bc-policy/en" target="_blank" rel="noreferrer">
            Politique relative au contenu de marque
          </a>{' '}
          et la{' '}
        </>
      )}
      <a href="https://www.tiktok.com/legal/page/global/music-usage-confirmation/en" target="_blank" rel="noreferrer">
        Confirmation d’utilisation de la musique
      </a>{' '}
      de TikTok.
    </p>
  )
}

function CopyButton({ text }: { text: string }) {
  const [ok, setOk] = useState(false)
  return (
    <button
      className="btn small"
      onClick={async () => {
        await navigator.clipboard.writeText(text)
        setOk(true)
        setTimeout(() => setOk(false), 1500)
      }}
    >
      {ok ? 'Copié !' : 'Copier la légende'}
    </button>
  )
}

/* ---------------- Historique ---------------- */

function History({
  list,
  onOpen,
  onDelete,
  onNew,
}: {
  list: Post[]
  onOpen: (p: Post) => void
  onDelete: (id: string) => void
  onNew: () => void
}) {
  if (!list.length)
    return (
      <div className="card center">
        <p className="muted">Pas encore de publication.</p>
        <button className="btn primary" onClick={onNew}>
          Créer ma première publication
        </button>
      </div>
    )
  return (
    <section className="stack">
      {list.map((p) => (
        <div className="card hist" key={p.id}>
          {p.thumb ? <img src={p.thumb} alt="" /> : <div className="ph">🎬</div>}
          <div className="hist-body" onClick={() => onOpen(p)}>
            <p className="title">{p.caption.split('\n')[0] || p.fileName || 'Sans titre'}</p>
            <p className="muted small">{new Date(p.createdAt).toLocaleString('fr-FR')}</p>
            <div className="row wrap">
              {PLATFORMS.filter((x) => p.nets[x].on).map((x) => (
                <span key={x} className={`pill ${p.nets[x].status}`}>
                  {INFO[x].icon} {STATUS_LABEL[p.nets[x].status]}
                </span>
              ))}
            </div>
          </div>
          <button className="link" aria-label="Supprimer" onClick={() => window.confirm('Supprimer de l’historique ?') && onDelete(p.id)}>
            ✕
          </button>
        </div>
      ))}
    </section>
  )
}
