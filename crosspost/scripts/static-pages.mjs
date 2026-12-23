// Après « vite build » : écrit des pages HTML lisibles sans JavaScript (vérifs TikTok/Meta/Google et référencement).
// - / (anglais) et /fr (français) : accueil pré-affiché, React le remplace au chargement (textes : src/landing.json)
// - /<page> : guide, conditions, confidentialite, terms, privacy
// - 404.html, robots.txt, sitemap.xml
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs'
import { marked } from 'marked'

const SITE = 'https://crossloader.online'
const landing = JSON.parse(readFileSync('src/landing.json', 'utf8'))
const shell = readFileSync('dist/index.html', 'utf8')
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')

/** Remplace une fois, et arrête le build si le repère a disparu d'index.html. */
const swap = (html, pattern, value) => {
  if (!pattern.test(html)) throw new Error(`static-pages : ${pattern} introuvable dans index.html`)
  return html.replace(pattern, () => value)
}

/** alternates : { en: '/…', fr: '/…' } ; noindex : page hors des moteurs de recherche. */
function page({ body, title, description, lang, path, alternates, noindex, jsonld }) {
  const head = [`<title>${esc(title)}</title>`]
  if (description) head.push(`<meta name="description" content="${esc(description)}" />`)
  if (noindex) head.push('<meta name="robots" content="noindex" />')
  else {
    const url = SITE + path
    head.push(`<link rel="canonical" href="${url}" />`)
    for (const [l, p] of Object.entries(alternates)) head.push(`<link rel="alternate" hreflang="${l}" href="${SITE + p}" />`)
    head.push(`<link rel="alternate" hreflang="x-default" href="${SITE + alternates.en}" />`)
    const og = {
      'og:type': 'website', 'og:site_name': 'crossloader', 'og:title': title, 'og:description': description, 'og:url': url,
      'og:locale': lang === 'fr' ? 'fr_FR' : 'en_US', 'og:image': `${SITE}/og.png`, 'og:image:width': '1200', 'og:image:height': '630',
      'og:image:alt': 'crossloader',
    }
    for (const [k, v] of Object.entries(og)) head.push(`<meta property="${k}" content="${esc(v)}" />`)
    head.push('<meta name="twitter:card" content="summary_large_image" />')
  }
  if (jsonld) head.push(`<script type="application/ld+json">${JSON.stringify(jsonld).replace(/</g, '\\u003c')}</script>`)
  let html = swap(shell, /<html lang="[^"]*">/, `<html lang="${lang}">`)
  html = swap(html, /\s*<meta name="description"[^>]*>/, '')
  html = swap(html, /<title>[^<]*<\/title>/, head.join('\n    '))
  return swap(html, /<div id="root"><\/div>/, `<div id="root">${body}</div>`)
}
const write = (route, html) => {
  mkdirSync(`dist/${route}`, { recursive: true })
  writeFileSync(`dist/${route}/index.html`, html)
}

const mark = '<img class="logo-mark" src="/logo-192.png" alt="" width="30" height="30" />crossloader'
const logo = `<a href="/" style="text-decoration:none"><div class="logo">${mark}</div></a>`
const legal = `<p class="legal"><a href="/terms">Terms of Service</a> · <a href="/privacy">Privacy Policy</a> · <a href="/conditions">Conditions</a> · <a href="/confidentialite">Confidentialité</a></p>`

