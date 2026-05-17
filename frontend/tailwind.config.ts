// Tamas Lippenyi
// 2026-05-17
// lippi@lippi.hu
//
// Tailwind CSS configuration for Plex Retention Manager.
// Dark mode is enabled via the 'class' strategy so the admin UI
// defaults to dark mode (typical for media server dashboards).

import type { Config } from 'tailwindcss'
import forms from '@tailwindcss/forms'

export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        // Plex-inspired brand colour
        plex: {
          DEFAULT: '#e5a00d',
          dark: '#cc8f0b',
        },
      },
    },
  },
  plugins: [forms],
} satisfies Config
