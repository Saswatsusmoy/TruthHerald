'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'

export default function Navbar() {
  const pathname = usePathname()

  const navItems = [
    { name: 'HOME', href: '/' },
    { name: 'LATEST NEWS', href: '/latest-news' },
    { name: 'FACT-CHECKING', href: '/fact-checking' },
    { name: 'SOURCES', href: '/sources' },
  ]

  return (
    <nav className="bg-gradient-to-r from-gray-800 to-gray-900 border-b-4 border-red-600 sticky top-0 z-50">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between py-3">
          {/* Logo */}
          <Link href="/" className="flex items-center space-x-3 group">
            <div className="text-2xl md:text-3xl font-bold font-serif text-white group-hover:text-red-400 transition-colors">
              <span className="text-red-400">TRUTH</span>
              <span className="text-white"> HERALD</span>
            </div>
            <div className="hidden md:block text-xs text-gray-300 italic">
              Est. 2025
            </div>
          </Link>

          {/* Navigation Items */}
          <div className="hidden md:flex space-x-1">
            {navItems.map((item) => (
              <Link
                key={item.name}
                href={item.href}
                className={`px-3 py-2 text-sm font-semibold transition-all duration-300 ${
                  pathname === item.href
                    ? 'bg-red-600 text-white'
                    : 'text-gray-300 hover:text-red-400 hover:bg-gray-700'
                }`}
              >
                {item.name}
              </Link>
            ))}
          </div>

          {/* Mobile Menu Button */}
          <div className="md:hidden">
            <button className="text-white hover:text-red-400 transition-colors">
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
              </svg>
            </button>
          </div>
        </div>

        {/* Mobile Navigation */}
        <div className="md:hidden border-t border-gray-700">
          <div className="py-2 space-y-1">
            {navItems.map((item) => (
              <Link
                key={item.name}
                href={item.href}
                className={`block px-4 py-2 text-sm font-semibold transition-all duration-300 ${
                  pathname === item.href
                    ? 'bg-red-600 text-white'
                    : 'text-gray-300 hover:text-red-400 hover:bg-gray-700'
                }`}
              >
                {item.name}
              </Link>
            ))}
          </div>
        </div>
      </div>
    </nav>
  )
}
