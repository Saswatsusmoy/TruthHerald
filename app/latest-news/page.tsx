'use client'

import Link from 'next/link'
import Navbar from '@/components/Navbar'
import { useState, useEffect } from 'react'

interface NewsArticle {
  id: number
  headline: string
  subheadline: string
  byline: string
  date: string
  content: string
  category: string
  readTime: string
  url?: string
  source?: string
  published?: string
}

export default function LatestNewsPage() {
  const [newsArticles, setNewsArticles] = useState<NewsArticle[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [lastUpdated, setLastUpdated] = useState<string | null>(null)
  const [fetchingRSS, setFetchingRSS] = useState(false)
  const [fetchMessage, setFetchMessage] = useState<string | null>(null)

  // Fallback message in case API fails
  const fallbackMessage = "No articles available. Please click 'Fetch RSS Feeds' to retrieve the latest news from our trusted sources."

  // Fetch latest news from API (loads from database)
  useEffect(() => {
    const fetchLatestNews = async () => {
      try {
        setLoading(true)
        setError(null)
        
        const response = await fetch('http://localhost:8000/latest-news?limit=10')
        const data = await response.json()
        
        if (!response.ok) {
          throw new Error(data.detail || 'Failed to load news')
        }
        
        if (data.success && data.articles && data.articles.length > 0) {
          setNewsArticles(data.articles)
          setLastUpdated(data.last_updated)
          setError(null)
        } else {
          // No articles in database - show empty state
          setNewsArticles([])
          setError(null)
        }
      } catch (err) {
        console.error('Error loading news:', err)
        setError(err instanceof Error ? err.message : 'Failed to load news')
        setNewsArticles([])
      } finally {
        setLoading(false)
      }
    }

    fetchLatestNews()
    
    // Refresh display from database every 5 minutes (does not fetch RSS feeds)
    const interval = setInterval(fetchLatestNews, 5 * 60 * 1000)
    return () => clearInterval(interval)
  }, [])

  // Fetch RSS feeds and store in database
  const handleFetchRSSFeeds = async () => {
    try {
      setFetchingRSS(true)
      setFetchMessage(null)
      setError(null)
      
      const response = await fetch('http://localhost:8000/refresh-news', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      })
      
      const data = await response.json()
      
      if (!response.ok) {
        throw new Error(data.detail || 'Failed to fetch RSS feeds')
      }
      
      if (data.success) {
        const message = data.total_in_database 
          ? `✅ Successfully fetched ${data.total_articles} articles from ${data.sources_count} sources. Database now contains ${data.total_in_database} total articles.`
          : `✅ Successfully fetched ${data.total_articles} articles from ${data.sources_count} sources and stored in database!`
        setFetchMessage(message)
        // Refresh the news list after successful fetch
        setTimeout(() => {
          window.location.reload()
        }, 2000)
      } else {
        throw new Error(data.error || 'Unknown error occurred')
      }
    } catch (err) {
      console.error('Error fetching RSS feeds:', err)
      setFetchMessage(`❌ Error: ${err instanceof Error ? err.message : 'Failed to fetch RSS feeds'}`)
    } finally {
      setFetchingRSS(false)
    }
  }

  // Get category color
  const getCategoryColor = (category: string) => {
    const colors: { [key: string]: string } = {
      'POLITICS': 'bg-red-600',
      'BUSINESS': 'bg-blue-600', 
      'TECHNOLOGY': 'bg-purple-600',
      'HEALTH': 'bg-green-600',
      'SPORTS': 'bg-orange-600',
      'SCIENCE': 'bg-teal-600',
      'ENTERTAINMENT': 'bg-pink-600',
      'WORLD': 'bg-indigo-600',
      'NEWS': 'bg-gray-600'
    }
    return colors[category] || 'bg-gray-600'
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
              <div className="font-bold text-lg">LATEST NEWS</div>
              <div>{new Date().toLocaleDateString('en-US', { 
                weekday: 'long', 
                year: 'numeric', 
                month: 'long', 
                day: 'numeric' 
              })}</div>
              {lastUpdated && (
                <div className="text-xs text-gray-300 mt-1">
                  Last updated: {new Date(lastUpdated).toLocaleTimeString()}
                </div>
              )}
              {loading && (
                <div className="text-xs text-yellow-300 mt-1">
                  🔄 Loading from database...
                </div>
              )}
              {error && (
                <div className="text-xs text-red-300 mt-1">
                  ⚠️ {error}
                </div>
              )}
            </span>
            <span>Price: $2.50</span>
          </div>
        </div>
      </div>

      {/* RSS Fetch Button Section */}
      <div className="bg-gray-100 border-b-2 border-gray-400 py-4">
        <div className="container mx-auto px-4">
          <div className="flex items-center justify-between">
            <div className="flex-1">
              {fetchMessage && (
                <div className={`text-sm font-mono px-4 py-2 rounded ${
                  fetchMessage.startsWith('✅') 
                    ? 'bg-green-100 text-green-800 border border-green-300' 
                    : 'bg-red-100 text-red-800 border border-red-300'
                }`}>
                  {fetchMessage}
                </div>
              )}
            </div>
            <button
              onClick={handleFetchRSSFeeds}
              disabled={fetchingRSS}
              className={`px-6 py-2 font-bold text-white transition-all duration-300 border-2 ${
                fetchingRSS
                  ? 'bg-gray-400 border-gray-500 cursor-not-allowed'
                  : 'bg-blue-600 hover:bg-blue-700 border-blue-800 hover:shadow-lg'
              }`}
            >
              {fetchingRSS ? (
                <span className="flex items-center gap-2">
                  <span className="animate-spin">🔄</span>
                  FETCHING RSS FEEDS...
                </span>
              ) : (
                <span className="flex items-center gap-2">
                  📡 FETCH RSS FEEDS
                </span>
              )}
            </button>
          </div>
          <div className="mt-2 text-xs text-gray-600 font-mono">
            Click to fetch latest articles from all RSS feeds and store in database
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="container mx-auto px-4 py-8">
        <div className="bg-white shadow-2xl border-2 border-gray-400">
          {/* Vintage Border Decoration */}
          <div className="border-4 border-double border-gray-600 p-8">
            
            {/* Empty State */}
            {!loading && newsArticles.length === 0 && (
              <div className="mb-12 text-center py-16">
                <div className="text-6xl mb-6">📰</div>
                <h2 className="text-3xl font-bold font-serif text-gray-900 mb-4">
                  NO ARTICLES FOUND
                </h2>
                <p className="text-xl text-gray-700 mb-8 max-w-2xl mx-auto">
                  No articles are currently available in the database. Click the "FETCH RSS FEEDS" button above 
                  to retrieve the latest news articles from all 50+ RSS feed sources. Articles will be stored 
                  in the database and available for browsing and fact-checking.
                </p>
                <div className="bg-gray-100 border-2 border-gray-400 p-6 max-w-xl mx-auto">
                  <p className="text-sm text-gray-600 font-mono">
                    💡 Articles are fetched manually on-demand and stored persistently. Once fetched, they remain 
                    available until you fetch again to update with the latest news.
                  </p>
                </div>
              </div>
            )}

            {/* Lead Story */}
            {newsArticles.length > 0 && (
              <div className="mb-12">
                <article className="border-b-2 border-gray-400 pb-8">
                  <div className="flex items-center gap-4 mb-4">
                    <span className={`${getCategoryColor(newsArticles[0].category)} text-white px-3 py-1 text-sm font-bold tracking-wider`}>
                      {newsArticles[0].category}
                    </span>
                    <span className="text-sm text-gray-600 font-mono">
                      {newsArticles[0].date}
                    </span>
                  </div>
                  
                  {newsArticles[0].url ? (
                    <a href={newsArticles[0].url} target="_blank" rel="noopener noreferrer" className="block hover:text-blue-700 transition-colors">
                      <h1 className="text-4xl md:text-6xl font-bold font-serif mb-4 leading-tight text-gray-900 hover:text-blue-700 transition-colors">
                        {newsArticles[0].headline}
                      </h1>
                    </a>
                  ) : (
                    <h1 className="text-4xl md:text-6xl font-bold font-serif mb-4 leading-tight text-gray-900">
                      {newsArticles[0].headline}
                    </h1>
                  )}
                
                <h2 className="text-xl md:text-2xl font-semibold text-gray-700 mb-6 italic">
                  {newsArticles[0].subheadline}
                </h2>
                
                <div className="flex items-center justify-between mb-6 text-sm text-gray-600">
                  <span className="font-mono">{newsArticles[0].byline}</span>
                  <span>{newsArticles[0].readTime}</span>
                </div>
                
                <div className="grid md:grid-cols-3 gap-6">
                  <div className="md:col-span-2">
                    <div className="text-6xl float-left mr-4 mb-2 font-serif leading-none">
                      📰
                    </div>
                    <div className="text-lg leading-relaxed text-gray-800 font-serif">
                      {newsArticles[0].content}
                    </div>
                  </div>
                  <div className="md:col-span-1">
                    {/* Vintage Ad Space */}
                    <div className="bg-gray-100 border-2 border-dashed border-gray-400 p-8 text-center">
                      <div className="text-gray-500 font-mono text-sm">
                        ADVERTISEMENT
                      </div>
                      <div className="mt-4 text-4xl">📰</div>
                    </div>
                  </div>
                </div>
                </article>
              </div>
            )}

            {/* Secondary Stories */}
            <div className="grid md:grid-cols-2 gap-8">
              {newsArticles.slice(1).map((article) => (
                <article key={article.id} className="border border-gray-300 p-6 bg-gray-50 hover:shadow-lg transition-shadow">
                  <div className="flex items-center gap-4 mb-4">
                    <span className={`${getCategoryColor(article.category)} text-white px-3 py-1 text-sm font-bold tracking-wider`}>
                      {article.category}
                    </span>
                    <span className="text-sm text-gray-600 font-mono">
                      {article.date}
                    </span>
                  </div>
                  
                  {article.url ? (
                    <a href={article.url} target="_blank" rel="noopener noreferrer" className="block hover:text-blue-700 transition-colors">
                      <h3 className="text-2xl font-bold font-serif mb-3 text-gray-900 leading-tight hover:text-blue-700 transition-colors">
                        {article.headline}
                      </h3>
                    </a>
                  ) : (
                    <h3 className="text-2xl font-bold font-serif mb-3 text-gray-900 leading-tight">
                      {article.headline}
                    </h3>
                  )}
                  
                  <h4 className="text-lg font-semibold text-gray-700 mb-4 italic">
                    {article.subheadline}
                  </h4>
                  
                  <div className="flex items-center justify-between mb-4 text-sm text-gray-600">
                    <span className="font-mono">{article.byline}</span>
                    <span>{article.readTime}</span>
                  </div>
                  
                  <div className="text-gray-800 font-serif leading-relaxed">
                    {article.content.substring(0, 200)}...
                  </div>
                  
                  <div className="mt-4 pt-4 border-t border-gray-300">
                    {article.url ? (
                      <a 
                        href={article.url} 
                        target="_blank" 
                        rel="noopener noreferrer"
                        className="text-red-600 hover:text-red-800 font-semibold transition-colors"
                      >
                        READ FULL ARTICLE →
                      </a>
                    ) : (
                      <button className="text-red-600 hover:text-red-800 font-semibold transition-colors">
                        CONTINUE READING →
                      </button>
                    )}
                  </div>
                </article>
              ))}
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
            <Link href="/latest-news" className="text-red-400 font-bold">
              LATEST NEWS
            </Link>
            <Link href="/fact-checking" className="hover:text-red-400 transition-colors font-semibold">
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