const homes = { en: landing.en.path, fr: landing.fr.path }
for (const [lang, t] of Object.entries(landing)) {
  const other = lang === 'en' ? 'fr' : 'en'
  const body = `<div class="app login">
<div class="logo big">${mark}</div>
<h1 class="tagline">${esc(t.tagline)}</h1>
<div class="card how">
<h2>${esc(t.howTitle)}</h2>
<ol>
${t.how.map((x) => `<li>${esc(x)}</li>`).join('\n')}
</ol>
<p class="hint">${esc(t.howNote)}</p>
<p><a class="btn primary" href="${t.path}">${esc(t.cta)}</a></p>
</div>
<div class="card faq">
<h2>${esc(t.faqTitle)}</h2>
${t.faq.map((f) => `<div><h3>${esc(f.q)}</h3><p>${esc(f.a)}</p></div>`).join('\n')}
</div>
<p class="legal"><a href="${homes[other]}" hreflang="${other}">${esc(t.other)}</a></p>
${legal}
</div>`
  const jsonld = {
    '@context': 'https://schema.org',
    '@graph': [
      { '@type': 'WebSite', '@id': `${SITE}/#website`, name: 'crossloader', url: `${SITE}/`, inLanguage: ['en', 'fr'] },
      {
        '@type': 'WebApplication', '@id': `${SITE}/#app`, name: 'crossloader', url: `${SITE}/`, description: t.description,
        applicationCategory: 'MultimediaApplication', operatingSystem: 'Web', image: `${SITE}/logo-crossloader-1024.png`,
      },
    ],
  }
  const html = page({ body, title: t.title, description: t.description, lang, path: t.path, alternates: homes, jsonld })
  if (t.path === '/') writeFileSync('dist/index.html', html)
  else write(t.path.slice(1), html)
}

const termsAlt = { en: '/terms', fr: '/conditions' }
const privacyAlt = { en: '/privacy', fr: '/confidentialite' }
const docs = {
  // Guide d'administration : lisible, mais inutile dans les résultats de recherche.
  guide: { file: 'GUIDE.md', lang: 'fr', noindex: true },
  terms: { lang: 'en', alternates: termsAlt, description: 'Terms of Service for crossloader, the tool that posts your videos to TikTok, Instagram and YouTube.' },
  conditions: { lang: 'fr', alternates: termsAlt, description: 'Conditions d’utilisation de crossloader, l’outil qui publie tes vidéos sur TikTok, Instagram et YouTube.' },
  privacy: { lang: 'en', alternates: privacyAlt, description: 'What data crossloader uses to post your videos, how it is protected and how to delete it.' },
  confidentialite: { lang: 'fr', alternates: privacyAlt, description: 'Les données utilisées par crossloader pour publier tes vidéos, leur protection et leur suppression.' },
}
for (const [route, d] of Object.entries(docs)) {
  const md = readFileSync(d.file ?? `src/pages/${route}.md`, 'utf8')
  const title = md.match(/^# (.*)$/m)?.[1] ?? 'crossloader'
  const body = `<div class="app"><header class="top">${logo}</header><article class="card doc">${marked.parse(md)}</article>${legal}</div>`
  write(route, page({ ...d, body, title, path: `/${route}` }))
}

// 404 : sans le script de l'appli, sinon React afficherait l'accueil à la place du message.
const notFound = page({
  lang: 'en', noindex: true, title: 'Page not found — crossloader',
  body: `<div class="app"><header class="top">${logo}</header><div class="card center"><h1>Page not found</h1><p lang="fr">Cette page n’existe pas.</p><p><a class="btn primary" href="/">crossloader.online</a></p></div></div>`,
})
writeFileSync('dist/404.html', swap(notFound, /\s*<script type="module"[^>]*><\/script>/, ''))

writeFileSync('dist/robots.txt', `User-agent: *\nDisallow: /api/\n\nSitemap: ${SITE}/sitemap.xml\n`)
const urls = [homes, termsAlt, privacyAlt].flatMap((alt) =>
  Object.values(alt).map((p) => {
    const links = Object.entries({ ...alt, 'x-default': alt.en })
      .map(([l, q]) => `    <xhtml:link rel="alternate" hreflang="${l}" href="${SITE + q}"/>`)
      .join('\n')
    return `  <url>\n    <loc>${SITE + p}</loc>\n${links}\n  </url>`
  }),
)
writeFileSync(
  'dist/sitemap.xml',
  `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n${urls.join('\n')}\n</urlset>\n`,
)
console.log('pages statiques écrites')
