import { Activity, Play, MoreHorizontal } from 'lucide-react'
import './PipelineRuns.css'

const pipelineRuns = [
  {
    id: 1,
    name: 'PL_Copy_CSV_to_SQL',
    status: 'success',
    statusLabel: 'Succeeded',
    time: '2 min ago',
    duration: '1m 24s'
  },
  {
    id: 2,
    name: 'PL_Transform_Sales',
    status: 'running',
    statusLabel: 'Running',
    time: '5 min ago',
    duration: '4m 52s'
  },
  {
    id: 3,
    name: 'PL_Load_DWH',
    status: 'failed',
    statusLabel: 'Failed',
    time: '18 min ago',
    duration: '0m 47s'
  },
  {
    id: 4,
    name: 'PL_Archive_Old_Data',
    status: 'success',
    statusLabel: 'Succeeded',
    time: '1h ago',
    duration: '12m 08s'
  },
  {
    id: 5,
    name: 'PL_Daily_Snapshot',
    status: 'queued',
    statusLabel: 'Queued',
    time: 'Scheduled',
    duration: '--'
  }
]

function PipelineRuns() {
  return (
    <div className="card animate-slide-in" style={{ animationDelay: '0.25s' }}>
      <div className="card-header">
        <div className="card-title">
          <Activity size={20} />
          Recent Pipeline Runs
        </div>
        <button className="btn btn-secondary btn-sm">View All</button>
      </div>
      <div className="card-body">
        <div className="pipeline-table">
          <div className="pipeline-row header">
            <div>Pipeline</div>
            <div>Status</div>
            <div>Started</div>
            <div>Duration</div>
            <div></div>
          </div>
          {pipelineRuns.map((run) => (
            <div key={run.id} className="pipeline-row">
              <div className="pipeline-name">
                <Play size={18} />
                <span>{run.name}</span>
              </div>
              <div>
                <span className={`status-badge ${run.status}`}>
                  <span className="status-badge-dot" />
                  {run.statusLabel}
                </span>
              </div>
              <div className="time-stamp">{run.time}</div>
              <div className="duration">{run.duration}</div>
              <button className="action-btn">
                <MoreHorizontal size={16} />
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export default PipelineRuns
