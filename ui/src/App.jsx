import React, { useState } from 'react'
import QueryForm from './components/QueryForm'
import ResponseDisplay from './components/ResponseDisplay'

function App() {
  const [response, setResponse] = useState(null)
  const [isLoading, setIsLoading] = useState(false)

  const handleQuery = async (question, domain) => {
    setIsLoading(true)
    try {
      const response = await fetch('/api/query', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ question, domain, max_results: 5 }),
      })
      
      if (!response.ok) {
        throw new Error('Failed to fetch response')
      }
      
      const data = await response.json()
      setResponse(data)
    } catch (error) {
      console.error('Error:', error)
      setResponse({
        answer: 'Sorry, there was an error processing your request.',
        domain: domain
      })
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="container mx-auto px-4 py-8">
        <header className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">
            Madrag RAG System
          </h1>
          <p className="text-lg text-gray-600">
            Ask questions and get intelligent responses powered by RAG
          </p>
        </header>

        <div className="max-w-4xl mx-auto">
          <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
            <QueryForm onSubmit={handleQuery} isLoading={isLoading} />
          </div>

          {response && (
            <div className="bg-white rounded-lg shadow-lg p-6">
              <ResponseDisplay response={response} />
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default App
