import type { Device, ExecuteResponse, ParseResponse } from '../types/compiler'

const API_URL = (import.meta.env.VITE_API_URL ?? 'http://localhost:8000').replace(/\/$/, '')

async function requestJson<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, options)
  if (!response.ok) {
    let detail = ''
    try {
      const body = (await response.json()) as { detail?: string }
      detail = body.detail ? ` ${body.detail}` : ''
    } catch {
      // The status is enough when the server does not return JSON.
    }
    throw new Error(`El servidor respondió con HTTP ${response.status}.${detail}`)
  }
  return (await response.json()) as T
}

export async function parseSource(source: string): Promise<ParseResponse> {
  return requestJson<ParseResponse>('/api/parse', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ source }),
  })
}

export async function executeSource(source: string): Promise<ExecuteResponse> {
  return requestJson<ExecuteResponse>('/api/execute', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ source }),
  })
}

export async function getDevices(): Promise<Device[]> {
  return requestJson<Device[]>('/api/devices')
}
