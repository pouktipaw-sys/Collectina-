import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import '@fontsource-variable/inter'
import './styles.css'
import App from './App'
import Doc, { DOCS } from './Doc'

const path = location.pathname.replace(/\/$/, '')

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    {DOCS[path] ? <Doc path={path} /> : <App />}
  </StrictMode>,
)
