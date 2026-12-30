import axios from 'axios'

const timeout = Number(import.meta.env?.VITE_API_TIMEOUT)

export default axios.create({
  baseURL: import.meta.env?.VITE_API_BASE_URL || 'http://localhost:5000/api/v1',
  timeout: Number.isSafeInteger(timeout) && timeout > 0 ? timeout : 30000,
  withCredentials: true,
  xsrfCookieName: 'csrf_access_token',
  xsrfHeaderName: 'X-CSRF-TOKEN',
  withXSRFToken: true,
  allowAbsoluteUrls: false,
})
