import { useState } from 'react'
import { motion } from 'framer-motion'
import axios from 'axios'
import SQLGenerator from './components/SQLGenerator'

function App() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50">
      <div className="container mx-auto px-4 py-8">
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="text-center mb-8"
        >
          <h1 className="text-5xl font-bold text-gray-800 mb-2">
            NL2SQL
          </h1>
          <p className="text-xl text-gray-600">
            Genera consultas SQL a partir de lenguaje natural
          </p>
          <p className="text-sm text-gray-500 mt-2">
            Powered by TaBERT + BART
          </p>
        </motion.div>
        
        <SQLGenerator />
      </div>
    </div>
  )
}

export default App

