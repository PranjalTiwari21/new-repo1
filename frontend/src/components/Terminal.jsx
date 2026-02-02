import { Terminal as TerminalIcon } from 'lucide-react'
import './Terminal.css'

const terminalLines = [
  { type: 'command', text: 'mcp get_pipeline_runs PL_Load_DWH' },
  { type: 'error', text: '[ERROR] AkvServiceError: Secret \'dwh-password\' not found' },
  { type: 'warning', text: '[WARN] Linked service \'LS_AzureSQLDWH\' failed to authenticate' },
  { type: 'default', text: 'ActivityId: a1b2c3d4-e5f6-7890-abcd-ef1234567890' },
  { type: 'command', text: 'mcp validate_keyvault_secret dwh-password' },
  { type: 'error', text: '[NOT FOUND] Secret \'dwh-password\' does not exist in Key Vault' },
  { type: 'success', text: 'RCA: Missing secret. Create \'dwh-password\' in Key Vault.' }
]

function Terminal() {
  return (
    <div className="card animate-slide-in" style={{ animationDelay: '0.45s' }}>
      <div className="card-header">
        <div className="card-title">
          <TerminalIcon size={20} />
          Error Analysis - PL_Load_DWH
        </div>
      </div>
      <div className="card-body" style={{ padding: 0 }}>
        <div className="terminal">
          <div className="terminal-header">
            <div className="terminal-dot red" />
            <div className="terminal-dot yellow" />
            <div className="terminal-dot green" />
          </div>
          <div className="terminal-body">
            {terminalLines.map((line, index) => (
              <div key={index} className="terminal-line">
                {line.type === 'command' && (
                  <>
                    <span className="terminal-prompt">$</span>
                    <span className="terminal-text">{line.text}</span>
                  </>
                )}
                {line.type !== 'command' && (
                  <span className={`terminal-text ${line.type}`}>{line.text}</span>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}

export default Terminal
