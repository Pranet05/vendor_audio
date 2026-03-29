import axios from 'axios'
import toast from 'react-hot-toast'
import { useAppStore } from '../store'

const api = axios.create({
  baseURL: '/api/v1',
  headers: { 'Content-Type': 'application/json' },
  timeout: 30000,
})

// Helper to get vendorId from store
const getVendorId = () => useAppStore.getState().vendorId

// Response interceptor
api.interceptors.response.use(
  (res) => res.data,
  (err) => {
    const message = err.response?.data?.detail || 'Something went wrong'
    toast.error(message)
    return Promise.reject(err)
  }
)

// ─── Users ────────────────────────────────────────────────────────────────────
export const userService = {
  onboard: (data) => api.post('/users/onboard', data),
  getProfile: () => api.get(`/users/me?vendor_id=${getVendorId()}`),
}

// ─── Transactions ──────────────────────────────────────────────────────────────
export const transactionService = {
  uploadAudio: (formData) =>
    api.post(`/transactions/voice?vendor_id=${getVendorId()}`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 60000,
    }),
  getToday: () => api.get(`/transactions/today?vendor_id=${getVendorId()}`),
  getByDate: (date) => api.get(`/transactions?date=${date}&vendor_id=${getVendorId()}`),
}

// ─── Dashboard ────────────────────────────────────────────────────────────────
export const dashboardService = {
  getSummary: () => api.get(`/dashboard/summary?vendor_id=${getVendorId()}`),
}

// ─── Inventory ────────────────────────────────────────────────────────────────
export const inventoryService = {
  getAll: () => api.get(`/inventory?vendor_id=${getVendorId()}`),
  update: (itemId, data) => api.patch(`/inventory/${itemId}?vendor_id=${getVendorId()}`, data),
  approveRestock: (itemId) => api.post(`/inventory/${itemId}/restock?vendor_id=${getVendorId()}`),
}

// ─── Insights ─────────────────────────────────────────────────────────────────
export const insightsService = {
  getMonthly: (month, year) =>
    api.get(`/insights?month=${month}&year=${year}&vendor_id=${getVendorId()}`),
  getYearly: (year) =>
    api.get(`/insights?year=${year}&month=1&vendor_id=${getVendorId()}`),
  getSummaryText: (month, year) =>
    api.get(`/insights/summary?month=${month}&year=${year}&vendor_id=${getVendorId()}`),
  // Deprecated: audio is now handled client-side with Puter TTS
  getAudioSummary: (month, year) =>
    api.get(`/insights/summary?month=${month}&year=${year}&vendor_id=${getVendorId()}`),
}

// ─── Ledger ───────────────────────────────────────────────────────────────────
export const ledgerService = {
  getMonthly: (month, year) =>
    api.get(`/ledger?month=${month}&year=${year}&vendor_id=${getVendorId()}`),
  exportPdf: (month, year) =>
    api.get(`/ledger/export?month=${month}&year=${year}&vendor_id=${getVendorId()}`, {
      responseType: 'blob',
    }),
}

export default api
