import { marked } from 'marked'
import guide from '../GUIDE.md?raw'
import confidentialite from './pages/confidentialite.md?raw'
import conditions from './pages/conditions.md?raw'

export const DOCS: Record<string, string> = {
  '/guide': guide,
  '/confidentialite': confidentialite,
  '/conditions': conditions,
}

// Pages publiques (lisibles sans mot de passe, exigées par TikTok, Meta et Google).
export default function Doc({ path }: { path: string }) {
  const html = marked.parse(DOCS[path], { async: false }) as string
  return (
    <div className="app">
      <header className="top">
        <h1>
          <a href="/" style={{ color: 'inherit', textDecoration: 'none' }}>
            Collectina <span>Post</span>
          </a>
        </h1>
      </header>
      <article className="card doc" dangerouslySetInnerHTML={{ __html: html }} />
    </div>
  )
}
