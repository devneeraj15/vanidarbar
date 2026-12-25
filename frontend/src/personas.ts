export type Language = 'urdu' | 'hindi' | 'marathi'
export type UrduEngine = 'edge' | 'sarvam'

export const LANGUAGES: Record<Language, { tab: string; styles: { id: string; label: string }[] }> = {
  urdu: {
    tab: 'Urdu',
    styles: [
      { id: 'nawab', label: 'Lucknowi Nawab' },
      { id: 'ghalib', label: "Ghalib's Sher" },
      { id: 'roast', label: 'Polite Roast' },
    ],
  },
  hindi: {
    tab: 'Hindi दोहा',
    styles: [
      { id: 'doha', label: 'Kabir ka Doha' },
      { id: 'rajdarbar', label: 'Raj Darbar' },
    ],
  },
  marathi: {
    tab: 'Marathi अभंग / पुणेरी',
    styles: [
      { id: 'puneri', label: 'Puneri Tomna' },
      { id: 'abhanga', label: 'Tukaram Abhanga' },
      { id: 'darbar_mr', label: 'Peshwai Darbar' },
    ],
  },
}

export const VERSE = new Set(['ghalib', 'doha', 'abhanga'])

export const styleLabel = (language: Language, style: string) =>
  LANGUAGES[language].styles.find((s) => s.id === style)?.label ?? style

export const STARTERS = [
  'My flatmate finished my leftover biryani and left the empty box in the fridge like a trophy',
  'I joined a gym in January, paid for the whole year, and I have gone exactly twice',
  'My mom called me five times during my date just to ask if I had eaten',
]
