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
  applyJobs,
  mergeJob,
  type Platform,
  type Post,
} from './model'
import { EN, setLang, t } from './i18n'

type View = 'edit' | 'history' | 'connexions'
type Step = 1 | 2 | 3 | 4

const STATUS_LABEL: Record<NetStatus, string> = {
  brouillon: t('Brouillon', 'Draft'),
  validé: t('Validé', 'Approved'),
  programmé: t('⏰ Programmé', '⏰ Scheduled'),
  envoi: t('En cours…', 'In progress…'),
  publié: t('Publié ✅', 'Posted ✅'),
  erreur: t('Erreur ❌', 'Error ❌'),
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
    // Résultats des envois programmés faits pendant ton absence.
    api
      .scheduleList()
      .then(({ jobs }) => {
        if (!jobs.length) return
        setHistory(applyJobs(jobs))
        setPost((cur) => {
          const j = cur.jobId && jobs.find((x) => x.id === cur.jobId)
          return j ? mergeJob(cur, j) : cur
        })
      })
      .catch(() => undefined)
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

  if (authed === null) return <div className="app"><p className="muted center-text">{t('Chargement…', 'Loading…')}</p></div>
  if (!authed) return <Auth onOk={enter} />

  const notConnected = conns ? PLATFORMS.filter((p) => !conns.platforms[p].connected) : []

  return (
    <div className="app">
      <header className="top">
        <Logo />
        <nav>
          <button className={view === 'edit' ? 'tab on' : 'tab'} onClick={() => setView('edit')}>
            {t('Publier', 'Post')}
          </button>
          <button className={view === 'history' ? 'tab on' : 'tab'} onClick={() => setView('history')}>
            {t('Historique', 'History')}
          </button>
          <button className={view === 'connexions' ? 'tab on' : 'tab'} onClick={() => setView('connexions')}>
            {t('Comptes', 'Accounts')}{notConnected.length ? ' ⚠️' : ''}
          </button>
          <LangSwitch />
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
              {t('Pas encore connecté', 'Not connected yet')} : {notConnected.map((p) => INFO[p].name).join(', ')}.{' '}
              <button className="link" onClick={() => setView('connexions')}>
                {t('Connecter mes comptes →', 'Connect my accounts →')}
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

function LangSwitch() {
  return (
    <div className="lang" role="group" aria-label="Language">
      <button type="button" className={EN ? '' : 'on'} onClick={() => EN && setLang('fr')}>FR</button>
      <button type="button" className={EN ? 'on' : ''} onClick={() => !EN && setLang('en')}>EN</button>
    </div>
  )
}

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
      <div className="lang-top"><LangSwitch /></div>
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
        <h2>{t('Crossposting simple : publie tes vidéos courtes partout sans les renvoyer', 'Crossposting made simple: cross-post short videos without re-uploading')}</h2>
        <ul>
          <li><b>TikTok</b> : {t('légende, confidentialité, commentaires, duo, collage, contenu commercial.', 'caption, privacy level, comments, duet and stitch settings, commercial content disclosure.')}</li>
          <li><b>Instagram Reels</b> : {t('légende, hashtags et miniature.', 'caption, hashtags and cover image.')}</li>
          <li><b>YouTube Shorts</b> : {t('titre, description, Short ou vidéo classique, miniature.', 'title, description, Short or regular video, thumbnail.')}</li>
        </ul>
      </div>
      <div className="card how">
        <h2>{t('Une vidéo, tous les réseaux', 'One upload, every platform')}</h2>
        <p>
          {t(
            'crossloader est fait pour le crossposting (ou cross-post, multiposting) : tu envoies ta vidéo une fois et tu la publies partout. Publie sur plusieurs réseaux en même temps, partage un TikTok en Reel Instagram, transforme tes Reels en YouTube Shorts, ou publie la même vidéo sur TikTok, Instagram et YouTube sans la renvoyer trois fois.',
            'crossloader is built for crossposting (also called cross-posting or multiposting): upload a video once and post it everywhere. Post to multiple platforms at the same time, share a TikTok to Instagram Reels, turn your Reels into YouTube Shorts, or publish the same video on TikTok, Instagram and YouTube without re-uploading it three times.',
          )}
        </p>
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
  ['C’est quoi crossloader ?', 'Une app web de crossposting qui publie la même vidéo courte sur TikTok, Instagram Reels et YouTube Shorts en une seule fois, au lieu de l’envoyer trois fois.',
   'What is crossloader?', 'crossloader is a crossposting web app that lets creators publish the same short video to TikTok, Instagram Reels and YouTube Shorts in one step, instead of uploading it three times.'],
  ['crossloader utilise les API officielles ?', 'Oui. Tes comptes se connectent par les pages officielles de TikTok, Instagram (Meta) et YouTube (Google), et les vidéos passent par leurs API officielles. crossloader ne te demande jamais tes mots de passe.',
   'Does crossloader use the official APIs?', 'Yes. Accounts are connected through the official TikTok, Instagram (Meta) and YouTube (Google) log-in pages, and videos are posted through their official APIs. crossloader never asks for your social media passwords.'],
  ['Je peux écrire une légende différente par réseau ?', 'Oui. Tu écris une légende principale et tes hashtags, puis tu ajustes la légende, le titre et les réglages pour TikTok, Instagram et YouTube avant de publier.',
   'Can I write a different caption for each network?', 'Yes. You write one main caption and hashtags, then adjust the caption, title and settings for TikTok, Instagram and YouTube before posting.'],
  ['Je peux choisir la miniature ?', 'Oui. La même photo partout ou une par réseau, et l’image de la vidéo à utiliser pour TikTok.',
   'Can I choose the cover image?', 'Yes. You can use the same cover photo everywhere or one per network, and pick the TikTok cover frame from the video.'],
  ['Je peux partager un TikTok en Reel Instagram et en YouTube Short ?', 'Oui. Tu envoies ta vidéo une fois et crossloader la publie sur TikTok, Instagram Reels et YouTube Shorts : pas besoin de la télécharger et de la renvoyer sur chaque réseau.',
   'Can I share a TikTok to Instagram Reels and YouTube Shorts?', 'Yes. Upload your video once and crossloader posts it to TikTok, Instagram Reels and YouTube Shorts, so you can repost the same short video on every platform without downloading and re-uploading it.'],
  ['C’est quoi le crossposting ?', 'Le crossposting (ou cross-post), c’est publier le même contenu sur plusieurs réseaux. Avec crossloader, tu publies une vidéo courte sur TikTok, Instagram Reels et YouTube Shorts en une fois, avec une légende et des réglages adaptés à chaque réseau.',
   'What is crossposting?', 'Crossposting (or cross-posting) means publishing the same content on several social networks. With crossloader you crosspost one short video to TikTok, Instagram Reels and YouTube Shorts at once, while keeping a caption and settings adapted to each platform.'],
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
    note: t('Il faut un compte Instagram Professionnel (Créateur ou Entreprise).', 'You need an Instagram Professional account (Creator or Business).'),
  },
  youtube: {
    site: 'console.cloud.google.com',
    vars: 'GOOGLE_CLIENT_ID et GOOGLE_CLIENT_SECRET',
    note: t('Phase de test : YouTube met les vidéos en privé, à passer en public dans YouTube Studio.', 'Testing phase: YouTube posts videos as private; make them public in YouTube Studio.'),
  },
  tiktok: {
    site: 'developers.tiktok.com',
    vars: 'TIKTOK_CLIENT_KEY et TIKTOK_CLIENT_SECRET',
    note: t('Phase de test : vidéos publiées en « Moi uniquement », et le compte TikTok doit être en mode privé.', 'Testing phase: videos are posted as “Only me”, and the TikTok account must be private.'),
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
  if (!conns) return <p className="muted">{t('Chargement…', 'Loading…')}</p>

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
    if (!window.confirm(t(`Déconnecter ${INFO[p].name} ?`, `Disconnect ${INFO[p].name}?`))) return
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
      {flash.ok && <div className="card ok">{t(`Compte ${INFO[flash.ok as Platform]?.name ?? flash.ok} connecté 🎉`, `${INFO[flash.ok as Platform]?.name ?? flash.ok} account connected 🎉`)}</div>}
      {flash.erreur && <div className="card warn">{flash.erreur}</div>}
      {err && <div className="card warn">{err}</div>}
      {(!conns.server.blob || !conns.server.tokenSecret) && (
        <div className="card warn">{t('Réglage serveur manquant', 'Missing server setting')} : {!conns.server.blob && 'stockage Blob '}{!conns.server.tokenSecret && 'TOKEN_SECRET'}</div>
      )}
      {PLATFORMS.map((p) => {
        const c = conns.platforms[p]
        return (
          <div className="card" key={p}>
            <div className="recap-head">
              <NetBadge p={p} /> <b>{INFO[p].name}</b>
              <span className={`pill ${c.connected ? 'publié' : ''}`}>{c.connected ? t('Connecté', 'Connected') : t('Non connecté', 'Not connected')}</span>
            </div>
            {c.connected && c.name && <p className="small">{t('Compte', 'Account')} : {c.name}</p>}
            {c.missing.length > 0 ? (
              <p className="small muted">
                {t(`${INFO[p].name} n’est pas encore disponible sur crossloader.`, `${INFO[p].name} is not available on crossloader yet.`)} (Admin:{' '}
                <a href="/guide">{t('guide de configuration', 'setup guide')}</a>, {SETUP[p].vars}.)
              </p>
            ) : (
              <div className="row wrap">
                {c.connected ? (
                  <>
                    <span className="btn small connected-state">✓ {t('Connecté', 'Connected')}</span>
                    <button className="btn small" disabled={busy !== null} onClick={() => go(p)}>
                      {busy === p ? t('Ouverture…', 'Opening…') : t('Changer de compte', 'Switch account')}
                    </button>
                    <button className="btn small" disabled={busy !== null} onClick={() => off(p)}>
                      {t('Déconnecter', 'Disconnect')}
                    </button>
                  </>
                ) : (
                  <button className="btn small primary" disabled={busy !== null} onClick={() => go(p)}>
                    {busy === p ? t('Ouverture…', 'Opening…') : t('Connecter', 'Connect')}
                  </button>
                )}
              </div>
            )}
            {SETUP[p].note && !(p === 'tiktok' && conns.server.tiktokAudited) && <p className="hint">{SETUP[p].note}</p>}
          </div>
        )
      })}
      <div className="card">
        {conns.stats && (
          <div className="stats">
            <b>{t('Statistiques crossloader', 'crossloader stats')}</b>
            <div className="row wrap">
              <div className="stat"><span>{conns.stats.accounts}</span>{t('comptes inscrits', 'sign-ups')}</div>
              <div className="stat"><span>{conns.stats.withConnection}</span>{t('avec un réseau relié', 'with a connected network')}</div>
            </div>
            <p className={conns.stats.cronLastAt && Date.now() - conns.stats.cronLastAt < 15 * 60_000 ? 'hint' : 'hint over'}>
              ⏰ {t('Réveil des envois programmés', 'Scheduled posts wake-up')} :{' '}
              {conns.stats.cronLastAt
                ? `${t('dernier passage il y a', 'last run')} ${Math.max(0, Math.round((Date.now() - conns.stats.cronLastAt) / 60_000))} min${EN ? ' ago' : ''}`
                : t('jamais appelé (vérifie cron-job.org)', 'never called (check cron-job.org)')}
            </p>
            <p className="hint">{t('Visible seulement par toi. Visiteurs du site : Vercel → collectina-post → Analytics.', 'Only visible to you. Site visitors: Vercel → collectina-post → Analytics.')}</p>
          </div>
        )}
        <b>{t('Mon compte', 'My account')}</b>
        <p className="small muted">{conns.email}</p>
        <p className="small">
          {t(
            'Lien de connexion rapide : ouvre-le sur ton téléphone ou un autre ordi pour y retrouver ton compte sans rien taper. Garde-le pour toi.',
            'Quick log-in link: open it on your phone or another computer to get into your account without typing anything. Keep it private.',
          )}
        </p>
        {link ? (
          <CopyField value={link} />
        ) : (
          <button className="btn small" onClick={async () => setLink((await api.quickLink()).url)}>
            {t('Créer mon lien de connexion rapide', 'Create my quick log-in link')}
          </button>
        )}
        <ChangeEmail />
        <button className="link" onClick={onLogout}>
          {t('Se déconnecter', 'Log out')}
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
        {t('Changer d’adresse e-mail', 'Change e-mail address')}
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
      <label>{t('Nouvelle adresse e-mail', 'New e-mail address')}</label>
      <input type="email" autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} />
      <label>{t('Mot de passe actuel', 'Current password')}</label>
      <input type="password" autoComplete="current-password" value={pw} onChange={(e) => setPw(e.target.value)} />
      <p className="hint">{t('Tes réseaux connectés et ton historique sont conservés. Ton ancien lien de connexion rapide ne marchera plus.', 'Your connected accounts and history are kept. Your old quick log-in link will stop working.')}</p>
      {err && <p className="error">{err}</p>}
      <div className="row">
        <button type="button" className="btn small" onClick={() => setOpen(false)}>
          {t('Annuler', 'Cancel')}
        </button>
        <button className="btn small primary" disabled={!email || !pw || busy}>
          {busy ? '…' : t('Changer', 'Change')}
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
        {ok ? t('Copié', 'Copied') : t('Copier', 'Copy')}
      </button>
    </div>
  )
}

