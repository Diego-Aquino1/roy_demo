import React, { useState } from 'react'
import axios from 'axios'
import InputQuery from '../components/InputQuery'
import MultiFileUploader from '../components/MultiFileUploader'
import OutputSQL from '../components/OutputSQL'

/**
 * Página principal de la aplicación NL2SQL.
 * 
 * Funcionalidad:
 * 1. Permite ingresar consultas en lenguaje natural (inglés)
 * 2. Permite subir múltiples archivos CSV con tablas médicas
 * 3. Envía la consulta al backend para generar SQL
 * 4. Muestra el SQL generado
 * 
 * Flujo de interacción:
 * - Usuario escribe consulta -> selecciona CSVs -> clic en "Generate SQL"
 * - Frontend envía POST a /api/generate con query y rutas de archivos
 * - Backend procesa con modelo entrenado y devuelve SQL
 * - Frontend muestra SQL generado
 */
const IndexPage = () => {
  const [query, setQuery] = useState('')
  const [csvFiles, setCsvFiles] = useState([])
  const [generatedSQL, setGeneratedSQL] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleFilesChange = (files) => {
    setCsvFiles(files)
  }

  const handleGenerate = async () => {
    if (!query.trim()) {
      setError('Por favor ingresa una consulta')
      return
    }

    setLoading(true)
    setError('')
    setGeneratedSQL('')

    try {
      // Preparar nombres de archivos (en producción, subir archivos reales)
      const fileNames = csvFiles.map(f => f.name)

      // Llamar al backend (usar URL relativa para que funcione con proxy de nginx)
      const apiUrl = process.env.NODE_ENV === 'production' 
        ? '/api/generate' 
        : 'http://localhost:8000/api/generate'
      
      const response = await axios.post(apiUrl, {
        input_text: query,
        csv_files: fileNames
      })

      setGeneratedSQL(response.data.generated_sql || '')
    } catch (err) {
      setError(err.response?.data?.detail || 'Error generando SQL. Asegúrate de que el backend esté corriendo y el modelo esté entrenado.')
      console.error('Error:', err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 py-6">
          <h1 className="text-3xl font-bold text-gray-900">
            NL2SQL Clinical System
          </h1>
          <p className="mt-2 text-sm text-gray-600">
            Sistema de conversión de lenguaje natural a SQL para dominio clínico
          </p>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 py-8">
        <div className="bg-white rounded-lg shadow-lg p-6 space-y-6">
          {/* Input Query */}
          <InputQuery
            value={query}
            onChange={setQuery}
            placeholder="Ej: show male patients with low oxygen and high temperature last 24 hours"
          />

          {/* File Uploader */}
          <MultiFileUploader
            onFilesChange={handleFilesChange}
            maxFiles={8}
          />

          {/* Generate Button */}
          <div className="flex justify-end">
            <button
              onClick={handleGenerate}
              disabled={loading || !query.trim()}
              className={`px-6 py-3 rounded-lg font-medium ${
                loading || !query.trim()
                  ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                  : 'bg-blue-600 text-white hover:bg-blue-700'
              }`}
            >
              {loading ? 'Generando...' : 'Generate SQL'}
            </button>
          </div>

          {/* Output SQL */}
          <OutputSQL sql={generatedSQL} loading={loading} error={error} />

          {/* Info Section */}
          <div className="mt-6 pt-6 border-t border-gray-200">
            <h3 className="text-sm font-medium text-gray-700 mb-2">
              Características del Sistema:
            </h3>
            <ul className="text-sm text-gray-600 space-y-1 list-disc list-inside">
              <li>Maneja consultas largas y complejas en inglés</li>
              <li>Robusto ante errores ortográficos</li>
              <li>Soporta múltiples tablas con JOINs automáticos</li>
              <li>Genera SQL con GROUP BY, WHERE, ORDER BY, etc.</li>
            </ul>
          </div>
        </div>
      </main>
    </div>
  )
}

export default IndexPage

