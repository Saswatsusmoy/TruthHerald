import Link from 'next/link'
import Navbar from '@/components/Navbar'

export default function Home() {
  const featuredStories = [
    {
      id: 1,
      headline: "WELCOME TO TRUTH HERALD",
      subheadline: "Your trusted source for verified news and fact-checking",
      excerpt: "Truth Herald is a comprehensive fact-checking platform that aggregates news from over 50 trusted RSS sources. We use advanced AI and RAG technology to verify claims and provide accurate information to help you navigate the complex information landscape.",
      category: "ABOUT",
      date: new Date().toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' })
    },
    {
      id: 2,
      headline: "HOW OUR FACT-CHECKING WORKS",
      subheadline: "Advanced AI-powered verification with human oversight",
      excerpt: "Our fact-checking system uses Google's Gemini AI combined with Retrieval-Augmented Generation (RAG) to analyze claims against our database of verified news articles. We scrape full article content, cross-reference multiple sources, and provide transparent verdicts with supporting evidence.",
      category: "TECHNOLOGY",
      date: new Date().toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' })
    },
    {
      id: 3,
      headline: "COMPREHENSIVE NEWS COVERAGE",
      subheadline: "Aggregating news from 50+ trusted RSS sources",
      excerpt: "We monitor RSS feeds from major international and Indian news sources, including BBC, CNN, Reuters, Times of India, NDTV, and many more. All articles are stored in our database and made searchable for fact-checking purposes.",
      category: "SOURCES",
      date: new Date().toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' })
    }
  ]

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
              <div className="font-bold text-lg">HOME</div>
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
            
            {/* Hero Section */}
            <div className="text-center mb-12 border-b-4 border-gray-400 pb-8">
              <h2 className="text-5xl font-bold font-serif text-gray-900 mb-4">
                WELCOME TO TRUTH HERALD
              </h2>
              <p className="text-xl text-gray-700 italic mb-6">
                "Where Facts Meet the Press"
              </p>
              <div className="w-32 h-1 bg-red-600 mx-auto mb-6"></div>
              <p className="text-lg text-gray-800 max-w-3xl mx-auto leading-relaxed">
                Truth Herald is a modern fact-checking platform that combines AI-powered verification with 
                comprehensive news aggregation. Use our tools to verify claims, browse the latest news from 
                trusted sources, and explore our network of 50+ RSS feeds from major news organizations worldwide.
              </p>
            </div>

            {/* Navigation Cards */}
            <div className="grid md:grid-cols-3 gap-8 mb-12">
              
              {/* Latest News Card */}
              <Link href="/latest-news" className="group">
                <div className="border-2 border-gray-400 p-8 bg-gray-50 hover:border-red-400 transition-all duration-300 hover:shadow-lg">
                  <div className="text-center">
                    <div className="text-6xl mb-4 group-hover:scale-110 transition-transform">📰</div>
                    <h3 className="text-2xl font-bold font-serif text-gray-900 mb-4">
                      LATEST NEWS
                    </h3>
                    <p className="text-gray-700 mb-6 leading-relaxed">
                      Browse the latest news articles aggregated from 50+ trusted RSS sources. 
                      Articles are fetched on-demand and stored in our database for fact-checking purposes.
                    </p>
                    <div className="bg-red-600 text-white px-6 py-2 font-bold hover:bg-red-700 transition-colors">
                      READ NEWS
                    </div>
                  </div>
                </div>
              </Link>

              {/* Fact-Checking Card */}
              <Link href="/fact-checking" className="group">
                <div className="border-2 border-gray-400 p-8 bg-gray-50 hover:border-red-400 transition-all duration-300 hover:shadow-lg">
                  <div className="text-center">
                    <div className="text-6xl mb-4 group-hover:scale-110 transition-transform">🔍</div>
                    <h3 className="text-2xl font-bold font-serif text-gray-900 mb-4">
                      FACT-CHECKING
                    </h3>
                    <p className="text-gray-700 mb-6 leading-relaxed">
                      Submit any claim or news snippet for AI-powered fact-checking. Our system uses 
                      Google Gemini AI and RAG technology to analyze claims against verified news sources 
                      and provide detailed verdicts with supporting evidence.
                    </p>
                    <div className="bg-red-600 text-white px-6 py-2 font-bold hover:bg-red-700 transition-colors">
                      VERIFY FACTS
                    </div>
                  </div>
                </div>
              </Link>

              {/* Sources Card */}
              <Link href="/sources" className="group">
                <div className="border-2 border-gray-400 p-8 bg-gray-50 hover:border-red-400 transition-all duration-300 hover:shadow-lg">
                  <div className="text-center">
                    <div className="text-6xl mb-4 group-hover:scale-110 transition-transform">📚</div>
                    <h3 className="text-2xl font-bold font-serif text-gray-900 mb-4">
                      SOURCES
                    </h3>
                    <p className="text-gray-700 mb-6 leading-relaxed">
                      View detailed information about all 50+ RSS feed sources we monitor, including 
                      international news outlets (BBC, CNN, Reuters) and Indian news sources (Times of India, 
                      NDTV, The Hindu, and more). See statistics, fetch status, and article counts.
                    </p>
                    <div className="bg-red-600 text-white px-6 py-2 font-bold hover:bg-red-700 transition-colors">
                      VIEW SOURCES
                    </div>
                  </div>
                </div>
              </Link>
            </div>

            {/* Featured Stories */}
            <div className="border-t-4 border-gray-400 pt-8">
              <h3 className="text-3xl font-bold font-serif text-gray-900 mb-8 text-center">
                FEATURED STORIES
              </h3>
              
              <div className="grid md:grid-cols-3 gap-6">
                {featuredStories.map((story, index) => (
                  <article key={story.id} className="border-2 border-gray-300 p-6 bg-gray-50 hover:border-red-400 transition-colors">
                    <div className="flex items-center gap-3 mb-4">
                      <span className="bg-red-600 text-white px-3 py-1 text-sm font-bold tracking-wider">
                        {story.category}
                      </span>
                      <span className="text-sm text-gray-600 font-mono">
                        {story.date}
                      </span>
                    </div>
                    
                    <h4 className="text-xl font-bold font-serif text-gray-900 mb-3 leading-tight">
                      {story.headline}
                    </h4>
                    
                    <h5 className="text-lg font-semibold text-gray-700 mb-4 italic">
                      {story.subheadline}
                    </h5>
                    
                    <p className="text-gray-800 leading-relaxed mb-4">
                      {story.excerpt}
                    </p>
                    
                    <div className="pt-4 border-t border-gray-300">
                      <button className="text-red-600 hover:text-red-800 font-semibold transition-colors">
                        READ MORE →
                      </button>
                    </div>
                  </article>
                ))}
              </div>
            </div>

            {/* About Section */}
            <div className="mt-12 bg-gray-100 border-2 border-gray-400 p-8">
              <div className="grid md:grid-cols-2 gap-8">
                <div>
                  <h3 className="text-2xl font-bold font-serif text-gray-900 mb-4">
                    OUR MISSION
                  </h3>
                  <p className="text-gray-800 leading-relaxed">
                    Truth Herald is dedicated to combating misinformation through advanced AI-powered 
                    fact-checking. We aggregate news from trusted sources, verify claims using cutting-edge 
                    technology, and provide transparent, evidence-based verdicts to help users make informed decisions.
                  </p>
                </div>
                <div>
                  <h3 className="text-2xl font-bold font-serif text-gray-900 mb-4">
                    OUR STANDARDS
                  </h3>
                  <ul className="text-gray-800 space-y-2">
                    <li>• AI-powered fact-checking with Google Gemini</li>
                    <li>• RAG (Retrieval-Augmented Generation) technology</li>
                    <li>• Web scraping for full article content</li>
                    <li>• 50+ trusted RSS feed sources</li>
                    <li>• Transparent evidence and source citations</li>
                    <li>• Real-time news aggregation and storage</li>
                  </ul>
                </div>
              </div>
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
            <Link href="/" className="text-red-400 font-bold">
              HOME
            </Link>
            <Link href="/latest-news" className="hover:text-red-400 transition-colors font-semibold">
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