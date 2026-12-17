import { handleUpload, type HandleUploadBody } from '@vercel/blob/client'
import { json, passwordOk } from './_lib.js'


// Donne au navigateur un jeton d'envoi direct vers Vercel Blob (les vidéos ne passent pas par la fonction).
export async function POST(request: Request): Promise<Response> {
  const body = (await request.json()) as HandleUploadBody
  try {
    const result = await handleUpload({
      body,
      request,
      onBeforeGenerateToken: async (pathname, clientPayload) => {
        if (!passwordOk(clientPayload)) throw new Error('Mot de passe incorrect.')
        if (!/^videos\/[\w.-]+$/.test(pathname)) throw new Error('Nom de fichier invalide.')
        return {
          allowedContentTypes: ['video/mp4', 'video/quicktime', 'video/webm'],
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
