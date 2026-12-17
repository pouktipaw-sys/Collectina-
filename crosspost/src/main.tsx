import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import '@fontsource/fredoka/400.css'
import '@fontsource/fredoka/600.css'
import '@fontsource/luckiest-guy/400.css'
import './styles.css'
import App from './App'
import Doc, { DOCS } from './Doc'

const path = location.pathname.replace(/\/$/, '')

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    {DOCS[path] ? <Doc path={path} /> : <App />}
  </StrictMode>,
)
