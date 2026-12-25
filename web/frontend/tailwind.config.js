/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx,ts,tsx}'],
  theme: {
    extend: {
      colors: {
        canvas: '#0B0F1A',
        surface: '#121826',
        elevated: '#182135',
        borderline: '#23304A',
        cyanBrand: '#22D3EE',
        amberBrand: '#F59E0B',
        emeraldBrand: '#10B981',
        coralBrand: '#F97316',
        roseBrand: '#F43F5E',
      },
      fontFamily: {
        sans: ['Inter', 'Segoe UI', 'system-ui', '-apple-system', 'sans-serif'],
        mono: ['JetBrains Mono', 'ui-monospace', 'SFMono-Regular', 'Menlo', 'monospace'],
      },
      boxShadow: {
        glowCyan: '0 0 24px rgba(34, 211, 238, 0.14)',
        glowEmerald: '0 0 20px rgba(16, 185, 129, 0.14)',
        card: '0 8px 30px rgba(0, 0, 0, 0.35)',
      },
    },
  },
  plugins: [],
};
