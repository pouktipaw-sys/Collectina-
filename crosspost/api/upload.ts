import { handleUpload, type HandleUploadBody } from '@vercel/blob/client'
import { json, sessionAllowed, sessionOf } from './_lib.js'


// Donne au navigateur un jeton d'envoi direct vers Vercel Blob (les vidéos ne passent pas par la fonction).
export async function POST(request: Request): Promise<Response> {
  const body = (await request.json()) as HandleUploadBody
  try {
    const result = await handleUpload({
      body,
      request,
      onBeforeGenerateToken: async (pathname) => {
        const s = sessionOf(request)
        if (!s || !(await sessionAllowed(s))) throw new Error('Connecte-toi à ton compte.')
        if (!pathname.startsWith(`videos/${s.uid}/`) || !/^videos\/[\w-]+\/[\w.-]+$/.test(pathname))
          throw new Error('Nom de fichier invalide.')
        return {
          allowedContentTypes: ['video/mp4', 'video/quicktime', 'video/webm', 'image/jpeg'],
          maximumSizeInBytes: 1024 * 1024 * 1024, // 1 Go
          addRandomSuffix: true,
        }
      },
    })
    return json(result)
  } catch (e) {
    return json({ error: (e as Error).message }, 400)
  }
}
