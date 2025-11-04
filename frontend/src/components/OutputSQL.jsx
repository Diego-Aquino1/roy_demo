import React from 'react'

/**
 * Componente OutputSQL: Muestra el SQL generado por el modelo.
 * 
 * Presenta el SQL de forma legible con:
 * - Resaltado de sintaxis básico
 * - Formato mejorado
 * - Botón para copiar al portapapeles
 * 
 * Props:
 * - sql: String con el SQL generado
 * - loading: Boolean indicando si está generando
 * - error: String con mensaje de error si hay
 */
const OutputSQL = ({ sql, loading, error }) => {
  const copyToClipboard = () => {
    if (sql) {
      navigator.clipboard.writeText(sql)
      alert('SQL copiado al portapapeles')
    }
  }

  if (loading) {
    return (
      <div className="w-full">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          SQL Generado
        </label>
        <div className="bg-gray-50 border border-gray-300 rounded-lg p-6 text-center">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-500 mx-auto"></div>
          <p className="mt-4 text-sm text-gray-600">Generando SQL...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="w-full">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          SQL Generado
        </label>
        <div className="bg-red-50 border border-red-300 rounded-lg p-4">
          <p className="text-sm text-red-700">{error}</p>
        </div>
      </div>
    )
  }

  if (!sql) {
    return (
      <div className="w-full">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          SQL Generado
        </label>
        <div className="bg-gray-50 border border-gray-300 rounded-lg p-6 text-center">
          <p className="text-sm text-gray-500">
            El SQL generado aparecerá aquí después de hacer clic en "Generate SQL"
          </p>
        </div>
      </div>
    )
  }

  return (
    <div className="w-full">
      <div className="flex items-center justify-between mb-2">
        <label className="block text-sm font-medium text-gray-700">
          SQL Generado
        </label>
        <button
          onClick={copyToClipboard}
          className="text-sm text-blue-600 hover:text-blue-800"
        >
          Copiar
        </button>
      </div>
      <div className="bg-gray-900 text-gray-100 rounded-lg p-4 overflow-x-auto">
        <pre className="text-sm font-mono whitespace-pre-wrap">
          <code>{sql}</code>
        </pre>
      </div>
    </div>
  )
}

export default OutputSQL

