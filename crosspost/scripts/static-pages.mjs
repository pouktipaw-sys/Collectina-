// Après « vite build » : écrit des pages HTML lisibles sans JavaScript (exigé par les vérifs TikTok/Meta/Google).
// - dist/index.html : page d'accueil en anglais pré-affichée (React la remplace au chargement)
// - dist/<page>/index.html : guide, conditions, confidentialité, terms, privacy
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs'
import { marked } from 'marked'

const shell = readFileSync('dist/index.html', 'utf8')
const SITE = 'https://crossloader.online'
const esc = (t) => t.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;')
// Remplit la page : contenu, langue, titre, description, adresse canonique, aperçu réseaux sociaux, données structurées.
const fill = (html, { title, description, path, lang = 'en', alternates = [], noindex = false, jsonld = [] }) => {
  const url = SITE + path
  const head = [
    `<meta name="description" content="${esc(description)}" />`,
    path === '/' ? '<meta name="keywords" content="crossposting, cross-posting, cross post, multiposting, post to multiple platforms, upload once post everywhere, TikTok to Instagram Reels, Reels to YouTube Shorts, publier sur plusieurs réseaux, multidiffusion vidéo, crossloader" />' : '',
    `<link rel="canonical" href="${url}" />`,
    noindex ? '<meta name="robots" content="noindex, follow" />' : '',
    ...alternates.map(([l, h]) => `<link rel="alternate" hreflang="${l}" href="${SITE + h}" />`),
    '<meta property="og:type" content="website" />',
    '<meta property="og:site_name" content="crossloader" />',
    `<meta property="og:title" content="${esc(title)}" />`,
    `<meta property="og:description" content="${esc(description)}" />`,
    `<meta property="og:url" content="${url}" />`,
    `<meta property="og:image" content="${SITE}/og-image.png" />`,
    '<meta property="og:image:width" content="1200" /><meta property="og:image:height" content="630" />',
    `<meta property="og:locale" content="${lang === 'fr' ? 'fr_FR' : 'en_US'}" />`,
    '<meta name="twitter:card" content="summary_large_image" />',
    ...jsonld.map((j) => `<script type="application/ld+json">${JSON.stringify(j)}</script>`),
  ].filter(Boolean).join('\n    ')
  return shell
    .replace(/<html lang="[^"]*">/, `<html lang="${lang}">`)
    .replace(/\s*<meta name="description"[^>]*>/, '')
    .replace(/<title>[^<]*<\/title>/, `<title>${esc(title)}</title>\n    ${head}`)
    .replace('<div id="root"></div>', `<div id="root">${html}</div>`)
}
const logo = `<a href="/" style="text-decoration:none"><h1 class="logo"><img class="logo-mark" src="/logo-192.png" alt="" />crossloader</h1></a>`
const legal = `<p class="legal"><a href="/terms">Terms of Service</a> · <a href="/privacy">Privacy Policy</a> · <a href="/conditions">Conditions</a> · <a href="/confidentialite">Confidentialité</a></p>`

