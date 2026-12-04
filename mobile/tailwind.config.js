/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./src/**/*.{js,jsx,ts,tsx}', './App.tsx', './index.js'],
  presets: [require('nativewind/preset')],
  theme: {
    extend: {
      colors: {
        // ELIXYR design tokens
        'bg-primary': '#0A0A0A',
        'bg-secondary': '#1A1A1A',
        'bg-card': '#252525',
        'accent-crimson': '#DC143C',
        'accent-gold': '#FFD700',
        'text-primary': '#FFFFFF',
        'text-secondary': '#AAAAAA',
        'text-muted': '#666666',
        'border-subtle': '#333333',
        'status-approved': '#22C55E',
        'status-rejected': '#EF4444',
        'status-unresolved': '#F59E0B',
        'status-unverified': '#F59E0B',
        'status-verified': '#22C55E',
        'status-disputed': '#EF4444',
      },
      fontFamily: {
        sans: ['System'],
      },
    },
  },
  plugins: [],
};
