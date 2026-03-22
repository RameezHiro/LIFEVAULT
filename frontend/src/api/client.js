import axios from 'axios'

const baseURL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

export const api = axios.create({ baseURL })

export function setAuthToken(token) {
  if (token) {
    api.defaults.headers.common.Authorization = `Bearer ${token}`
    localStorage.setItem('lifevault_token', token)
  } else {
    delete api.defaults.headers.common.Authorization
    localStorage.removeItem('lifevault_token')
  }
}

const saved = localStorage.getItem('lifevault_token')
if (saved) {
  api.defaults.headers.common.Authorization = `Bearer ${saved}`
}