/* ---------------- Éditeur ---------------- */

function Steps({ step, setStep, validated }: { step: Step; setStep: (s: Step) => void; validated: boolean }) {
  const labels = EN ? ['Video', 'Versions', 'Review', 'Publish'] : ['Vidéo', 'Versions', 'Validation', 'Publication']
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
            <label>{t('Légende principale', 'Main caption')}</label>
            <textarea
              rows={4}
              placeholder={t('Ex : Ma routine du matin en 30 secondes ☀️', 'E.g. My morning routine in 30 seconds ☀️')}
              value={post.caption}
              onChange={(e) => setText(e.target.value, post.hashtags)}
            />
            <label>Hashtags</label>
            <input
              placeholder={t('routine matin astuce', 'morning routine tips')}
              value={post.hashtags}
              onChange={(e) => setText(post.caption, e.target.value)}
            />
            <p className="hint">{t('Sépare-les par des espaces, le # est ajouté tout seul.', 'Separate them with spaces, the # is added automatically.')}</p>
          </div>
          <button
            className="btn primary"
            disabled={!post.fileName || !post.caption.trim()}
            onClick={() => (update(autofill(post)), setStep(2))}
          >
            {t('Suivant : les versions →', 'Next: versions →')}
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
              {t('← Retour', '← Back')}
            </button>
            <button className="btn primary" onClick={() => setStep(3)}>
              {t('Passer à la validation →', 'Go to review →')}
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
      ? [{ key: 'all', label: t('Instagram et YouTube', 'Instagram and YouTube') }]
      : [
          { key: 'instagram', label: 'Instagram' },
          { key: 'youtube', label: 'YouTube' },
        ]
  return (
    <div className="card">
      <label>{t('Miniature (facultatif)', 'Cover (optional)')}</label>
      <div className="seg">
        <button type="button" className={mode === 'same' ? 'on' : ''} onClick={() => update({ ...post, coverMode: 'same' })}>
          {t('La même partout', 'Same everywhere')}
        </button>
        <button type="button" className={mode === 'each' ? 'on' : ''} onClick={() => update({ ...post, coverMode: 'each' })}>
          {t('Une par réseau', 'One per network')}
        </button>
      </div>
      {slots.map((sl) => (
        <CoverSlot key={sl.key} label={sl.label} url={post.covers?.[sl.key]} uid={uid} onChange={(u) => setCover(sl.key, u)} />
      ))}
      <div className="lab">
        <label>{t('TikTok : image tirée de la vidéo', 'TikTok: frame from the video')}</label>
      </div>
      <div className="row">
        <input
          type="number"
          min={0}
          step={0.5}
          max={post.duration ? Math.floor(post.duration) : undefined}
          placeholder={t('ex : 2', 'e.g. 2')}
          value={post.tiktokCoverSec ?? ''}
          onChange={(e) =>
            update({ ...post, tiktokCoverSec: e.target.value === '' ? undefined : Math.max(0, Number(e.target.value)) })
          }
        />
        <span className="hint">{t('secondes', 'seconds')}</span>
      </div>
      <p className="hint">
        {t(
          'TikTok n’accepte pas de photo envoyée par une app : choisis le moment de la vidéo à utiliser. YouTube : la miniature perso demande une chaîne validée par téléphone, et les Shorts l’affichent surtout sur ta chaîne.',
          'TikTok does not accept a cover photo sent by an app: choose the moment of the video to use. YouTube: custom thumbnails need a phone-verified channel, and Shorts mostly show them on your channel page.',
        )}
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
            {busy ? t('Envoi…', 'Uploading…') : url ? t('Changer', 'Change') : t('Choisir une photo', 'Choose a photo')}
          </button>
          {url && (
            <button type="button" className="link" onClick={() => onChange(undefined)}>
              {t('Retirer', 'Remove')}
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
          {t(`Vidéo « ${post.fileName} » : choisis-la à nouveau pour l’envoyer.`, `Video “${post.fileName}”: choose it again to upload it.`)}
        </p>
      ) : (
        <p className="muted">{t('Glisse ta vidéo ici (mp4, mov)', 'Drop your video here (mp4, mov)')}</p>
      )}
      <input
        ref={input}
        type="file"
        accept="video/mp4,video/quicktime,video/webm"
        hidden
        onChange={(e) => e.target.files?.[0] && onPick(e.target.files[0])}
      />
      <button className="btn" onClick={() => input.current?.click()}>
        {preview ? t('Changer de vidéo', 'Change video') : t('Choisir une vidéo', 'Choose a video')}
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
                <label>{t('Titre', 'Title')}</label>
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
                    {f === 'short' ? 'Short' : t('Vidéo classique', 'Regular video')}
                  </button>
                ))}
              </div>
              <p className="hint">
                {(n.format ?? 'short') === 'short'
                  ? t('Ajoute #Shorts. YouTube en fait un Short si la vidéo est verticale (ou carrée) et dure 3 min maximum.', 'Adds #Shorts. YouTube makes it a Short if the video is vertical (or square) and 3 minutes or less.')
                  : t('Publiée comme une vidéo YouTube normale (onglet Vidéos).', 'Posted as a regular YouTube video (Videos tab).')}
              </p>
            </>
          )}
          <div className="lab">
            <label>{p === 'youtube' ? 'Description' : t('Légende', 'Caption')}</label>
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
              {t('↺ Reprendre la légende principale', '↺ Use the main caption again')}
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
      <h2>{t('Récap avant validation', 'Review before approval')}</h2>
      {PLATFORMS.filter((p) => post.nets[p].on).map((p) => (
        <div className="card recap" key={p}>
          <div className="recap-head">
            <NetBadge p={p} /> <b>{INFO[p].name}</b>
          </div>
          {p === 'youtube' && <p className="title">{post.nets[p].title}</p>}
          {p !== 'tiktok' && coverFor(post, p) && <img className="recap-cover" src={coverFor(post, p)} alt={t('Miniature', 'Cover')} />}
          {p === 'tiktok' && post.tiktokCoverSec != null && (
            <p className="hint">{t(`Miniature : image de la vidéo à ${post.tiktokCoverSec} s`, `Cover: video frame at ${post.tiktokCoverSec} s`)}</p>
          )}
          {p === 'youtube' && shortsWarning(post) && <p className="hint">⚠️ {shortsWarning(post)}</p>}
          {p === 'tiktok' && post.tiktok?.privacy && (
            <p className="hint">
              {t('Visible par', 'Who can view')} : {PRIVACY_LABEL[post.tiktok.privacy] ?? post.tiktok.privacy}
              {post.tiktok.commercial && ` · ${post.tiktok.brandedContent ? t('Partenariat rémunéré', 'Paid partnership') : t('Contenu promotionnel', 'Promotional content')}`}
            </p>
          )}
          <p className="pre">{post.nets[p].text || <i className="muted">{t('(vide)', '(empty)')}</i>}</p>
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
          {t('← Modifier', '← Edit')}
        </button>
        <button className="btn primary huge" disabled={issues.length > 0} onClick={onValidate}>
          {t('Je valide ✅', 'Approve ✅')}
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

  const itemFor = (p: Platform, videoUrl: string): api.ScheduleItem => {
    const n = postRef.current.nets
    return {
      platform: p,
      videoUrl,
      caption: n[p].text,
      title: p === 'youtube' ? n.youtube.title : undefined,
      description: p === 'youtube' ? n.youtube.text : undefined,
      ytFormat: p === 'youtube' ? (n.youtube.format ?? 'short') : undefined,
      coverUrl: coverFor(postRef.current, p),
      tiktokCoverMs:
        p === 'tiktok' && postRef.current.tiktokCoverSec != null ? postRef.current.tiktokCoverSec * 1000 : undefined,
      tiktok: p === 'tiktok' ? postRef.current.tiktok : undefined,
    }
  }

  const ensureVideo = async () => {
    let videoUrl = postRef.current.videoUrl
    if (!videoUrl) {
      if (!file) throw new Error(t('Choisis à nouveau la vidéo ci-dessus pour l’envoyer.', 'Choose the video above again to upload it.'))
      setProgress(0)
      videoUrl = await api.uploadVideo(conns!.uid, file, (pct) => setProgress(Math.round(pct)))
      const next = { ...postRef.current, videoUrl }
      postRef.current = next
      update(next)
      setProgress(null)
    }
    return videoUrl
  }

  const schedule = async (targets: Platform[], at: number) => {
    const names = targets.map((p) => INFO[p].name).join(', ')
    const when = fmtDate(at)
    if (!window.confirm(t(`Programmer l’envoi sur ${names} le ${when} ?`, `Schedule the post to ${names} on ${when}?`))) return
    setBusy(true)
    setError('')
    try {
      const videoUrl = await ensureVideo()
      const r = await api.scheduleCreate({
        at,
        postId: postRef.current.id,
        items: targets.map((p) => itemFor(p, videoUrl)),
        cleanup: [videoUrl, ...coverUrls(postRef.current)],
      })
      const cur = postRef.current
      const nets = { ...cur.nets }
      for (const p of targets) nets[p] = { ...nets[p], status: 'programmé', message: undefined, pendingId: undefined, url: undefined }
      const next = { ...cur, nets, jobId: r.id, scheduledAt: r.at }
      postRef.current = next
      update(next)
    } catch (x) {
      setError((x as Error).message)
    } finally {
      setBusy(false)
      setProgress(null)
    }
  }

  const cancelSchedule = async () => {
    const cur = postRef.current
    if (!cur.jobId || !window.confirm(t('Annuler l’envoi programmé ?', 'Cancel the scheduled post?'))) return
    setBusy(true)
    setError('')
    try {
      await api.scheduleCancel(cur.jobId)
      const nets = { ...cur.nets }
      for (const p of PLATFORMS) if (nets[p].status === 'programmé') nets[p] = { ...nets[p], status: 'validé' }
      const next = { ...cur, nets, jobId: undefined, scheduledAt: undefined }
      postRef.current = next
      update(next)
    } catch (x) {
      setError((x as Error).message)
    } finally {
      setBusy(false)
    }
  }

  // Envoi programmé : on va chercher le résultat auprès du serveur.
  const scheduledPending = Boolean(post.jobId) && on.some((p) => ['programmé', 'envoi'].includes(post.nets[p].status))
  useEffect(() => {
    if (!scheduledPending) return
    const refresh = () =>
      api
        .scheduleList()
        .then(({ jobs }) => {
          const j = jobs.find((x) => x.id === postRef.current.jobId)
          if (j) {
            const next = mergeJob(postRef.current, j)
            postRef.current = next
            update(next)
          }
        })
        .catch(() => undefined)
    const timer = setInterval(refresh, 30000)
    return () => clearInterval(timer)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [scheduledPending, post.jobId])

  const send = async (targets: Platform[]) => {
    const names = targets.map((p) => INFO[p].name).join(', ')
    if (!window.confirm(t(`Publier maintenant sur ${names} ?`, `Post now to ${names}?`))) return
    setBusy(true)
    setError('')
    try {
      const videoUrl = await ensureVideo()
      for (const p of targets) patch(p, { status: 'envoi', message: undefined, pendingId: undefined, url: undefined })
      await Promise.all(
        targets.map(async (p) => {
          try {
            const r = await api.publish(itemFor(p, videoUrl))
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
            {t('🚀 Publier partout', '🚀 Post everywhere')}
          </button>
        )}
        {ready.length > 0 && !busy && !post.jobId && <ScheduleBox onSchedule={(at) => schedule(ready, at)} />}
        {post.jobId && scheduledPending && post.scheduledAt && (
          <div className="sched-on">
            <p>
              ⏰ {t('Programmé pour le', 'Scheduled for')} <b>{fmtDate(post.scheduledAt)}</b>
            </p>
            <p className="hint">{t('crossloader publiera tout seul, même si ton ordi est éteint (à 5 minutes près).', 'crossloader will post it automatically, even if your computer is off (within about 5 minutes).')}</p>
            {on.every((p) => post.nets[p].status !== 'envoi') && !busy && (
              <button className="link" onClick={cancelSchedule}>
                {t('Annuler la programmation', 'Cancel scheduling')}
              </button>
            )}
          </div>
        )}
        {on.includes('tiktok') && (ready.includes('tiktok') || post.nets.tiktok.status === 'programmé') && !busy && <TikTokDeclaration o={post.tiktok} />}
        {progress !== null && (
          <div className="progress">
            <div style={{ width: `${progress}%` }} />
            <span>{t('Envoi de la vidéo…', 'Uploading video…')} {progress}%</span>
          </div>
        )}
        {busy && progress === null && <p className="muted">{t('Publication en cours, ne ferme pas la page…', 'Posting, do not close this page…')}</p>}
        {allDone && <p className="yay">{t('Tout est en ligne ! 🎉', 'Everything is live! 🎉')}</p>}
        {error && <p className="error">{error}</p>}
      </div>

      {on.map((p) => {
        const n = post.nets[p]
        return (
          <div className="card net-status" key={p}>
            <div className="recap-head">
              <NetBadge p={p} /> <b>{INFO[p].name}</b>
              <span className={`pill ${n.status}`}>{connected(p) || n.status === 'publié' ? STATUS_LABEL[n.status] : t('Non connecté', 'Not connected')}</span>
            </div>
            {n.message && <p className={n.status === 'erreur' ? 'error small' : 'hint'}>{n.message}</p>}
            <div className="row wrap">
              {n.url && (
                <a className="btn small" href={n.url} target="_blank" rel="noreferrer">
                  {t('Voir la publication', 'View post')}
                </a>
              )}
              {n.status === 'erreur' && !busy && connected(p) && (
                <button className="btn small primary" onClick={() => send([p])}>
                  {t('Réessayer', 'Retry')}
                </button>
              )}
            </div>
            <details>
              <summary>{t('Mode manuel (secours)', 'Manual mode (fallback)')}</summary>
              <div className="row wrap">
                <CopyButton text={p === 'youtube' ? `${n.title}\n\n${n.text}` : n.text} />
                <a className="btn small" href={INFO[p].open} target="_blank" rel="noreferrer">
                  {t('Ouvrir', 'Open')} {INFO[p].name}
                </a>
                {n.status !== 'publié' && (
                  <button className="btn small" onClick={() => patch(p, { status: 'publié', message: undefined })}>
                    {t('Marquer publié ✔', 'Mark as posted ✔')}
                  </button>
                )}
              </div>
            </details>
          </div>
        )
      })}

      <button className="btn" onClick={onNew}>
        {t('+ Nouvelle publication', '+ New post')}
      </button>
    </section>
  )
}

const fmtDate = (ms: number) =>
  new Date(ms).toLocaleString(EN ? 'en-US' : 'fr-FR', { weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })

/** Choix de la date et de l'heure d'un envoi programmé. */
function ScheduleBox({ onSchedule }: { onSchedule: (at: number) => void }) {
  const [open, setOpen] = useState(false)
  const pad = (n: number) => String(n).padStart(2, '0')
  const local = (d: Date) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`
  const [value, setValue] = useState(() => {
    const d = new Date(Date.now() + 3600_000)
    d.setMinutes(Math.ceil(d.getMinutes() / 5) * 5, 0, 0)
    return local(d)
  })
  const at = value ? new Date(value).getTime() : NaN
  const valid = Number.isFinite(at) && at > Date.now() - 60_000
  if (!open)
    return (
      <button className="btn sched-btn" onClick={() => setOpen(true)}>
        ⏰ {t('Programmer l’envoi', 'Schedule post')}
      </button>
    )
  return (
    <div className="sched-box">
      <label>{t('Publier le', 'Post on')}</label>
      <input type="datetime-local" value={value} min={local(new Date())} onChange={(e) => setValue(e.target.value)} />
      <div className="row">
        <button className="btn small" onClick={() => setOpen(false)}>
          {t('Annuler', 'Cancel')}
        </button>
        <button className="btn small primary" disabled={!valid} onClick={() => onSchedule(at)}>
          {t('Programmer', 'Schedule')}
        </button>
      </div>
      {!valid && value && <p className="hint over">{t('Choisis une heure dans le futur.', 'Pick a time in the future.')}</p>}
    </div>
  )
}

const PRIVACY_LABEL: Record<string, string> = {
  PUBLIC_TO_EVERYONE: t('Tout le monde', 'Everyone'),
  MUTUAL_FOLLOW_FRIENDS: t('Amis', 'Friends'),
  FOLLOWER_OF_CREATOR: t('Abonnés', 'Followers'),
  SELF_ONLY: t('Moi uniquement', 'Only me'),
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

  if (!connected) return <p className="hint">{t('Connecte TikTok (onglet Comptes) pour régler la publication.', 'Connect TikTok (Accounts tab) to set up the post.')}</p>
  if (err) return <p className="error small">{err}</p>
  if (!info) return <p className="hint">{t('Chargement du compte TikTok…', 'Loading TikTok account…')}</p>

  const set = (patch: Partial<TikTokOptions>) => onChange({ ...o, ...patch })
  const allowed = (v: string) => info.audited || v === 'SELF_ONLY'
  const tooLong = duration && duration > info.max_video_post_duration_sec

  return (
    <div className="tt">
      <div className="tt-who">
        {info.creator_avatar_url && <img src={info.creator_avatar_url} alt="" />}
        <span>
          {t('Publier sur', 'Post to')} <b>{info.creator_nickname}</b>
          {info.creator_username && <span className="muted"> @{info.creator_username}</span>}
        </span>
      </div>
      {tooLong && (
        <p className="error small">
          {t(`Vidéo trop longue pour ce compte : ${Math.round(duration!)} s (maximum ${info.max_video_post_duration_sec} s).`, `Video too long for this account: ${Math.round(duration!)} s (maximum ${info.max_video_post_duration_sec} s).`)}
        </p>
      )}
      <label>{t('Qui peut voir cette vidéo ?', 'Who can view this video?')}</label>
      <select value={o.privacy} onChange={(e) => set({ privacy: e.target.value })}>
        <option value="" disabled>
          {t('Choisis…', 'Choose…')}
        </option>
        {info.privacy_level_options.map((v) => (
          <option key={v} value={v} disabled={!allowed(v) || (v === 'SELF_ONLY' && o.commercial && o.brandedContent)}>
            {PRIVACY_LABEL[v] ?? v}
            {!allowed(v) ? t(' · bientôt 🔜', ' · soon 🔜') : ''}
            {v === 'SELF_ONLY' && o.commercial && o.brandedContent ? t(' (impossible pour un partenariat)', ' (not allowed for branded content)') : ''}
          </option>
        ))}
      </select>
      {info.privacy_level_options.some((v) => !allowed(v)) && (
        <p className="soon-note">
          <span className="soon">{t('Bientôt', 'Soon')}</span> {t('Publication publique : ça arrive ! En attendant, tes vidéos TikTok sont en « Moi uniquement ».', 'Public posting is coming soon! Until then, your TikTok videos are posted as “Only me”.')}
        </p>
      )}
      <label>{t('Autoriser les utilisateurs à', 'Allow users to')}</label>
      <div className="row wrap">
        <label className={'check' + (info.comment_disabled ? ' dis' : '')}>
          <input type="checkbox" disabled={info.comment_disabled} checked={o.allowComment && !info.comment_disabled} onChange={(e) => set({ allowComment: e.target.checked })} />
          {t('Commenter', 'Comment')}
        </label>
        <label className={'check' + (info.duet_disabled ? ' dis' : '')}>
          <input type="checkbox" disabled={info.duet_disabled} checked={o.allowDuet && !info.duet_disabled} onChange={(e) => set({ allowDuet: e.target.checked })} />
          {t('Duo', 'Duet')}
        </label>
        <label className={'check' + (info.stitch_disabled ? ' dis' : '')}>
          <input type="checkbox" disabled={info.stitch_disabled} checked={o.allowStitch && !info.stitch_disabled} onChange={(e) => set({ allowStitch: e.target.checked })} />
          {t('Collage', 'Stitch')}
        </label>
      </div>
      <label className="check">
        <input
          type="checkbox"
          checked={o.commercial}
          onChange={(e) => set({ commercial: e.target.checked, yourBrand: false, brandedContent: false })}
        />
        {t('Contenu commercial (pub, marque, partenariat)', 'Disclose commercial content (ads, brand, partnership)')}
      </label>
      {o.commercial && (
        <div className="tt-sub">
          <label className="check">
            <input type="checkbox" checked={o.yourBrand} onChange={(e) => set({ yourBrand: e.target.checked })} />
            {t('Ta marque (tu fais la promo de ta propre activité)', 'Your brand (you are promoting yourself or your own business)')}
          </label>
          <label className="check">
            <input
              type="checkbox"
              checked={o.brandedContent}
              onChange={(e) =>
                set({ brandedContent: e.target.checked, privacy: e.target.checked && o.privacy === 'SELF_ONLY' ? '' : o.privacy })
              }
            />
            {t('Contenu sponsorisé (partenariat avec une marque)', 'Branded content (you are promoting another brand)')}
          </label>
          {(o.yourBrand || o.brandedContent) && (
            <p className="hint">
              {o.brandedContent
                ? t('Ta vidéo sera étiquetée « Partenariat rémunéré ».', 'Your video will be labeled “Paid partnership”.')
                : t('Ta vidéo sera étiquetée « Contenu promotionnel ».', 'Your video will be labeled “Promotional content”.')}
            </p>
          )}
          {!o.yourBrand && !o.brandedContent && <p className="hint over">{t('Choisis au moins une option.', 'Choose at least one option.')}</p>}
        </div>
      )}
    </div>
  )
}

function TikTokDeclaration({ o }: { o?: TikTokOptions }) {
  const branded = o?.commercial && o.brandedContent
  return (
    <p className="hint">
      {t('En publiant sur TikTok, tu acceptes la', 'By posting, you agree to TikTok’s')}{' '}
      {branded && (
        <>
          <a href="https://www.tiktok.com/legal/page/global/bc-policy/en" target="_blank" rel="noreferrer">
            {t('Politique relative au contenu de marque', 'Branded Content Policy')}
          </a>{' '}
          {t('et la', 'and')}{' '}
        </>
      )}
      <a href="https://www.tiktok.com/legal/page/global/music-usage-confirmation/en" target="_blank" rel="noreferrer">
        {t('Confirmation d’utilisation de la musique', 'Music Usage Confirmation')}
      </a>
      {t(' de TikTok.', '.')}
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
      {ok ? t('Copié !', 'Copied!') : t('Copier la légende', 'Copy caption')}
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
        <p className="muted">{t('Pas encore de publication.', 'No posts yet.')}</p>
        <button className="btn primary" onClick={onNew}>
          {t('Créer ma première publication', 'Create my first post')}
        </button>
      </div>
    )
  return (
    <section className="stack">
      {list.map((p) => (
        <div className="card hist" key={p.id}>
          {p.thumb ? <img src={p.thumb} alt="" /> : <div className="ph">🎬</div>}
          <div className="hist-body" onClick={() => onOpen(p)}>
            <p className="title">{p.caption.split('\n')[0] || p.fileName || t('Sans titre', 'Untitled')}</p>
            <p className="muted small">{new Date(p.createdAt).toLocaleString(EN ? 'en-US' : 'fr-FR')}</p>
            <div className="row wrap">
              {PLATFORMS.filter((x) => p.nets[x].on).map((x) => (
                <span key={x} className={`pill ${p.nets[x].status}`}>
                  {INFO[x].icon} {STATUS_LABEL[p.nets[x].status]}
                </span>
              ))}
            </div>
          </div>
          <button className="link" aria-label={t('Supprimer', 'Delete')} onClick={() => window.confirm(t('Supprimer de l’historique ?', 'Remove from history?')) && onDelete(p.id)}>
            ✕
          </button>
        </div>
      ))}
    </section>
  )
}
