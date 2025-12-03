'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import Navbar from '@/components/Navbar'

interface FeedInfo {
  url: string
  domain: string
  name: string
  article_count_7d: number
  status: string
  last_fetch: string | null
  articles_fetched: number
}

interface SourcesData {
  success: boolean
  total_feeds: number
  total_articles_7d: number
  total_articles_30d: number
  international_feeds: FeedInfo[]
  indian_feeds: FeedInfo[]
  timestamp: string
}

export default function SourcesPage() {
  const [sourcesData, setSourcesData] = useState<SourcesData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const fetchSources = async () => {
      try {
        setLoading(true)
        setError(null)
        const response = await fetch('http://localhost:8000/sources')
        
        if (!response.ok) {
          const errorData = await response.json().catch(() => ({ error: `HTTP ${response.status}` }))
          throw new Error(errorData.error || errorData.detail || `HTTP ${response.status}: ${response.statusText}`)
        }
        
        const data = await response.json()
        console.log('Received data:', data) // Debug log
        
        // Handle both success and error responses
        if (data && data.success === true) {
          setSourcesData({
            ...data,
            international_feeds: Array.isArray(data.international_feeds) ? data.international_feeds : [],
            indian_feeds: Array.isArray(data.indian_feeds) ? data.indian_feeds : [],
            total_feeds: data.total_feeds || 0,
            total_articles_7d: data.total_articles_7d || 0,
            total_articles_30d: data.total_articles_30d || 0,
          })
        } else if (data && data.success === false) {
          // Backend returned an error response
          throw new Error(data.error || data.detail || 'Backend returned an error')
        } else {
          // Response doesn't have success field - try to use it anyway if it has the required fields
          if (data && (Array.isArray(data.international_feeds) || Array.isArray(data.indian_feeds))) {
            setSourcesData({
              success: true,
              ...data,
              international_feeds: Array.isArray(data.international_feeds) ? data.international_feeds : [],
              indian_feeds: Array.isArray(data.indian_feeds) ? data.indian_feeds : [],
              total_feeds: data.total_feeds || 0,
              total_articles_7d: data.total_articles_7d || 0,
              total_articles_30d: data.total_articles_30d || 0,
            })
          } else {
            throw new Error(`Invalid response format. Received: ${JSON.stringify(data).substring(0, 200)}`)
          }
        }
      } catch (err) {
        const errorMessage = err instanceof Error ? err.message : 'Unknown error'
        setError(errorMessage)
        console.error('Error fetching sources:', err)
        console.error('Error details:', err)
      } finally {
        setLoading(false)
      }
    }

    fetchSources()
  }, [])

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'success':
        return 'bg-green-200 text-green-800'
      case 'error':
        return 'bg-red-200 text-red-800'
      case 'timeout':
        return 'bg-yellow-200 text-yellow-800'
      default:
        return 'bg-gray-200 text-gray-800'
    }
  }

  const formatDate = (dateString: string | null) => {
    if (!dateString) return 'Never'
    try {
      const date = new Date(dateString)
      return date.toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    } catch {
      return 'Invalid date'
    }
  }

  const methodology = [
    "All RSS feeds are monitored continuously and articles are fetched manually on demand",
    "Sources are categorized by region (International and Indian) for better organization",
    "Each source's reliability is tracked through successful fetch rates and article counts",
    "Articles from all sources are stored in a persistent database for fact-checking",
    "Sources are regularly reviewed based on fetch success rates and content quality",
    "The system uses advanced web scraping to extract full article content when available"
  ]

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-b from-amber-50 via-yellow-50 to-orange-100">
        <Navbar />
        <div className="container mx-auto px-4 py-8">
          <div className="text-center">
            <div className="text-4xl font-bold font-serif text-gray-900 mb-4">Loading Sources...</div>
            <div className="text-gray-600">Fetching RSS feed information...</div>
          </div>
        </div>
      </div>
    )
  }

  if (error || !sourcesData || !sourcesData.success) {
    return (
      <div className="min-h-screen bg-gradient-to-b from-amber-50 via-yellow-50 to-orange-100">
        <Navbar />
        <div className="container mx-auto px-4 py-8">
          <div className="text-center">
            <div className="text-4xl font-bold font-serif text-red-600 mb-4">Error Loading Sources</div>
            <div className="text-gray-600">{error || 'Failed to load sources data'}</div>
            <div className="mt-4 text-sm text-gray-500">
              Please ensure the backend server is running on http://localhost:8000
            </div>
          </div>
        </div>
      </div>
    )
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
              <div className="font-bold text-lg">RSS FEED SOURCES</div>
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
            
            {/* Sources Header with Statistics */}
            <div className="text-center mb-12 border-b-4 border-gray-400 pb-8">
              <h2 className="text-5xl font-bold font-serif text-gray-900 mb-4">
                OUR RSS FEED SOURCES
              </h2>
              <p className="text-xl text-gray-700 italic mb-6">
                "Comprehensive News Coverage from Trusted Sources"
              </p>
              
              {/* Statistics Cards */}
              <div className="grid md:grid-cols-3 gap-6 mt-8">
                <div className="bg-gradient-to-br from-blue-50 to-blue-100 border-2 border-blue-300 p-6 rounded">
                  <div className="text-4xl font-bold text-blue-800 mb-2">{sourcesData.total_feeds || 0}</div>
                  <div className="text-sm font-semibold text-blue-700">Total RSS Feeds</div>
                </div>
                <div className="bg-gradient-to-br from-green-50 to-green-100 border-2 border-green-300 p-6 rounded">
                  <div className="text-4xl font-bold text-green-800 mb-2">{sourcesData.total_articles_7d || 0}</div>
                  <div className="text-sm font-semibold text-green-700">Articles (Last 7 Days)</div>
                </div>
                <div className="bg-gradient-to-br from-purple-50 to-purple-100 border-2 border-purple-300 p-6 rounded">
                  <div className="text-4xl font-bold text-purple-800 mb-2">{sourcesData.total_articles_30d || 0}</div>
                  <div className="text-sm font-semibold text-purple-700">Articles (Last 30 Days)</div>
                </div>
              </div>
            </div>

            {/* Methodology Section */}
            <div className="mb-12 bg-gray-100 border-2 border-gray-400 p-8">
              <h3 className="text-3xl font-bold font-serif text-gray-900 mb-6 text-center">
                OUR METHODOLOGY
              </h3>
              <div className="grid md:grid-cols-2 gap-6">
                <div>
                  <h4 className="text-lg font-bold text-gray-900 mb-4">Source Management:</h4>
                  <ul className="space-y-2 text-sm text-gray-700">
                    {methodology.slice(0, 3).map((item, index) => (
                      <li key={index} className="flex items-start gap-2">
                        <span className="text-red-600 font-bold mt-1">•</span>
                        <span>{item}</span>
                      </li>
                    ))}
                  </ul>
                </div>
                <div>
                  <h4 className="text-lg font-bold text-gray-900 mb-4">Quality Assurance:</h4>
                  <ul className="space-y-2 text-sm text-gray-700">
                    {methodology.slice(3).map((item, index) => (
                      <li key={index} className="flex items-start gap-2">
                        <span className="text-red-600 font-bold mt-1">•</span>
                        <span>{item}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>

            {/* International Sources */}
            <div className="mb-12 border-2 border-gray-400 bg-gray-50 p-8">
              <div className="text-center mb-8">
                <h3 className="text-4xl font-bold font-serif text-gray-900 mb-2">
                  INTERNATIONAL NEWS SOURCES
                </h3>
                <p className="text-gray-700 italic">Global news coverage from established international media</p>
                <div className="w-32 h-1 bg-blue-600 mx-auto mt-4"></div>
                <div className="mt-4 text-sm text-gray-600">
                  {(sourcesData.international_feeds || []).length} sources • {(sourcesData.international_feeds || []).reduce((sum, f) => sum + f.article_count_7d, 0)} articles (7 days)
                </div>
              </div>
              
              <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
                {(sourcesData.international_feeds || []).map((feed, index) => (
                  <div key={index} className="bg-white border-2 border-gray-300 p-6 hover:border-blue-400 transition-all hover:shadow-lg">
                    <div className="flex items-start justify-between mb-4">
                      <div className="flex-1">
                        <h4 className="text-lg font-bold font-serif text-gray-900 mb-2">
                          {feed.name}
                        </h4>
                        <div className="text-xs text-gray-500 font-mono mb-2 break-all">
                          {feed.domain}
                        </div>
                      </div>
                      <div className={`px-2 py-1 rounded text-xs font-bold ${getStatusColor(feed.status)}`}>
                        {feed.status.toUpperCase()}
                      </div>
                    </div>
                    
                    <div className="space-y-2 mb-4">
                      <div className="flex justify-between text-sm">
                        <span className="text-gray-600">Articles (7d):</span>
                        <span className="font-bold text-gray-900">{feed.article_count_7d}</span>
                      </div>
                      <div className="flex justify-between text-sm">
                        <span className="text-gray-600">Last Fetch:</span>
                        <span className="font-mono text-gray-700">{formatDate(feed.last_fetch)}</span>
                      </div>
                      {feed.articles_fetched > 0 && (
                        <div className="flex justify-between text-sm">
                          <span className="text-gray-600">Last Batch:</span>
                          <span className="font-bold text-gray-900">{feed.articles_fetched}</span>
                        </div>
                      )}
                    </div>
                    
                    <div className="pt-4 border-t border-gray-200">
                      <a 
                        href={feed.url} 
                        target="_blank" 
                        rel="noopener noreferrer"
                        className="text-blue-600 hover:text-blue-800 font-semibold transition-colors text-sm flex items-center gap-2"
                      >
                        View RSS Feed →
                      </a>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Indian Sources */}
            <div className="mb-12 border-2 border-gray-400 bg-gray-50 p-8">
              <div className="text-center mb-8">
                <h3 className="text-4xl font-bold font-serif text-gray-900 mb-2">
                  INDIAN NEWS SOURCES
                </h3>
                <p className="text-gray-700 italic">Comprehensive coverage of Indian news and current affairs</p>
                <div className="w-32 h-1 bg-orange-600 mx-auto mt-4"></div>
                <div className="mt-4 text-sm text-gray-600">
                  {(sourcesData.indian_feeds || []).length} sources • {(sourcesData.indian_feeds || []).reduce((sum, f) => sum + f.article_count_7d, 0)} articles (7 days)
                </div>
              </div>
              
              <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
                {(sourcesData.indian_feeds || []).map((feed, index) => (
                  <div key={index} className="bg-white border-2 border-gray-300 p-6 hover:border-orange-400 transition-all hover:shadow-lg">
                    <div className="flex items-start justify-between mb-4">
                      <div className="flex-1">
                        <h4 className="text-lg font-bold font-serif text-gray-900 mb-2">
                          {feed.name}
                        </h4>
                        <div className="text-xs text-gray-500 font-mono mb-2 break-all">
                          {feed.domain}
                        </div>
                      </div>
                      <div className={`px-2 py-1 rounded text-xs font-bold ${getStatusColor(feed.status)}`}>
                        {feed.status.toUpperCase()}
                      </div>
                    </div>
                    
                    <div className="space-y-2 mb-4">
                      <div className="flex justify-between text-sm">
                        <span className="text-gray-600">Articles (7d):</span>
                        <span className="font-bold text-gray-900">{feed.article_count_7d}</span>
                      </div>
                      <div className="flex justify-between text-sm">
                        <span className="text-gray-600">Last Fetch:</span>
                        <span className="font-mono text-gray-700">{formatDate(feed.last_fetch)}</span>
                      </div>
                      {feed.articles_fetched > 0 && (
                        <div className="flex justify-between text-sm">
                          <span className="text-gray-600">Last Batch:</span>
                          <span className="font-bold text-gray-900">{feed.articles_fetched}</span>
                        </div>
                      )}
                    </div>
                    
                    <div className="pt-4 border-t border-gray-200">
                      <a 
                        href={feed.url} 
                        target="_blank" 
                        rel="noopener noreferrer"
                        className="text-orange-600 hover:text-orange-800 font-semibold transition-colors text-sm flex items-center gap-2"
                      >
                        View RSS Feed →
                      </a>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Status Legend */}
            <div className="mt-12 bg-gray-100 border-2 border-gray-400 p-8">
              <h3 className="text-2xl font-bold font-serif text-gray-900 mb-6 text-center">
                FEED STATUS INDICATORS
              </h3>
              <div className="grid md:grid-cols-4 gap-6">
                <div className="text-center">
                  <div className="w-16 h-16 bg-green-200 border-2 border-green-400 rounded-full mx-auto mb-4 flex items-center justify-center">
                    <span className="text-green-800 font-bold text-xl">✓</span>
                  </div>
                  <h4 className="font-bold text-gray-900 mb-2">SUCCESS</h4>
                  <p className="text-sm text-gray-700">Feed fetched successfully in last attempt</p>
                </div>
                <div className="text-center">
                  <div className="w-16 h-16 bg-red-200 border-2 border-red-400 rounded-full mx-auto mb-4 flex items-center justify-center">
                    <span className="text-red-800 font-bold text-xl">✗</span>
                  </div>
                  <h4 className="font-bold text-gray-900 mb-2">ERROR</h4>
                  <p className="text-sm text-gray-700">Feed fetch encountered an error</p>
                </div>
                <div className="text-center">
                  <div className="w-16 h-16 bg-yellow-200 border-2 border-yellow-400 rounded-full mx-auto mb-4 flex items-center justify-center">
                    <span className="text-yellow-800 font-bold text-xl">⏱</span>
                  </div>
                  <h4 className="font-bold text-gray-900 mb-2">TIMEOUT</h4>
                  <p className="text-sm text-gray-700">Feed fetch timed out</p>
                </div>
                <div className="text-center">
                  <div className="w-16 h-16 bg-gray-200 border-2 border-gray-400 rounded-full mx-auto mb-4 flex items-center justify-center">
                    <span className="text-gray-800 font-bold text-xl">?</span>
                  </div>
                  <h4 className="font-bold text-gray-900 mb-2">UNKNOWN</h4>
                  <p className="text-sm text-gray-700">Feed status not yet determined</p>
                </div>
              </div>
            </div>

            {/* Information Footer */}
            <div className="mt-12 pt-8 border-t-2 border-gray-400">
              <div className="text-center text-sm text-gray-600 font-mono space-y-2">
                <p>© 2024 Truth Herald. All rights reserved. | Established 2025</p>
                <p>"Dedicated to Truth, Justice, and the Public Good"</p>
                <p className="text-xs mt-4">
                  Last updated: {sourcesData.timestamp ? new Date(sourcesData.timestamp).toLocaleString() : 'N/A'}
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
