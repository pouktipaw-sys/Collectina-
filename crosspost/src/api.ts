import { upload } from '@vercel/blob/client'
import type { Platform } from './model'

const PW = 'collectina-post:password'
export const getPassword = () => localStorage.getItem(PW) || ''
export const setPassword = (p: string) => localStorage.setItem(PW, p)
export const clearPassword = () => localStorage.removeItem(PW)

async function call<T>(path: string, init: RequestInit = {}): Promise<T> {
  const res = await fetch(path, {
    ...init,
    headers: { 'content-type': 'application/json', 'x-app-password': getPassword(), ...(init.headers || {}) },
  })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) throw Object.assign(new Error(data.error || `Erreur ${res.status}`), { status: res.status })
  return data as T
}

export interface Check {
  ok: boolean
  uploadPostKey: boolean
  uploadPostUser: boolean
  blob: boolean
}
export const check = () => call<Check>('/api/check')

export async function uploadVideo(file: File, onProgress: (pct: number) => void): Promise<string> {
  const ext = file.name.split('.').pop()?.toLowerCase() || 'mp4'
  const blob = await upload(`videos/collectina.${ext}`, file, {
    access: 'public',
    handleUploadUrl: '/api/upload',
    clientPayload: getPassword(),
    multipart: file.size > 50 * 1024 * 1024,
    onUploadProgress: ({ percentage }) => onProgress(percentage),
  })
  return blob.url
}

export interface PublishInput {
  requestId: string
  videoUrl: string
  platforms: Platform[]
  tiktokCaption?: string
  instagramCaption?: string
  youtubeTitle?: string
  youtubeDescription?: string
  scheduledDate?: string
  timezone?: string
}
export interface PublishOutput {
  requestId: string
  jobId: string | null
  scheduledDate: string | null
  results: unknown
}
export const publish = (b: PublishInput) => call<PublishOutput>('/api/publish', { method: 'POST', body: JSON.stringify(b) })

export interface PlatformResult {
  platform: Platform
  success: boolean
  message?: string
  url?: string
}
export interface StatusOutput {
  status: string
  results: unknown
}
export function getStatus(ids: { requestId?: string; jobId?: string }, videoUrl?: string) {
  const q = new URLSearchParams()
  if (ids.jobId) q.set('job_id', ids.jobId)
  else if (ids.requestId) q.set('request_id', ids.requestId)
  if (videoUrl) q.set('video', videoUrl)
  return call<StatusOutput>(`/api/status?${q}`)
}

/** Upload-Post renvoie soit un tableau, soit un objet { tiktok: {...} } : on uniformise. */
export function normalizeResults(raw: unknown): PlatformResult[] {
  if (Array.isArray(raw)) {
    return raw.map((r: any) => ({
      platform: r.platform,
      success: Boolean(r.success),
      message: r.message || r.error,
      url: r.url || r.post_url,
    }))
  }
  if (raw && typeof raw === 'object') {
    return Object.entries(raw as Record<string, any>).map(([platform, r]) => ({
      platform: platform as Platform,
      success: Boolean(r?.success),
      message: r?.error || r?.message || r?.skip_reason,
      url: r?.url || r?.post_url,
    }))
  }
  return []
}
