import type { CompilerToken } from '../types/compiler'

interface TokenTableProps {
  tokens: CompilerToken[]
}

export function TokenTable({ tokens }: TokenTableProps) {
  return (
    <section className="panel result-panel" aria-labelledby="tokens-title">
      <div className="result-heading">
        <h2 id="tokens-title">Tokens</h2>
        <span>{tokens.length}</span>
      </div>
      <div className="table-wrapper">
        <table>
          <thead>
            <tr>
              <th>Tipo</th>
              <th>Valor</th>
              <th>Línea</th>
              <th>Columna</th>
            </tr>
          </thead>
          <tbody>
            {tokens.length === 0 ? (
              <tr>
                <td className="empty-cell" colSpan={4}>
                  Aún no hay tokens para mostrar.
                </td>
              </tr>
            ) : (
              tokens.map((token, index) => (
                <tr key={`${token.line}-${token.column}-${token.type}-${index}`}>
                  <td>
                    <span className="token-type">{token.type}</span>
                  </td>
                  <td>
                    <code>{token.value || '∅'}</code>
                  </td>
                  <td>{token.line}</td>
                  <td>{token.column}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </section>
  )
}
