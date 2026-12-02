import { Layers, type LucideIcon } from "lucide-react"

// Each item has either a Lucide icon or a Japanese character used as its icon
export type NavItem = {
  to: string
  label: string
  icon?: LucideIcon
  glyph?: string
  // Not built yet: left out of the navigation until it's ready
  hidden?: boolean
}

const ALL_NAV_ITEMS: NavItem[] = [
  { to: "/flashcards", label: "Flashcards", icon: Layers, hidden: true },
  { to: "/kanji", label: "Kanji", glyph: "漢", hidden: true },
  { to: "/hiragana", label: "Hiragana", glyph: "あ" },
  { to: "/katakana", label: "Katakana", glyph: "ア" },
]

// Shared by the desktop sidebar and the phone bottom tabs, so they never drift apart
export const NAV_ITEMS = ALL_NAV_ITEMS.filter((item) => !item.hidden)

// Where "/" sends you: the first visible section
export const HOME_PATH = NAV_ITEMS[0].to
