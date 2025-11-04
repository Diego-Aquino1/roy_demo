import React, { useState } from 'react'

/**
 * Componente MultiFileUploader: Permite subir múltiples archivos CSV.
 * 
 * Soporta hasta 8 archivos CSV simultáneamente (límite del modelo).
 * Cada archivo representa una tabla médica (patients, admissions, lab_results, etc.).
 * El componente muestra los archivos seleccionados y permite eliminarlos.
 * 
 * Props:
 * - onFilesChange: Función callback cuando cambian los archivos
 * - maxFiles: Número máximo de archivos permitidos (default: 8)
 */
const MultiFileUploader = ({ onFilesChange, maxFiles = 8 }) => {
  const [files, setFiles] = useState([])

  const handleFileSelect = (e) => {
    const selectedFiles = Array.from(e.target.files)
    
    // Validar que no exceda el máximo
    if (files.length + selectedFiles.length > maxFiles) {
      alert(`Máximo ${maxFiles} archivos permitidos`)
      return
    }
    
    // Validar que sean CSV
    const invalidFiles = selectedFiles.filter(f => !f.name.endsWith('.csv'))
    if (invalidFiles.length > 0) {
      alert('Solo se permiten archivos CSV')
      return
    }
    
    const newFiles = [...files, ...selectedFiles]
    setFiles(newFiles)
    onFilesChange(newFiles)
  }

  const removeFile = (index) => {
    const newFiles = files.filter((_, i) => i !== index)
    setFiles(newFiles)
    onFilesChange(newFiles)
  }

  return (
    <div className="w-full">
      <label className="block text-sm font-medium text-gray-700 mb-2">
        Archivos CSV de Tablas Médicas
      </label>
      <div className="border-2 border-dashed border-gray-300 rounded-lg p-6">
        <input
          type="file"
          multiple
          accept=".csv"
          onChange={handleFileSelect}
          disabled={files.length >= maxFiles}
          className="hidden"
          id="file-upload"
        />
        <label
          htmlFor="file-upload"
          className={`cursor-pointer flex flex-col items-center justify-center ${
            files.length >= maxFiles ? 'opacity-50 cursor-not-allowed' : ''
          }`}
        >
          <svg
            className="w-12 h-12 text-gray-400 mb-2"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
            />
          </svg>
          <span className="text-sm text-gray-600">
            {files.length >= maxFiles
              ? `Máximo de archivos alcanzado (${maxFiles})`
              : 'Haz clic para seleccionar archivos CSV'}
          </span>
          <span className="text-xs text-gray-500 mt-1">
            Máximo {maxFiles} archivos, máximo 50MB cada uno
          </span>
        </label>
      </div>
      
      {/* Lista de archivos seleccionados */}
      {files.length > 0 && (
        <div className="mt-4 space-y-2">
          <p className="text-sm font-medium text-gray-700">Archivos seleccionados:</p>
          {files.map((file, index) => (
            <div
              key={index}
              className="flex items-center justify-between bg-gray-50 px-3 py-2 rounded"
            >
              <span className="text-sm text-gray-700">{file.name}</span>
              <button
                onClick={() => removeFile(index)}
                className="text-red-500 hover:text-red-700 text-sm"
              >
                Eliminar
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default MultiFileUploader

