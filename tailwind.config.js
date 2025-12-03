/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './pages/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
    './app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        'newspaper': {
          'cream': '#f7f3e9',
          'sepia': '#8b7355',
          'ink': '#2c2c2c',
          'red': '#8b0000',
        },
        'glass': {
          'light': 'rgba(255, 255, 255, 0.1)',
          'medium': 'rgba(255, 255, 255, 0.2)',
          'dark': 'rgba(0, 0, 0, 0.1)',
        }
      },
      fontFamily: {
        'serif': ['Times New Roman', 'serif'],
        'headline': ['Georgia', 'serif'],
      },
      backdropBlur: {
        'xs': '2px',
      },
      boxShadow: {
        'glass': '0 8px 32px 0 rgba(31, 38, 135, 0.37)',
        'newspaper': '0 4px 8px rgba(0, 0, 0, 0.3)',
      }
    },
  },
  plugins: [],
}
