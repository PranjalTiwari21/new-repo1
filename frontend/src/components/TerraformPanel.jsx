import { Layers, PlusCircle, Edit, Trash2 } from 'lucide-react'
import './TerraformPanel.css'

const terraformChanges = [
  {
    id: 'create',
    icon: PlusCircle,
    label: 'Resources to Create',
    count: 3,
    description: 'azurerm_storage_account, azurerm_key_vault, azurerm_log_analytics',
    color: 'success'
  },
  {
    id: 'update',
    icon: Edit,
    label: 'Resources to Update',
    count: 0,
    description: 'No resources will be modified',
    color: 'warning'
  },
  {
    id: 'delete',
    icon: Trash2,
    label: 'Resources to Delete',
    count: 0,
    description: 'No resources will be destroyed',
    color: 'danger'
  }
]

function TerraformPanel() {
  return (
    <div className="card full-width animate-slide-in" style={{ animationDelay: '0.35s' }}>
      <div className="card-header">
        <div className="card-title">
          <Layers size={20} />
          Terraform Plan Analysis
        </div>
        <div className="risk-indicator">
          <span className="risk-level low">Low Risk</span>
          <span className="risk-text">Only new resources will be created</span>
        </div>
      </div>
      <div className="card-body">
        <div className="terraform-grid">
          {terraformChanges.map((change) => (
            <div key={change.id} className="terraform-card">
              <div className={`terraform-header ${change.id}`}>
                <change.icon size={20} />
                <span>{change.label}</span>
              </div>
              <div className={`terraform-count ${change.color}`}>{change.count}</div>
              <div className="terraform-label">{change.description}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export default TerraformPanel
