// Tailwind config. На экзамене обычно достаточно уже собранного static/css/tailwind.css.
// Если Tailwind установлен, можно пересобрать: npm run tailwind:build
module.exports = {
  content: [
    './templates/**/*.html',
    './core/**/*.py'
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#eff6ff',
          100: '#dbeafe',
          500: '#2563eb',
          600: '#1d4ed8',
          700: '#1e40af'
        }
      }
    }
  },
  plugins: []
}
