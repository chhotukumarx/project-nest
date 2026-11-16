import { useAuthStore } from '../stores/auth'

const base = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '')

export async function api(path, options = {}) {
  const auth = useAuthStore()
  const headers = { ...options.headers }
  if (options.body !== undefined) headers['Content-Type'] = 'application/json'
  if (auth.token) headers.Authorization = 'Bearer ' + auth.token
  let response
  try {
    response = await fetch(base + '/api' + path, { ...options, headers, body: options.body === undefined ? undefined : JSON.stringify(options.body) })
  } catch {
    throw new Error('Cannot connect to the API. Start the Flask backend or check the deployment URL.')
  }
  const data = response.status === 204 ? {} : await response.json().catch(() => ({}))
  if (!response.ok) {
    if (response.status === 401 && auth.token) auth.logout()
    throw new Error(data.error || 'Something went wrong. Please try again.')
  }
  return data
}
