import {
  LayoutGrid,
  Grid3X3,
  Activity,
  CheckCircle2,
  Lock,
  Shield,
  Layers,
  Wrench,
  FileText,
  Settings,
  Boxes
} from 'lucide-react'
import './Sidebar.css'

const navSections = [
  {
    label: 'Overview',
    items: [
      { id: 'dashboard', icon: LayoutGrid, label: 'Dashboard' }
    ]
  },
  {
    label: 'Data Factory',
    items: [
      { id: 'pipelines', icon: Grid3X3, label: 'Pipelines' },
      { id: 'runs', icon: Activity, label: 'Pipeline Runs' },
      { id: 'dependencies', icon: CheckCircle2, label: 'Dependencies' }
    ]
  },
  {
    label: 'Security',
    items: [
      { id: 'keyvault', icon: Lock, label: 'Key Vault' },
      { id: 'secrets', icon: Shield, label: 'Secrets' }
    ]
  },
  {
    label: 'Infrastructure',
    items: [
      { id: 'terraform', icon: Layers, label: 'Terraform' },
      { id: 'drift', icon: Wrench, label: 'Drift Detection' }
    ]
  },
  {
    label: 'Intelligence',
    items: [
      { id: 'logs', icon: FileText, label: 'Logs' },
      { id: 'rca', icon: Settings, label: 'RCA Analysis' }
    ]
  }
]

function Sidebar({ activeNav, setActiveNav }) {
  return (
    <aside className="sidebar">
      {/* Logo */}
      <div className="logo">
        <div className="logo-icon">
          <Boxes size={24} />
        </div>
        <div className="logo-text">
          Azure<span>Intel</span>
        </div>
      </div>

      {/* Navigation */}
      {navSections.map((section) => (
        <nav key={section.label} className="nav-section">
          <div className="nav-label">{section.label}</div>
          {section.items.map((item) => (
            <div
              key={item.id}
              className={`nav-item ${activeNav === item.id ? 'active' : ''}`}
              onClick={() => setActiveNav(item.id)}
            >
              <item.icon size={20} />
              <span>{item.label}</span>
            </div>
          ))}
        </nav>
      ))}

      {/* Connection Status */}
      <div className="connection-status">
        <div className="status-row">
          <div className="status-dot connected" />
          <span>MCP Server Connected</span>
        </div>
      </div>
    </aside>
  )
}

export default Sidebar
