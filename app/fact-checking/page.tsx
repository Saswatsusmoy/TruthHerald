'use client'

import Link from 'next/link'
import Navbar from '@/components/Navbar'
import { useState } from 'react'

export default function FactCheckingPage() {
  const [newsSnippet, setNewsSnippet] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [submittedClaims, setSubmittedClaims] = useState<any[]>([])
  const [factCheckResult, setFactCheckResult] = useState<any>(null)
  const [error, setError] = useState<string | null>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!newsSnippet.trim()) return
    
    setIsSubmitting(true)
    setError(null)
    setFactCheckResult(null)
    
    try {
      const response = await fetch('http://localhost:8000/fact-check', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          claim: newsSnippet.trim(),
          context: null,
          user_id: null
        })
      })
      
      const data = await response.json()
      
      if (!response.ok) {
        throw new Error(data.detail || 'Fact-checking failed')
      }
      
      if (data.success) {
        setFactCheckResult(data.result)
        setSubmittedClaims(prev => [...prev, {
          claim: newsSnippet.trim(),
          result: data.result,
          timestamp: new Date().toISOString()
        }])
      } else {
        throw new Error(data.error || 'Unknown error occurred')
      }
      
      setNewsSnippet('')
    } catch (err) {
      console.error('Fact-checking error:', err)
      setError(err instanceof Error ? err.message : 'An error occurred')
    } finally {
      setIsSubmitting(false)
    }
  }


  return (
    <div className="min-h-screen bg-gradient-to-b from-amber-50 via-yellow-50 to-orange-100">
      <Navbar />
      
      {/* Vintage Header */}
      <div className="bg-gradient-to-r from-gray-800 to-gray-900 text-white py-8 border-b-4 border-red-600">
        <div className="container mx-auto px-4">
          <div className="text-center">
            <h1 className="text-6xl md:text-8xl font-bold font-serif mb-2 tracking-wider">
              TRUTH HERALD
            </h1>
            <p className="text-xl italic">"Veritas Lux Mea" - Established 2025</p>
            <div className="w-32 h-1 bg-red-600 mx-auto mt-4"></div>
          </div>
        </div>
      </div>

      {/* Newspaper Header */}
      <div className="bg-white border-b-2 border-gray-400 py-4">
        <div className="container mx-auto px-4">
          <div className="flex justify-between items-center text-sm font-mono">
            <span>Vol. 1, No. 1</span>
            <span className="text-center">
              <div className="font-bold text-lg">FACT-CHECKING</div>
              <div>{new Date().toLocaleDateString('en-US', { 
                weekday: 'long', 
                year: 'numeric', 
                month: 'long', 
                day: 'numeric' 
              })}</div>
            </span>
            <span>Price: $2.50</span>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="container mx-auto px-4 py-8">
        <div className="bg-white shadow-2xl border-2 border-gray-400">
          <div className="border-4 border-double border-gray-600 p-8">
            
            {/* Fact-Check Header */}
            <div className="text-center mb-12 border-b-4 border-gray-400 pb-8">
              <h2 className="text-5xl font-bold font-serif text-gray-900 mb-4">
                FACT-CHECKING
              </h2>
              <p className="text-xl text-gray-700 italic">
                "Verifying Claims, Ensuring Accuracy"
              </p>
              <div className="mt-6 p-4 bg-gray-100 border-2 border-gray-400">
                <p className="text-sm font-mono text-gray-600">
                  Our AI-powered fact-checking system uses Google Gemini AI combined with Retrieval-Augmented Generation (RAG) 
                  technology. We analyze claims against our database of verified news articles from 50+ trusted RSS sources. 
                  The system retrieves relevant articles, scrapes full content when available, and provides evidence-based verdicts 
                  with supporting sources and detailed explanations.
                </p>
              </div>
            </div>

            {/* Submit Claim Section */}
            <div className="mb-12 bg-gray-100 border-2 border-gray-400 p-8">
              <h3 className="text-3xl font-bold font-serif text-gray-900 mb-6 text-center">
                SUBMIT A CLAIM FOR FACT-CHECKING
              </h3>
              
              <form onSubmit={handleSubmit} className="space-y-6">
                <div>
                  <label htmlFor="newsSnippet" className="block text-lg font-semibold text-gray-900 mb-3">
                    Enter the claim, statement, or news snippet you'd like us to verify:
                  </label>
                  <textarea
                    id="newsSnippet"
                    value={newsSnippet}
                    onChange={(e) => setNewsSnippet(e.target.value)}
                    placeholder="Example: 'The government announced a new policy that will affect all citizens...' or 'Scientists discovered a breakthrough in climate technology...'"
                    className="w-full h-32 p-4 border-2 border-gray-400 bg-white text-gray-900 font-serif text-lg leading-relaxed resize-none focus:border-red-600 focus:outline-none"
                    disabled={isSubmitting}
                    maxLength={1000}
                  />
                  <p className="text-sm text-gray-600 mt-2 font-mono">
                    Our AI will search through our database of verified news articles and provide a verdict with supporting evidence
                  </p>
                </div>
                
                <div className="flex items-center justify-between">
                  <div className="text-sm text-gray-600 font-mono">
                    {newsSnippet.length}/1000 characters
                  </div>
                  <button
                    type="submit"
                    disabled={!newsSnippet.trim() || isSubmitting}
                    className="bg-red-600 text-white px-8 py-3 font-bold hover:bg-red-700 transition-colors border-2 border-red-800 disabled:bg-gray-400 disabled:cursor-not-allowed"
                  >
                    {isSubmitting ? 'SUBMITTING...' : 'SUBMIT FOR FACT-CHECK'}
                  </button>
                </div>
              </form>

              {/* Error Display */}
              {error && (
                <div className="mt-8 p-4 bg-red-100 border-2 border-red-400 rounded">
                  <h4 className="text-lg font-bold text-red-800 mb-2">Error:</h4>
                  <p className="text-red-700">{error}</p>
                </div>
              )}

              {/* Fact-Check Result */}
              {factCheckResult && (
                <div className="mt-8 p-6 bg-white border-2 border-gray-400 rounded">
                  <h4 className="text-2xl font-bold text-gray-900 mb-4">Fact-Check Result</h4>
                  
                  {/* Verdict */}
                  <div className="mb-6">
                    <div className={`inline-flex items-center gap-3 px-6 py-3 rounded text-xl font-bold ${
                      factCheckResult.verdict === 'TRUE' ? 'bg-green-200 text-green-800' :
                      factCheckResult.verdict === 'FALSE' ? 'bg-red-200 text-red-800' :
                      factCheckResult.verdict === 'MISLEADING' ? 'bg-yellow-200 text-yellow-800' :
                      'bg-gray-200 text-gray-800'
                    }`}>
                      <span className="text-2xl">
                        {factCheckResult.verdict === 'TRUE' ? '✓' :
                         factCheckResult.verdict === 'FALSE' ? '✗' :
                         factCheckResult.verdict === 'MISLEADING' ? '⚠' : '?'}
                      </span>
                      <span>{factCheckResult.verdict}</span>
                      <span className="text-sm">({factCheckResult.confidence} CONFIDENCE)</span>
                    </div>
                    <div className="mt-2 text-sm text-gray-600">
                      Truth Score: {Math.round(factCheckResult.truth_score * 100)}% | 
                      Processing Time: {factCheckResult.processing_time.toFixed(2)}s
                    </div>
                  </div>

                  {/* Reasoning */}
                  <div className="mb-6">
                    <h5 className="text-lg font-bold text-gray-900 mb-2">Analysis:</h5>
                    <p className="text-gray-800 font-serif leading-relaxed">{factCheckResult.reasoning}</p>
                  </div>

                  {/* Methodology */}
                  <div className="mb-6">
                    <h5 className="text-lg font-bold text-gray-900 mb-2">Methodology:</h5>
                    <p className="text-gray-700">{factCheckResult.methodology}</p>
                  </div>

                  {/* Supporting Evidence */}
                  {factCheckResult.supporting_evidence && factCheckResult.supporting_evidence.length > 0 && (
                    <div className="mb-6">
                      <h5 className="text-lg font-bold text-gray-900 mb-2">Supporting Evidence:</h5>
                      <ul className="space-y-2">
                        {factCheckResult.supporting_evidence.map((evidence: string, index: number) => (
                          <li key={index} className="flex items-start gap-2 text-gray-700">
                            <span className="text-green-600 font-bold mt-1">•</span>
                            <span>{evidence}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {/* Contradicting Evidence */}
                  {factCheckResult.contradicting_evidence && factCheckResult.contradicting_evidence.length > 0 && (
                    <div className="mb-6">
                      <h5 className="text-lg font-bold text-gray-900 mb-2">Contradicting Evidence:</h5>
                      <ul className="space-y-2">
                        {factCheckResult.contradicting_evidence.map((evidence: string, index: number) => (
                          <li key={index} className="flex items-start gap-2 text-gray-700">
                            <span className="text-red-600 font-bold mt-1">•</span>
                            <span>{evidence}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {/* Sources */}
                  {factCheckResult.sources && factCheckResult.sources.length > 0 && (
                    <div className="mb-6">
                      <h5 className="text-lg font-bold text-gray-900 mb-2">Sources Consulted:</h5>
                      <div className="space-y-2">
                        {factCheckResult.sources.slice(0, 5).map((source: any, index: number) => (
                          <div key={index} className="bg-gray-100 p-3 rounded hover:bg-gray-200 transition-colors">
                            <div className="flex items-start justify-between">
                              <div className="flex-1">
                                <a 
                                  href={source.url} 
                                  target="_blank" 
                                  rel="noopener noreferrer"
                                  className="font-semibold text-blue-600 hover:text-blue-800 hover:underline transition-colors"
                                >
                                  {source.title}
                                </a>
                                <p className="text-sm text-gray-600 mt-1">{source.source_name}</p>
                                <p className="text-xs text-gray-500">{new Date(source.published_date).toLocaleDateString()}</p>
                              </div>
                              <div className="text-xs text-gray-500">
                                Relevance: {Math.round(source.relevance_score * 100)}%
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Limitations */}
                  {factCheckResult.limitations && factCheckResult.limitations.length > 0 && (
                    <div className="mb-6">
                      <h5 className="text-lg font-bold text-gray-900 mb-2">Limitations:</h5>
                      <ul className="space-y-1">
                        {factCheckResult.limitations.map((limitation: string, index: number) => (
                          <li key={index} className="flex items-start gap-2 text-gray-600 text-sm">
                            <span className="text-orange-600 font-bold mt-1">•</span>
                            <span>{limitation}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  <div className="pt-4 border-t border-gray-300 text-sm text-gray-600">
                    <p>Fact-checked by: {factCheckResult.fact_checker}</p>
                    <p>Completed: {new Date(factCheckResult.created_at).toLocaleString()}</p>
                  </div>
                </div>
              )}

              {/* Recently Submitted Claims */}
              {submittedClaims.length > 0 && (
                <div className="mt-8 pt-6 border-t border-gray-400">
                  <h4 className="text-xl font-bold text-gray-900 mb-4">Recently Submitted Claims:</h4>
                  <div className="space-y-3">
                    {submittedClaims.slice(-3).map((submission, index) => (
                      <div key={index} className="bg-white border border-gray-300 p-4 rounded">
                        <div className="flex items-start justify-between">
                          <p className="text-gray-800 font-serif leading-relaxed flex-1">
                            "{submission.claim.length > 100 ? submission.claim.substring(0, 100) + '...' : submission.claim}"
                          </p>
                          <span className={`ml-4 text-sm font-semibold px-2 py-1 rounded ${
                            submission.result ? 
                              (submission.result.verdict === 'TRUE' ? 'text-green-600 bg-green-100' :
                               submission.result.verdict === 'FALSE' ? 'text-red-600 bg-red-100' :
                               submission.result.verdict === 'MISLEADING' ? 'text-yellow-600 bg-yellow-100' :
                               'text-gray-600 bg-gray-100') : 
                              'text-yellow-600 bg-yellow-100'
                          }`}>
                            {submission.result ? submission.result.verdict : 'UNDER REVIEW'}
                          </span>
                        </div>
                        <div className="mt-2 text-xs text-gray-500">
                          {new Date(submission.timestamp).toLocaleString()}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>



            {/* Vintage Footer */}
            <div className="mt-12 pt-8 border-t-2 border-gray-400">
              <div className="text-center text-sm text-gray-600 font-mono">
                <p>© 2024 Truth Herald. All rights reserved. | Established 2025</p>
                <p className="mt-2">"Dedicated to Truth, Justice, and the Public Good"</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <div className="bg-gray-800 text-white py-4">
        <div className="container mx-auto px-4 text-center">
          <div className="flex justify-center space-x-8">
            <Link href="/" className="hover:text-red-400 transition-colors font-semibold">
              HOME
            </Link>
            <Link href="/latest-news" className="hover:text-red-400 transition-colors font-semibold">
              LATEST NEWS
            </Link>
            <Link href="/fact-checking" className="text-red-400 font-bold">
              FACT-CHECKING
            </Link>
            <Link href="/sources" className="hover:text-red-400 transition-colors font-semibold">
              SOURCES
            </Link>
          </div>
        </div>
      </div>
    </div>
  )
}
