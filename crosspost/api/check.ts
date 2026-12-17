import { checkAuth, json } from './_lib.js'

// Vérifie le mot de passe et dit ce qui manque dans la configuration.
export async function GET(request: Request): Promise<Response> {
  const denied = checkAuth(request)
  if (denied) return denied
  return json({
    ok: true,
    uploadPostKey: Boolean(process.env.UPLOAD_POST_API_KEY),
    uploadPostUser: Boolean(process.env.UPLOAD_POST_USER),
    blob: Boolean(process.env.BLOB_READ_WRITE_TOKEN),
  })
}
