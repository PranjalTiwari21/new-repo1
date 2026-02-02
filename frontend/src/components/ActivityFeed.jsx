import { Bell, XCircle, Lock, CheckCircle, Info } from 'lucide-react'
import './ActivityFeed.css'

const activities = [
  {
    id: 1,
    type: 'error',
    icon: XCircle,
    title: 'Pipeline PL_Load_DWH failed',
    meta: 'AkvServiceError: Secret not found'
  },
  {
    id: 2,
    type: 'warning',
    icon: Lock,
    title: 'Secret expiring in 7 days',
    meta: 'sql-connection-string'
  },
  {
    id: 3,
    type: 'success',
    icon: CheckCircle,
    title: 'Terraform plan approved',
    meta: '3 creates, 0 updates, 0 deletes'
  },
  {
    id: 4,
    type: 'info',
    icon: Info,
    title: 'New pipeline created',
    meta: 'PL_ETL_Customer_360'
  }
]

function ActivityFeed() {
  return (
    <div className="card animate-slide-in" style={{ animationDelay: '0.3s' }}>
      <div className="card-header">
        <div className="card-title">
          <Bell size={20} />
          Activity Feed
        </div>
      </div>
      <div className="card-body">
        <div className="activity-feed">
          {activities.map((activity) => (
            <div key={activity.id} className="activity-item">
              <div className={`activity-icon ${activity.type}`}>
                <activity.icon size={18} />
              </div>
              <div className="activity-content">
                <div className="activity-title">{activity.title}</div>
                <div className="activity-meta">{activity.meta}</div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export default ActivityFeed
