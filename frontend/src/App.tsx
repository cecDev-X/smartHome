import { useCallback, useEffect, useState } from 'react'
import { AnalysisStatus } from './components/AnalysisStatus'
import { AstViewer } from './components/AstViewer'
import { DevicePanel } from './components/DevicePanel'
import { ExecutionResults } from './components/ExecutionResults'
import { InstructionConsole } from './components/InstructionConsole'
import { TokenTable } from './components/TokenTable'
import { executeSource, getDevices, parseSource } from './services/compilerApi'
import type { Device, ExecutionResult, ParseResponse } from './types/compiler'

const INITIAL_SOURCE = `ENCENDER luz_sala
CONSULTAR luz_sala`

function App() {
  const [source, setSource] = useState(INITIAL_SOURCE)
  const [result, setResult] = useState<ParseResponse | null>(null)
  const [loadingAction, setLoadingAction] = useState<'analyze' | 'execute' | null>(null)
  const [transportError, setTransportError] = useState<string | null>(null)
  const [devices, setDevices] = useState<Device[]>([])
  const [devicesLoading, setDevicesLoading] = useState(true)
  const [devicesError, setDevicesError] = useState<string | null>(null)
  const [executionResults, setExecutionResults] = useState<ExecutionResult[]>([])
  const [ir, setIr] = useState<Array<Record<string, unknown>>>([])
  const [optimizedIr, setOptimizedIr] = useState<Array<Record<string, unknown>>>([])
  const [lastAction, setLastAction] = useState<'analyze' | 'execute' | null>(null)

  const loadDevices = useCallback(async () => {
    setDevicesLoading(true)
    setDevicesError(null)
    try {
      setDevices(await getDevices())
    } catch (error) {
      setDevicesError(error instanceof Error ? error.message : 'No se pudieron cargar los dispositivos.')
    } finally {
      setDevicesLoading(false)
    }
  }, [])

  useEffect(() => {
    let cancelled = false
    void getDevices()
      .then((loadedDevices) => {
        if (!cancelled) setDevices(loadedDevices)
      })
      .catch((error: unknown) => {
        if (!cancelled) {
          setDevicesError(error instanceof Error ? error.message : 'No se pudieron cargar los dispositivos.')
        }
      })
      .finally(() => {
        if (!cancelled) setDevicesLoading(false)
      })
    return () => {
      cancelled = true
    }
  }, [])

  async function analyze() {
    setLoadingAction('analyze')
    setLastAction('analyze')
    setTransportError(null)
    setExecutionResults([])
    setIr([])
    setOptimizedIr([])
    try {
      setResult(await parseSource(source))
    } catch (error) {
      setResult(null)
      setTransportError(
        error instanceof Error
          ? `${error.message} Verifica que FastAPI esté disponible en el puerto 8000.`
          : 'Ocurrió un error de comunicación inesperado.',
      )
    } finally {
      setLoadingAction(null)
    }
  }

  async function execute() {
    setLoadingAction('execute')
    setLastAction('execute')
    setTransportError(null)
    setExecutionResults([])
    setIr([])
    setOptimizedIr([])
    try {
      const response = await executeSource(source)
      setResult(response)
      setExecutionResults(response.results)
      setIr(response.ir)
      setOptimizedIr(response.optimized_ir ?? [])
      if (response.ok) {
        setDevices(response.devices)
        setDevicesError(null)
      }
    } catch (error) {
      setResult(null)
      setTransportError(
        error instanceof Error
          ? `${error.message} No se aplicó ningún cambio visual sin confirmación del backend.`
          : 'Ocurrió un error de comunicación inesperado.',
      )
    } finally {
      setLoadingAction(null)
    }
  }

  return (
    <div className="app-shell">
      <header className="site-header">
        <div className="header-content">
          <a className="brand" href="#top" aria-label="SmartHome, inicio">
            <span className="brand-mark">S</span>
            <span>
              <strong>SmartHome</strong>
              <small>Language Console</small>
            </span>
          </a>
          <div className="header-status">
            <span className="status-dot" />
            Compilador y ejecutor preparados
          </div>
        </div>
      </header>

      <main id="top">
        <section className="hero">
          <p className="eyebrow">Lenguajes y Autómatas II</p>
          <h1>Control inteligente,<br />instrucciones claras.</h1>
          <p>
            Escribe programas para tu casa y revisa su estructura antes de ejecutarlos.
            Analiza su estructura o ejecútalos atómicamente sobre dispositivos persistentes.
          </p>
        </section>

        <DevicePanel
          devices={devices}
          loading={devicesLoading}
          error={devicesError}
          onRetry={loadDevices}
        />

        <div className="workspace">
          <div className="workspace-top">
            <InstructionConsole
              source={source}
              loadingAction={loadingAction}
              onSourceChange={setSource}
              onAnalyze={analyze}
              onExecute={execute}
            />
            <aside className="workspace-side">
              <AnalysisStatus
                ok={result?.ok ?? null}
                errors={result?.errors ?? []}
                transportError={transportError}
                successMessage={
                  lastAction === 'execute'
                    ? 'Validación semántica y ejecución transaccional completadas correctamente.'
                    : undefined
                }
              />
              <ExecutionResults results={executionResults} ir={ir} optimizedIr={optimizedIr} />
            </aside>
          </div>
          <div className="results-grid">
            <TokenTable tokens={result?.tokens ?? []} />
            <AstViewer ast={result?.ast ?? null} />
          </div>
        </div>
      </main>

      <footer>
        <p>SmartHome · Sprint 2 · Compilación, ejecución atómica y PostgreSQL</p>
      </footer>
    </div>
  )
}

export default App