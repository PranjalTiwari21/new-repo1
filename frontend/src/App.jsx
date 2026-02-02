import { useState } from 'react'
import Sidebar from './components/Sidebar'
import Header from './components/Header'
import StatsGrid from './components/StatsGrid'
import PipelineRuns from './components/PipelineRuns'
import ActivityFeed from './components/ActivityFeed'
import TerraformPanel from './components/TerraformPanel'
import SecretsPanel from './components/SecretsPanel'
import Terminal from './components/Terminal'
import './App.css'

function App() {
  const [activeNav, setActiveNav] = useState('dashboard')
  const [isRefreshing, setIsRefreshing] = useState(false)

  const handleRefresh = () => {
    setIsRefreshing(true)
    setTimeout(() => setIsRefreshing(false), 1500)
  }

  return (
    <>
      {/* Background Effects */}
      <div className="bg-grid" />
      <div className="bg-glow" />

      <div className="app">
        <Sidebar activeNav={activeNav} setActiveNav={setActiveNav} />

        <main className="main">
          <Header onRefresh={handleRefresh} isRefreshing={isRefreshing} />

          <StatsGrid />

          <div className="dashboard-grid">
            <PipelineRuns />
            <ActivityFeed />
            <TerraformPanel />
            <SecretsPanel />
            <Terminal />
          </div>
        </main>
      </div>
    </>
  )
}

export default App
