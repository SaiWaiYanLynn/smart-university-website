// One small wrapper around fetch. The token lives in localStorage so a page reload keeps the sign-in.
const TOKEN_KEY = 'thales_token'

export const tokenStore = {
  get: () => localStorage.getItem(TOKEN_KEY),
  set: (t: string) => localStorage.setItem(TOKEN_KEY, t),
  clear: () => localStorage.removeItem(TOKEN_KEY),
}

export const SIGNED_OUT = 'thales:signed-out'

// The server forgets every token on a restart or a demo reset. The app then goes back to the login page.
export function dropSession() {
  tokenStore.clear()
  window.dispatchEvent(new Event(SIGNED_OUT))
}

export class ApiError extends Error {
  status: number
  detail: unknown
  constructor(status: number, message: string, detail: unknown) {
    super(message)
    this.status = status
    this.detail = detail
  }
}

export async function api<T>(path: string, init: { method?: string; body?: unknown } = {}): Promise<T> {
  const headers: Record<string, string> = {}
  const token = tokenStore.get()
  if (token) headers.Authorization = `Bearer ${token}`
  if (init.body !== undefined) headers['Content-Type'] = 'application/json'
  let res: Response
  try {
    res = await fetch(`/api${path}`, { method: init.method ?? 'GET', headers, body: init.body === undefined ? undefined : JSON.stringify(init.body) })
  } catch {
    throw new ApiError(0, 'The server cannot be reached. Check your connection and try again.', null)
  }
  const data = await res.json().catch(() => null)
  if (!res.ok) {
    if (res.status === 401 && token && path !== '/login') dropSession()
    const detail = data?.detail
    const message = typeof detail === 'string' ? detail : detail?.message ?? 'Something went wrong. Try again.'
    throw new ApiError(res.status, message, detail)
  }
  return data as T
}
