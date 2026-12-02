import { Layers, type LucideIcon } from "lucide-react"

// Each item has either a Lucide icon or a Japanese character used as its icon
export type NavItem = {
  to: string
  label: string
  icon?: LucideIcon
  glyph?: string
}

// Shared by the desktop sidebar and the phone bottom tabs, so they never drift apart
export const NAV_ITEMS: NavItem[] = [
  { to: "/flashcards", label: "Flashcards", icon: Layers },
  { to: "/kanji", label: "Kanji", glyph: "漢" },
  { to: "/hiragana", label: "Hiragana", glyph: "あ" },
  { to: "/katakana", label: "Katakana", glyph: "ア" },
]
