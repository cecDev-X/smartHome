export interface CompilerToken {
  type: string
  value: string
  line: number
  column: number
}

export interface CompilerError {
  category: 'lexical' | 'syntax' | string
  code: string
  message: string
  line: number
  column: number
}

export interface AstNode {
  type: string
  [key: string]: unknown
}

export interface ParseResponse {
  ok: boolean
  tokens: CompilerToken[]
  ast: AstNode | null
  errors: CompilerError[]
}

export interface Device {
  id: number
  identifier: string
  name: string
  device_type: 'LUZ' | 'VENTILADOR' | 'ALARMA' | 'PUERTA' | string
  current_state: string
  state_label: string
  allowed_operations: string[]
}

export interface ExecutionResult {
  command: string
  message: string
  device?: string
  previous_state?: string
  new_state?: string
  previous_state_code?: string
  new_state_code?: string
  devices?: Device[]
}

export interface ExecuteResponse extends ParseResponse {
  ir: Array<Record<string, unknown>>
  optimized_ir: Array<Record<string, unknown>>
  results: ExecutionResult[]
  devices: Device[]
}
