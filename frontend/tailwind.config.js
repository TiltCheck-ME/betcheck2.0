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
        neon: {
          green: '#00FF88',
          blue: '#00D4FF',
          purple: '#8B5CF6',
          pink: '#FF0080',
          yellow: '#FFFF00',
        },
        dark: {
          bg: '#0A0A0F',
          card: '#151520',
          border: '#2A2A3A',
        }
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
    },
  },
  plugins: [],
}