const faq = [
  ['What is crossloader?', 'crossloader is a crossposting web app that lets creators publish the same short video to TikTok, Instagram Reels and YouTube Shorts in one step, instead of uploading it three times.'],
  ['Does crossloader use the official APIs?', 'Yes. Accounts are connected through the official TikTok, Instagram (Meta) and YouTube (Google) log-in pages, and videos are posted through their official APIs. crossloader never asks for your social media passwords.'],
  ['Can I write a different caption for each network?', 'Yes. You write one main caption and hashtags, then adjust the caption, title and settings for TikTok, Instagram and YouTube before posting.'],
  ['Can I choose the cover image?', 'Yes. You can use the same cover photo everywhere or one per network, and pick the TikTok cover frame from the video.'],
  ['Can I share a TikTok to Instagram Reels and YouTube Shorts?', 'Yes. Upload your video once and crossloader posts it to TikTok, Instagram Reels and YouTube Shorts, so you can repost the same short video on every platform without downloading and re-uploading it.'],
  ['What is crossposting?', 'Crossposting (or cross-posting) means publishing the same content on several social networks. With crossloader you crosspost one short video to TikTok, Instagram Reels and YouTube Shorts at once, while keeping a caption and settings adapted to each platform.'],
  ['Is anything posted without my approval?', 'No. Nothing is ever posted without your explicit confirmation, and you can disconnect any account at any time.'],
]
const home = `<div class="app login">
<h1 class="logo big"><img class="logo-mark" src="/logo-192.png" alt="crossloader logo" width="56" height="56" />crossloader</h1>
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
<div class="card">
<h2>Crossposting made simple: cross-post short videos without re-uploading</h2>
<ul>
<li><b>TikTok</b>: caption, privacy level, comments, duet and stitch settings, commercial content disclosure.</li>
<li><b>Instagram Reels</b>: caption, hashtags and cover image.</li>
<li><b>YouTube Shorts</b>: title, description, Short or regular video, thumbnail.</li>
</ul>
</div>
<div class="card">
<h2>One upload, every platform</h2>
<p>crossloader is built for <b>crossposting</b> (also called cross-posting, cross posting or multiposting): you <b>upload a video once and post it everywhere</b>. Use it to <b>post to multiple platforms</b> at the same time, share a <b>TikTok to Instagram Reels</b>, turn your <b>Reels into YouTube Shorts</b>, or <b>publish the same video on TikTok, Instagram and YouTube</b> without re-uploading it three times.</p>
<p>Great for creators who want to <b>cross-post short videos</b>, <b>repost TikToks on Reels and Shorts</b> and grow on all short-form video platforms at once.</p>
</div>
<div class="card">
<h2>Frequently asked questions</h2>
${faq.map(([q, a]) => `<h3>${q}</h3>\n<p>${a}</p>`).join('\n')}
</div>
${legal}
</div>`
writeFileSync(
  'dist/index.html',
  fill(home, {
    title: 'crossloader: crossposting app for TikTok, Instagram Reels and YouTube Shorts',
    description: 'crossloader is a crossposting app: upload one short video and cross-post it to TikTok, Instagram Reels and YouTube Shorts in one click, with a caption, cover and settings for each network.',
    path: '/',
    jsonld: [
      { '@context': 'https://schema.org', '@type': 'WebApplication', name: 'crossloader', url: SITE + '/', applicationCategory: 'MultimediaApplication', operatingSystem: 'Web', description: 'Publish one short video to TikTok, Instagram Reels and YouTube Shorts in one click.' },
      { '@context': 'https://schema.org', '@type': 'FAQPage', mainEntity: faq.map(([q, a]) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: a } })) },
    ],
  }),
)

const pages = {
  guide: { file: '../GUIDE.md', lang: 'fr', noindex: true, description: 'Guide de configuration de crossloader pour l’administration (TikTok, Meta, Google).' },
  terms: { file: 'src/pages/terms.md', lang: 'en', alt: 'conditions', description: 'Terms of Service of crossloader, the app that publishes one video to TikTok, Instagram and YouTube.' },
  privacy: { file: 'src/pages/privacy.md', lang: 'en', alt: 'confidentialite', description: 'Privacy Policy of crossloader: what data we keep, why, and how to delete it.' },
  conditions: { file: 'src/pages/conditions.md', lang: 'fr', alt: 'terms', description: 'Conditions d’utilisation de crossloader, l’app qui publie une vidéo sur TikTok, Instagram et YouTube.' },
  confidentialite: { file: 'src/pages/confidentialite.md', lang: 'fr', alt: 'privacy', description: 'Politique de confidentialité de crossloader : données conservées, pourquoi, et comment les supprimer.' },
}
for (const [route, p] of Object.entries(pages)) {
  const md = readFileSync(route === 'guide' ? 'GUIDE.md' : p.file, 'utf8')
  const title = md.match(/^# (.*)$/m)?.[1] ?? 'crossloader'
  const html = `<div class="app"><header class="top">${logo}</header><article class="card doc">${marked.parse(md)}</article>${legal}</div>`
  const other = p.alt && pages[p.alt]
  const alternates = other ? [[p.lang, `/${route}`], [other.lang, `/${p.alt}`]] : []
  mkdirSync(`dist/${route}`, { recursive: true })
  writeFileSync(`dist/${route}/index.html`, fill(html, { title, description: p.description, path: `/${route}`, lang: p.lang, noindex: p.noindex, alternates }))
}

// Page 404 (avant, toute adresse inconnue renvoyait l'accueil avec un code 200)
writeFileSync('dist/404.html', fill(`<div class="app login">${logo}<div class="card"><h2>Page not found</h2><p><a class="btn primary" href="/">Back to crossloader</a></p></div>${legal}</div>`, { title: 'Page not found | crossloader', description: 'This page does not exist.', path: '/404', noindex: true }))

writeFileSync('dist/robots.txt', `User-agent: *\nAllow: /\nDisallow: /api/\n\nSitemap: ${SITE}/sitemap.xml\n`)
const today = new Date().toISOString().slice(0, 10)
const urls = ['/', '/terms', '/privacy', '/conditions', '/confidentialite']
writeFileSync('dist/sitemap.xml', `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.map((u) => `  <url><loc>${SITE}${u}</loc><lastmod>${today}</lastmod></url>`).join('\n')}\n</urlset>\n`)
console.log('pages statiques écrites')
