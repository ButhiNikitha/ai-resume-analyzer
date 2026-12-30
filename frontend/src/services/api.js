import axios from 'axios'

const timeout = Number(import.meta.env?.VITE_API_TIMEOUT)

const api = axios.create({
  baseURL: import.meta.env?.VITE_API_BASE_URL || 'http://localhost:5000/api/v1',
  timeout: Number.isSafeInteger(timeout) && timeout > 0 ? timeout : 30000,
  withCredentials: true,
  xsrfCookieName: 'csrf_access_token',
  xsrfHeaderName: 'X-CSRF-TOKEN',
  withXSRFToken: true,
  allowAbsoluteUrls: false,
})

let refreshing
api.interceptors.response.use(undefined, async error => {
  const config = error.config
  if (!error.response) {
    error.message = 'Cannot reach the server. Check your connection and try again.'
    throw error
  }
  if (error.response.status !== 401 || !config || config.retried ||
      ['/refresh', '/register', '/login'].includes(config.url)) throw error
  if (document.cookie.split('; ').some(value => value.startsWith('csrf_refresh_token='))) {
    try {
      refreshing ??= api.post('/refresh', null, { xsrfCookieName: 'csrf_refresh_token' })
        .finally(() => { refreshing = null })
      await refreshing
      return api({ ...config, retried: true })
    } catch {
      // The refresh cookie is no longer valid.
    }
  }
  if (config.url !== '/profile' || config.method !== 'get') window.location.assign('/login')
  throw error
})

export default api
