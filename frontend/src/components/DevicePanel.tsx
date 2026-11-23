import type { Device } from '../types/compiler'

interface DevicePanelProps {
  devices: Device[]
  loading: boolean
  error: string | null
  onRetry: () => void
}

const ICONS: Record<string, string> = {
  LUZ: '☀',
  VENTILADOR: '✣',
  ALARMA: '◉',
  PUERTA: '▣',
}

function isActive(device: Device) {
  return ['ON', 'ACTIVE', 'OPEN'].includes(device.current_state)
}

export function DevicePanel({ devices, loading, error, onRetry }: DevicePanelProps) {
  return (
    <section className="device-section" aria-labelledby="devices-title">
      <div className="section-heading">
        <div>
          <p className="eyebrow">Estado persistente</p>
          <h2 id="devices-title">Dispositivos del hogar</h2>
        </div>
        <p className="preview-note">Estados confirmados por PostgreSQL a través del backend</p>
      </div>

      {error ? (
        <div className="devices-error" role="alert">
          <span>{error}</span>
          <button type="button" className="secondary-button" onClick={onRetry}>Reintentar</button>
        </div>
      ) : loading && devices.length === 0 ? (
        <div className="devices-loading">Cargando dispositivos…</div>
      ) : (
        <div className="device-grid">
          {devices.map((device) => {
            const active = isActive(device)
            return (
              <article
                className={`device-card device-${device.device_type.toLowerCase()} ${active ? 'device-card-active' : ''}`}
                key={device.identifier}
              >
                <div className={`device-icon ${active ? 'device-icon-active' : ''}`}>
                  {ICONS[device.device_type] ?? '◆'}
                </div>
                <div>
                  <h3>{device.name}</h3>
                  <code>{device.identifier}</code>
                </div>
                <span className={`device-state ${active ? 'state-active' : ''}`}>
                  {device.state_label}
                </span>
              </article>
            )
          })}
        </div>
      )}
    </section>
  )
}
