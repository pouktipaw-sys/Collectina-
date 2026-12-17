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
  newPost,
  problems,
  removeFromHistory,
  saveToHistory,
  type NetState,
  type NetStatus,
  type Platform,
  type Post,
} from './model'

type View = 'edit' | 'history'
type Step = 1 | 2 | 3 | 4

const STATUS_LABEL: Record<NetStatus, string> = {
  brouillon: 'Brouillon',
  validé: 'Validé',
  envoi: 'En cours…',
  programmé: 'Programmé',
  publié: 'Publié ✅',
  erreur: 'Erreur ❌',
}

export default function App() {
  const [authed, setAuthed] = useState(false)
  const [config, setConfig] = useState<api.Check | null>(null)
  const [view, setView] = useState<View>('edit')
  const [post, setPost] = useState<Post>(newPost)
  const [step, setStep] = useState<Step>(1)
  const [history, setHistory] = useState<Post[]>(loadHistory)

  useEffect(() => {
    if (!api.getPassword()) return
    api
      .check()
      .then((c) => {
        setConfig(c)
        setAuthed(true)
      })
      .catch(() => api.clearPassword())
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

  if (!authed) return <Login onOk={(c) => (setConfig(c), setAuthed(true))} />

  return (
    <div className="app">
      <header className="top">
        <h1>
          Collectina <span>Post</span>
        </h1>
        <nav>
          <button className={view === 'edit' ? 'tab on' : 'tab'} onClick={() => setView('edit')}>
            Publier
          </button>
          <button className={view === 'history' ? 'tab on' : 'tab'} onClick={() => setView('history')}>
            Historique
          </button>
        </nav>
      </header>

      {config && (!config.uploadPostKey || !config.uploadPostUser || !config.blob) && <ConfigWarning c={config} />}

      {view === 'history' ? (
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
        <Editor
          post={post}
          step={step}
          setStep={setStep}
          update={persist}
          onNew={() => {
            setPost(newPost())
            setStep(1)
          }}
        />
      )}
    </div>
  )
}

/* ---------------- Connexion ---------------- */

function Login({ onOk }: { onOk: (c: api.Check) => void }) {
  const [pw, setPw] = useState('')
  const [err, setErr] = useState('')
  const [busy, setBusy] = useState(false)
  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    setBusy(true)
    setErr('')
    api.setPassword(pw)
    try {
      onOk(await api.check())
    } catch (x) {
      api.clearPassword()
      setErr((x as Error).message)
    } finally {
      setBusy(false)
    }
  }
  return (
    <div className="app login">
      <h1 className="big">
        Collectina <span>Post</span>
      </h1>
      <p className="muted">Une vidéo, trois réseaux, un clic 🎀</p>
      <form className="card" onSubmit={submit}>
        <label>Mot de passe de l’app</label>
        <input type="password" value={pw} onChange={(e) => setPw(e.target.value)} autoFocus />
        {err && <p className="error">{err}</p>}
        <button className="btn primary" disabled={!pw || busy}>
          {busy ? 'Vérification…' : 'Entrer'}
        </button>
      </form>
    </div>
  )
}

function ConfigWarning({ c }: { c: api.Check }) {
  return (
    <div className="card warn">
      <b>Réglages à terminer sur Vercel</b> (Settings → Environment Variables) :
      <ul>
        {!c.uploadPostKey && <li>UPLOAD_POST_API_KEY : ta clé API Upload-Post</li>}
        {!c.uploadPostUser && <li>UPLOAD_POST_USER : ton nom de profil Upload-Post</li>}
        {!c.blob && <li>Stockage Blob non relié au projet</li>}
      </ul>
      Le mode manuel (copier / ouvrir) fonctionne quand même.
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
  onNew: () => void
}

function Editor({ post, step, setStep, update, onNew }: EditorProps) {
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
    const thumb = await makeThumb(file)
    if (postRef.current.id === postId) update({ ...postRef.current, thumb })
  }

  const setText = (caption: string, hashtags: string) => update(autofill({ ...post, caption, hashtags }))

  return (
    <main>
      <Steps step={step} setStep={setStep} validated={post.validated} />

      {step === 1 && (
        <section className="stack">
          <VideoPicker preview={preview} post={post} onPick={pick} />
          <div className="card">
            <label>Légende principale</label>
            <textarea
              rows={4}
              placeholder="Ex : J’ai enfin eu mon Nymphali gradé 10 ! 💖"
              value={post.caption}
              onChange={(e) => setText(e.target.value, post.hashtags)}
            />
            <label>Hashtags</label>
            <input
              placeholder="pokemon nymphali cartespokemon"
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
          <Publication post={post} update={update} file={fileRef.current?.postId === post.id ? fileRef.current.file : null} onNew={onNew} />
        </>
      )}
    </main>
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

function NetCard({ p, n, onChange, onReset }: { p: Platform; n: NetState; onChange: (n: NetState) => void; onReset: () => void }) {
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
        </>
      )}
    </div>
  )
}

