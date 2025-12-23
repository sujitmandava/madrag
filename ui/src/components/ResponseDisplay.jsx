import React from 'react'

const ResponseDisplay = ({ response }) => {
  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-semibold text-gray-900">Response</h2>
        <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
          {response.domain}
        </span>
      </div>
      
      <div className="bg-gray-50 rounded-lg p-4">
        <div className="prose max-w-none">
          <p className="text-gray-800 leading-relaxed whitespace-pre-wrap">
            {response.answer}
          </p>
        </div>
      </div>
    </div>
  )
}

export default ResponseDisplay
