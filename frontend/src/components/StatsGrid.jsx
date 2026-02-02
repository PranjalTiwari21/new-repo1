import { Grid3X3, Lock, CheckCircle, AlertTriangle, ChevronUp, ChevronDown } from 'lucide-react'
import './StatsGrid.css'

const stats = [
  {
    id: 'pipelines',
    icon: Grid3X3,
    value: '12',
    label: 'Active Pipelines',
    trend: { direction: 'up', text: '+2 this week' },
    iconClass: 'pipelines'
  },
  {
    id: 'secrets',
    icon: Lock,
    value: '28',
    label: 'Managed Secrets',
    trend: { direction: 'warning', text: '3 expiring soon' },
    iconClass: 'secrets'
  },
  {
    id: 'success',
    icon: CheckCircle,
    value: '94.2%',
    label: 'Success Rate (7d)',
    trend: { direction: 'up', text: '+2.1%' },
    iconClass: 'success'
  },
  {
    id: 'alerts',
    icon: AlertTriangle,
    value: '3',
    label: 'Active Alerts',
    trend: { direction: 'down', text: '-5 from yesterday' },
    iconClass: 'alerts'
  }
]

function StatsGrid() {
  return (
    <div className="stats-grid">
      {stats.map((stat, index) => (
        <div
          key={stat.id}
          className="stat-card animate-slide-in"
          style={{ animationDelay: `${index * 0.05}s` }}
        >
          <div className={`stat-icon ${stat.iconClass}`}>
            <stat.icon size={24} />
          </div>
          <div className="stat-value">{stat.value}</div>
          <div className="stat-label">{stat.label}</div>
          <div className={`stat-trend ${stat.trend.direction}`}>
            {stat.trend.direction === 'up' && <ChevronUp size={12} />}
            {stat.trend.direction === 'down' && <ChevronDown size={12} />}
            {stat.trend.text}
          </div>
        </div>
      ))}
    </div>
  )
}

export default StatsGrid
