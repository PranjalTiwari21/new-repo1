import { Lock, Key } from 'lucide-react'
import './SecretsPanel.css'

const secrets = [
  {
    id: 1,
    name: 'storage-account-key',
    usage: 'Used by 4 pipelines',
    status: 'healthy',
    statusLabel: 'Healthy'
  },
  {
    id: 2,
    name: 'sql-connection-string',
    usage: 'Used by 6 pipelines',
    status: 'expiring',
    statusLabel: 'Expires in 7d'
  },
  {
    id: 3,
    name: 'api-key-prod',
    usage: 'Used by 2 pipelines',
    status: 'healthy',
    statusLabel: 'Healthy'
  },
  {
    id: 4,
    name: 'eventhub-connection',
    usage: 'Used by 3 pipelines',
    status: 'healthy',
    statusLabel: 'Healthy'
  }
]

function SecretsPanel() {
  return (
    <div className="card animate-slide-in" style={{ animationDelay: '0.4s' }}>
      <div className="card-header">
        <div className="card-title">
          <Lock size={20} />
          Key Vault Secrets
        </div>
        <button className="btn btn-secondary btn-sm">Validate All</button>
      </div>
      <div className="card-body">
        <div className="secrets-list">
          {secrets.map((secret) => (
            <div key={secret.id} className={`secret-item ${secret.status}`}>
              <div className="secret-info">
                <div className="secret-icon">
                  <Key size={16} />
                </div>
                <div>
                  <div className="secret-name">{secret.name}</div>
                  <div className="secret-usage">{secret.usage}</div>
                </div>
              </div>
              <div className={`secret-status ${secret.status}`}>
                {secret.statusLabel}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export default SecretsPanel