function Validation({
  post,
  update,
  onBack,
  onValidate,
}: {
  post: Post
  update: (p: Post) => void
  onBack: () => void
  onValidate: () => void
}) {
  const issues = problems(post)
  const [schedule, setSchedule] = useState(Boolean(post.scheduledDate))
  return (
    <section className="stack">
      <h2>Récap avant validation</h2>
      {PLATFORMS.filter((p) => post.nets[p].on).map((p) => (
        <div className="card recap" key={p}>
          <div className="recap-head">
            <NetBadge p={p} /> <b>{INFO[p].name}</b>
          </div>
          {p === 'youtube' && <p className="title">{post.nets[p].title}</p>}
          <p className="pre">{post.nets[p].text || <i className="muted">(vide)</i>}</p>
        </div>
      ))}
      <div className="card">
        <label className="check">
          <input
            type="checkbox"
            checked={schedule}
            onChange={(e) => {
              setSchedule(e.target.checked)
              if (!e.target.checked) update({ ...post, scheduledDate: undefined })
            }}
          />
          Programmer pour plus tard
        </label>
        {schedule && (
          <input
            type="datetime-local"
            value={post.scheduledDate || ''}
            onChange={(e) => update({ ...post, scheduledDate: e.target.value || undefined })}
          />
        )}
      </div>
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

function Publication({ post, update, file, onNew }: { post: Post; update: (p: Post) => void; file: File | null; onNew: () => void }) {
  const [progress, setProgress] = useState<number | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const postRef = useRef(post)
  postRef.current = post

  const on = PLATFORMS.filter((p) => post.nets[p].on)
  const pending = on.filter((p) => ['envoi', 'programmé'].includes(post.nets[p].status) && (post.nets[p].requestId || post.nets[p].jobId))

  // Suivi en direct : on interroge Upload-Post toutes les 8 s tant qu'un envoi est en cours.
  useEffect(() => {
    if (!pending.some((p) => post.nets[p].status === 'envoi')) return
    const t = setInterval(() => void refresh(), 8000)
    return () => clearInterval(t)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [pending.join(), post.nets.tiktok.status, post.nets.instagram.status, post.nets.youtube.status])

  const applyResults = (base: Post, targets: Platform[], raw: unknown, final: boolean): Post => {
    const results = api.normalizeResults(raw)
    const nets = { ...base.nets }
    for (const p of targets) {
      const r = results.find((x) => x.platform === p)
      if (r) nets[p] = { ...nets[p], status: r.success ? 'publié' : 'erreur', message: r.success ? undefined : r.message, url: r.url }
      else if (final) nets[p] = { ...nets[p], status: 'erreur', message: 'Pas de résultat pour ce réseau.' }
    }
    return { ...base, nets }
  }

  const refresh = async () => {
    const cur = postRef.current
    const groups = new Map<string, Platform[]>()
    for (const p of PLATFORMS) {
      const n = cur.nets[p]
      if (!n.on || !['envoi', 'programmé'].includes(n.status)) continue
      const k = n.jobId ? `job:${n.jobId}` : n.requestId ? `req:${n.requestId}` : ''
      if (k) groups.set(k, [...(groups.get(k) || []), p])
    }
    let next = cur
    for (const [k, targets] of groups) {
      const [kind, id] = [k.slice(0, 3), k.slice(4)]
      try {
        const s = await api.getStatus(kind === 'job' ? { jobId: id } : { requestId: id }, cur.videoUrl)
        const final = ['completed', 'failed'].includes(s.status)
        const hasResults = api.normalizeResults(s.results).length > 0
        if (final || hasResults) next = applyResults(next, targets, s.results, final)
      } catch (x) {
        if ((x as { status?: number }).status === 404 && kind === 'job') continue // pas encore parti
        setError((x as Error).message)
      }
    }
    if (next !== cur) update(next)
  }

  const send = async (targets: Platform[]) => {
    const names = targets.map((p) => INFO[p].name).join(', ')
    const when = post.scheduledDate ? ` le ${new Date(post.scheduledDate).toLocaleString('fr-FR')}` : ' maintenant'
    if (!window.confirm(`Publier${when} sur ${names} ?`)) return
    setBusy(true)
    setError('')
    let cur = postRef.current
    try {
      let videoUrl = cur.videoUrl
      if (!videoUrl) {
        if (!file) throw new Error('Choisis à nouveau la vidéo ci-dessus pour l’envoyer.')
        setProgress(0)
        videoUrl = await api.uploadVideo(file, (pct) => setProgress(Math.round(pct)))
        cur = { ...cur, videoUrl }
        update(cur)
      }
      const requestId = crypto.randomUUID()
      const nets = { ...cur.nets }
      for (const p of targets) nets[p] = { ...nets[p], status: 'envoi', message: undefined }
      cur = { ...cur, nets }
      update(cur)

      const out = await api.publish({
        requestId,
        videoUrl,
        platforms: targets,
        tiktokCaption: cur.nets.tiktok.text,
        instagramCaption: cur.nets.instagram.text,
        youtubeTitle: cur.nets.youtube.title,
        youtubeDescription: cur.nets.youtube.text,
        scheduledDate: cur.scheduledDate ? `${cur.scheduledDate}:00` : undefined,
        timezone: Intl.DateTimeFormat().resolvedOptions().timeZone,
      })
      const status: NetStatus = out.jobId ? 'programmé' : 'envoi'
      const nets2 = { ...cur.nets }
      for (const p of targets)
        nets2[p] = { ...nets2[p], status, requestId: out.requestId, jobId: out.jobId || undefined }
      cur = { ...cur, nets: nets2 }
      if (out.results) cur = applyResults(cur, targets, out.results, false)
      update(cur)
    } catch (x) {
      setError((x as Error).message)
      const nets = { ...cur.nets }
      for (const p of targets)
        if (nets[p].status === 'envoi') nets[p] = { ...nets[p], status: 'erreur', message: (x as Error).message }
      update({ ...cur, nets })
    } finally {
      setBusy(false)
      setProgress(null)
    }
  }

  const ready = on.filter((p) => ['validé', 'erreur'].includes(post.nets[p].status))
  const allDone = on.every((p) => post.nets[p].status === 'publié')

  return (
    <section className="stack">
      <div className="card center">
        {post.thumb && <img className="thumb" src={post.thumb} alt="" />}
        {ready.length > 0 && !busy && (
          <button className="btn primary huge" onClick={() => send(ready)}>
            🚀 {post.scheduledDate ? 'Programmer partout' : 'Publier partout'}
          </button>
        )}
        {progress !== null && (
          <div className="progress">
            <div style={{ width: `${progress}%` }} />
            <span>Envoi de la vidéo… {progress}%</span>
          </div>
        )}
        {busy && progress === null && <p className="muted">Envoi à Upload-Post…</p>}
        {post.scheduledDate && <p className="muted">Prévu le {new Date(post.scheduledDate).toLocaleString('fr-FR')}</p>}
        {allDone && <p className="yay">Tout est en ligne ! 🎉</p>}
        {error && <p className="error">{error}</p>}
      </div>

      {on.map((p) => {
        const n = post.nets[p]
        return (
          <div className="card net-status" key={p}>
            <div className="recap-head">
              <NetBadge p={p} /> <b>{INFO[p].name}</b>
              <span className={`pill ${n.status}`}>{STATUS_LABEL[n.status]}</span>
            </div>
            {n.message && <p className="error small">{n.message}</p>}
            <div className="row wrap">
              {n.url && (
                <a className="btn small" href={n.url} target="_blank" rel="noreferrer">
                  Voir la publication
                </a>
              )}
              {n.status === 'erreur' && !busy && (
                <button className="btn small primary" onClick={() => send([p])}>
                  Réessayer
                </button>
              )}
              {['envoi', 'programmé'].includes(n.status) && (
                <button className="btn small" onClick={() => void refresh()}>
                  Actualiser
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
                  <button
                    className="btn small"
                    onClick={() => update({ ...post, nets: { ...post.nets, [p]: { ...n, status: 'publié', message: undefined } } })}
                  >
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
