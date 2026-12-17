import { upload } from '@vercel/blob/client'
import type { Platform, TikTokOptions } from './model'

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

export interface Connection {
  missing: string[]
  connected: boolean
  name: string | null
  expiresAt: number | null
  redirectUri: string
}
export interface Connections {
  platforms: Record<Platform, Connection>
  server: { blob: boolean; tokenSecret: boolean; tiktokAudited: boolean }
}
export const connections = () => call<Connections>('/api/connections')
export const disconnect = (p: Platform) => call<{ ok: boolean }>(`/api/connections?platform=${p}`, { method: 'DELETE' })
export const connectUrl = (p: Platform) =>
  call<{ url: string }>('/api/connect', { method: 'POST', body: JSON.stringify({ platform: p }) })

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

export interface PublishResult {
  done: boolean
  success?: boolean
  url?: string
  message?: string
  pendingId?: string
}
export interface CreatorInfo {
  creator_nickname: string
  creator_username: string
  creator_avatar_url: string
  privacy_level_options: string[]
  comment_disabled: boolean
  duet_disabled: boolean
  stitch_disabled: boolean
  max_video_post_duration_sec: number
  audited: boolean
}
export const tiktokInfo = () => call<CreatorInfo>('/api/tiktok-info')

export const publish = (b: {
  platform: Platform
  videoUrl: string
  caption?: string
  title?: string
  description?: string
  tiktok?: TikTokOptions
}) =>
  call<PublishResult>('/api/publish', { method: 'POST', body: JSON.stringify(b) })
export const status = (p: Platform, id: string) =>
  call<PublishResult>(`/api/status?platform=${p}&id=${encodeURIComponent(id)}`)
export const cleanup = (videoUrl: string) => call<{ ok: boolean }>('/api/cleanup', { method: 'POST', body: JSON.stringify({ videoUrl }) })
