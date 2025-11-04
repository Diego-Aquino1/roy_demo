import React from 'react'

/**
 * Componente InputQuery: Textarea para ingresar consultas en lenguaje natural.
 * 
 * Permite al usuario escribir consultas largas y complejas en inglés.
 * El componente maneja el texto y lo pasa al componente padre para procesamiento.
 * 
 * Props:
 * - value: Texto actual de la consulta
 * - onChange: Función callback cuando cambia el texto
 * - placeholder: Texto de ayuda
 */
const InputQuery = ({ value, onChange, placeholder }) => {
  return (
    <div className="w-full">
      <label className="block text-sm font-medium text-gray-700 mb-2">
        Consulta en Lenguaje Natural (Inglés)
      </label>
      <textarea
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder || "Ej: show female patients with high lactate and troponin values admitted more than once"}
        className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-y min-h-[120px]"
        rows={5}
      />
      <p className="mt-2 text-sm text-gray-500">
        Puedes escribir consultas largas y complejas. El modelo maneja errores ortográficos.
      </p>
    </div>
  )
}

export default InputQuery

