// All calls to the FastAPI backend. Override the base with VITE_API if needed.
const BASE = import.meta.env.VITE_API || 'http://localhost:8000'

async function api(path, opts = {}) {
  const r = await fetch(BASE + path, {
    headers: { 'content-type': 'application/json' },
    ...opts,
  })
  if (!r.ok) throw new Error(await r.text())
  return r.json()
}

export const listThreads   = (u)       => api(`/api/threads?user_id=${encodeURIComponent(u)}`)
export const newThread     = (u)       => api('/api/threads', { method: 'POST', body: JSON.stringify({ user_id: u }) })
export const getMessages   = (u, t)    => api(`/api/threads/${t}/messages?user_id=${encodeURIComponent(u)}`)
export const sendChat      = (u, t, m) => api('/api/chat', { method: 'POST', body: JSON.stringify({ user_id: u, thread_id: t, message: m }) })
export const deleteThread  = (u, t)    => api(`/api/threads/${t}?user_id=${encodeURIComponent(u)}`, { method: 'DELETE' })
export const listMemories  = (u)       => api(`/api/memories?user_id=${encodeURIComponent(u)}`)
export const deleteMemory  = (u, k)    => api(`/api/memories?user_id=${encodeURIComponent(u)}&key=${k}`, { method: 'DELETE' })
