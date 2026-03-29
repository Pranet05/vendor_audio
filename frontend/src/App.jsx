import React, { Suspense, lazy } from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { useAppStore } from './store'
import Onboarding from './components/ui/Onboarding'
import VoiceRecordModal from './components/voice/VoiceRecordModal'

// Lazy load heavy page components for faster initial boot time
const Dashboard = lazy(() => import('./pages/Dashboard'))
const Inventory = lazy(() => import('./pages/Inventory'))
const Insights = lazy(() => import('./pages/Insights'))
const Ledger = lazy(() => import('./pages/Ledger'))

export default function App() {
  const { isOnboarded } = useAppStore()

  if (!isOnboarded) {
    return <Onboarding />
  }

  return (
    <>
      <Suspense fallback={
        <div className="flex h-screen w-full items-center justify-center bg-slate-50">
          <div className="flex flex-col items-center gap-3 animate-pulse">
            <div className="h-8 w-8 rounded-full border-4 border-teal-500 border-t-transparent animate-spin" />
            <p className="text-teal-600 font-medium text-sm">Loading Application...</p>
          </div>
        </div>
      }>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/inventory" element={<Inventory />} />
          <Route path="/insights" element={<Insights />} />
          <Route path="/ledger" element={<Ledger />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </Suspense>
      <VoiceRecordModal />
    </>
  )
}
