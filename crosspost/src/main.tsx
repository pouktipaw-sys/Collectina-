import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import '@fontsource-variable/inter'
import './styles.css'
import App from './App'
import Doc, { DOCS } from './Doc'

const path = location.pathname.replace(/\/$/, '')

// Compteur de visites (console Morjex) : chemin de la page seulement, sans cookie de suivi.
if (!navigator.webdriver) {
  const body = new Blob([JSON.stringify({ path: location.pathname })], { type: 'application/json' })
  if (!navigator.sendBeacon?.('/api/morjex/visit', body)) void fetch('/api/morjex/visit', { method: 'POST', body, keepalive: true }).catch(() => {})
}

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    {DOCS[path] ? <Doc path={path} /> : <App />}
  </StrictMode>,
)
