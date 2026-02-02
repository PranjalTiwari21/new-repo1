import { RefreshCw, Play } from 'lucide-react'
import './Header.css'

function Header({ onRefresh, isRefreshing }) {
  return (
    <header className="header">
      <div className="header-title">
        <h1>Platform Overview</h1>
        <p>Real-time intelligence for your Azure infrastructure</p>
      </div>
      <div className="header-actions">
        <button className="btn btn-secondary" onClick={onRefresh}>
          <RefreshCw size={18} className={isRefreshing ? 'animate-spin' : ''} />
          {isRefreshing ? 'Refreshing...' : 'Refresh'}
        </button>
        <button className="btn btn-primary">
          <Play size={18} />
          Trigger Pipeline
        </button>
      </div>
    </header>
  )
}

export default Header
