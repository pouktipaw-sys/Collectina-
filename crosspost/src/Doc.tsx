import { marked } from 'marked'
import guide from '../GUIDE.md?raw'
import confidentialite from './pages/confidentialite.md?raw'
import conditions from './pages/conditions.md?raw'
import terms from './pages/terms.md?raw'
import privacy from './pages/privacy.md?raw'

export const DOCS: Record<string, string> = {
  '/guide': guide,
  '/confidentialite': confidentialite,
  '/conditions': conditions,
  '/terms': terms,
  '/privacy': privacy,
}

// Pages publiques (lisibles sans mot de passe, exigées par TikTok, Meta et Google).
export default function Doc({ path }: { path: string }) {
  const html = marked.parse(DOCS[path], { async: false }) as string
  return (
    <div className="app">
      <header className="top">
        <a href="/" style={{ textDecoration: 'none' }}>
          <div className="logo">
            <img className="logo-mark" src="/logo-192.png" alt="" width={30} height={30} />crossloader
          </div>
        </a>
      </header>
      <article className="card doc" dangerouslySetInnerHTML={{ __html: html }} />
    </div>
  )
}
