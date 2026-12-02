import { createContext, useContext } from "react"

export type Theme = "light" | "dark" | "system"

// Must match the key read by the inline script in index.html
export const THEME_STORAGE_KEY = "theme"

type ThemeContextValue = {
  theme: Theme
  setTheme: (theme: Theme) => void
}

export const ThemeContext = createContext<ThemeContextValue | null>(null)

export function useTheme() {
  const context = useContext(ThemeContext)
  if (context === null) {
    throw new Error("useTheme must be used inside <ThemeProvider>")
  }
  return context
}
