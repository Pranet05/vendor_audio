import { create } from 'zustand'
import { persist } from 'zustand/middleware'

export const useAppStore = create(
  persist(
    (set, get) => ({
      // User / onboarding
      user: null,
      isOnboarded: false,
      vendorId: null,

      setUser: (user) => set({
        user,
        isOnboarded: true,
        vendorId: user?.id || null,
      }),
      logout: () => set({ user: null, isOnboarded: false, vendorId: null }),

      // Voice recording modal
      isRecordingOpen: false,
      openRecording: () => set({ isRecordingOpen: true }),
      closeRecording: () => set({ isRecordingOpen: false }),

      // Today's summary (fetched from backend)
      todaySummary: {
        sales: 0,
        expenses: 0,
        profit: 0,
        recentEntries: [],
        topItems: [],
      },
      setTodaySummary: (summary) => set({ todaySummary: summary }),

      // Trigger dashboard refresh after voice entry
      dashboardRefreshKey: 0,
      triggerDashboardRefresh: () =>
        set((state) => ({ dashboardRefreshKey: state.dashboardRefreshKey + 1 })),

      // Inventory
      inventory: [],
      inventorySuggestions: [],
      inventoryTomorrowPrep: [],
      setInventoryData: (inventory, suggestions, tomorrowPrep) => set({ 
        inventory: inventory || [], 
        inventorySuggestions: suggestions || [], 
        inventoryTomorrowPrep: tomorrowPrep || [] 
      }),

      // Insights filters
      insightsFilter: {
        month: new Date().getMonth() + 1,
        year: new Date().getFullYear(),
        view: 'monthly', // 'monthly' | 'yearly'
      },
      setInsightsFilter: (filter) =>
        set((state) => ({ insightsFilter: { ...state.insightsFilter, ...filter } })),

      // Insights Cache
      insightsData: null,
      insightsCacheKey: null,
      setInsightsData: (data, cacheKey) => set({ insightsData: data, insightsCacheKey: cacheKey }),

      // Ledger Cache
      ledgerData: null,
      ledgerCacheKey: null,
      setLedgerData: (data, cacheKey) => set({ ledgerData: data, ledgerCacheKey: cacheKey }),
    }),
    {
      name: 'voicetrace-storage',
      partialize: (state) => ({
        user: state.user,
        isOnboarded: state.isOnboarded,
        vendorId: state.vendorId,
      }),
    }
  )
)