// Après « vite build » : écrit des pages HTML lisibles sans JavaScript (exigé par les vérifs TikTok/Meta/Google).
// - dist/index.html : page d'accueil en anglais pré-affichée (React la remplace au chargement)
// - dist/<page>/index.html : guide, conditions, confidentialité, terms, privacy
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs'
import { marked } from 'marked'

const shell = readFileSync('dist/index.html', 'utf8')
const fill = (html, title) =>
  shell.replace('<div id="root"></div>', `<div id="root">${html}</div>`).replace(/<title>[^<]*<\/title>/, `<title>${title}</title>`)
const logo = `<a href="/" style="text-decoration:none"><h1 class="logo"><img class="logo-mark" src="/logo-192.png" alt="" />crossloader</h1></a>`
const legal = `<p class="legal"><a href="/terms">Terms of Service</a> · <a href="/privacy">Privacy Policy</a> · <a href="/conditions">Conditions</a> · <a href="/confidentialite">Confidentialité</a></p>`

const home = `<div class="app login">
<h1 class="logo big"><img class="logo-mark" src="/logo-192.png" alt="" />crossloader</h1>
<p class="tagline">Publish your video to TikTok, Instagram Reels and YouTube Shorts in one click.</p>
<div class="card">
<h2>How it works</h2>
<ol>
<li><b>Create an account</b> with your e-mail address.</li>
<li><b>Connect your accounts</b> with the official TikTok, Instagram and YouTube log-in pages.</li>
<li><b>Upload one video</b>, write a caption for each network, choose the privacy settings and a cover.</li>
<li><b>Review and confirm</b>: crossloader posts the video to each network through their official APIs.</li>
</ol>
<p>Nothing is ever posted without your explicit confirmation. You can disconnect any account at any time.</p>
<p><a class="btn primary" href="/">Sign up or log in</a></p>
</div>
${legal}
</div>`
writeFileSync('dist/index.html', fill(home, 'crossloader — publish everywhere in one click'))

const pages = {
  guide: '../GUIDE.md', conditions: 'src/pages/conditions.md', confidentialite: 'src/pages/confidentialite.md',
  terms: 'src/pages/terms.md', privacy: 'src/pages/privacy.md',
}
for (const [route, file] of Object.entries(pages)) {
  const md = readFileSync(route === 'guide' ? 'GUIDE.md' : file, 'utf8')
  const title = md.match(/^# (.*)$/m)?.[1] ?? 'crossloader'
  const html = `<div class="app"><header class="top">${logo}</header><article class="card doc">${marked.parse(md)}</article>${legal}</div>`
  mkdirSync(`dist/${route}`, { recursive: true })
  writeFileSync(`dist/${route}/index.html`, fill(html, title))
}
console.log('pages statiques écrites')
