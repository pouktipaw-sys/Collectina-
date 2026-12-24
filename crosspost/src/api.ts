import { upload } from '@vercel/blob/client'
import type { Platform, TikTokOptions } from './model'

async function call<T>(path: string, init: RequestInit = {}): Promise<T> {
  const res = await fetch(path, {
    ...init,
    credentials: 'same-origin',
    headers: { 'content-type': 'application/json', ...(init.headers || {}) },
  })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) throw Object.assign(new Error(data.error || `Erreur ${res.status}`), { status: res.status })
  return data as T
}

export const signup = (email: string, password: string) =>
  call<{ email: string }>('/api/auth/signup', { method: 'POST', body: JSON.stringify({ email, password }) })
export const login = (email: string, password: string) =>
  call<{ email: string }>('/api/auth/login', { method: 'POST', body: JSON.stringify({ email, password }) })
export const forgot = (email: string) =>
  call<{ ok: boolean }>('/api/auth/forgot', { method: 'POST', body: JSON.stringify({ email }) })
export const resetPassword = (token: string, password: string) =>
  call<{ email: string }>('/api/auth/reset', { method: 'POST', body: JSON.stringify({ token, password }) })
export const changeEmail = (email: string, password: string) =>
  call<{ email: string }>('/api/auth/email', { method: 'POST', body: JSON.stringify({ email, password }) })
export const logout = () => call<{ ok: boolean }>('/api/auth/logout', { method: 'POST' })
export const quickLink = () => call<{ url: string }>('/api/auth/link', { method: 'POST' })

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
  email: string | null
  uid: string
  stats?: { accounts: number; withConnection: number; cronLastAt: number | null }
}
export const connections = () => call<Connections>('/api/connections')
export const disconnect = (p: Platform) => call<{ ok: boolean }>(`/api/connections?platform=${p}`, { method: 'DELETE' })
export const connectUrl = (p: Platform) =>
  call<{ url: string }>('/api/connect', { method: 'POST', body: JSON.stringify({ platform: p }) })

export async function uploadVideo(uid: string, file: File, onProgress: (pct: number) => void): Promise<string> {
  const ext = (file.name.split('.').pop()?.toLowerCase() || 'mp4').replace(/[^a-z0-9]/g, '')
  const blob = await upload(`videos/${uid}/video.${ext}`, file, {
    access: 'public',
    handleUploadUrl: '/api/upload',
    multipart: file.size > 50 * 1024 * 1024,
    onUploadProgress: ({ percentage }) => onProgress(percentage),
  })
  return blob.url
}

export async function uploadCover(uid: string, jpeg: Blob): Promise<string> {
  const blob = await upload(`videos/${uid}/cover.jpg`, jpeg, {
    access: 'public',
    handleUploadUrl: '/api/upload',
    contentType: 'image/jpeg',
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
  ytFormat?: 'short' | 'video'
  coverUrl?: string
  tiktokCoverMs?: number
  tiktok?: TikTokOptions
}) =>
  call<PublishResult>('/api/publish', { method: 'POST', body: JSON.stringify(b) })
export const status = (p: Platform, id: string) =>
  call<PublishResult>(`/api/status?platform=${p}&id=${encodeURIComponent(id)}`)
export const cleanup = (videoUrl: string, urls: string[] = []) =>
  call<{ ok: boolean }>('/api/cleanup', { method: 'POST', body: JSON.stringify({ videoUrl, urls }) })

export interface ScheduleItem {
  platform: Platform
  videoUrl: string
  caption?: string
  title?: string
  description?: string
  ytFormat?: 'short' | 'video'
  coverUrl?: string
  tiktokCoverMs?: number
  tiktok?: TikTokOptions
}
export interface JobResult {
  status: 'programmé' | 'envoi' | 'publié' | 'erreur'
  message?: string
  url?: string
}
export interface ScheduledJob {
  id: string
  postId: string
  at: number
  state: 'waiting' | 'running' | 'done'
  results: Partial<Record<Platform, JobResult>>
}
export const scheduleCreate = (b: { at: number; postId: string; items: ScheduleItem[]; cleanup: string[] }) =>
  call<{ id: string; at: number }>('/api/schedule', { method: 'POST', body: JSON.stringify(b) })
export const scheduleList = () => call<{ jobs: ScheduledJob[] }>('/api/schedule')
export const scheduleCancel = (id: string) =>
  call<{ ok: boolean }>(`/api/schedule?id=${encodeURIComponent(id)}&keepVideo=1`, { method: 'DELETE' })
