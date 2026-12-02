import type { Kana } from "@/data/kana"

/**
 * Fisher–Yates shuffle: every order is equally likely.
 * Returns a new array; the input is left untouched.
 */
export function shuffle<T>(items: readonly T[]): T[] {
  const result = [...items]
  // Walk backwards, swapping each item with a random one at or before it
  for (let i = result.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[result[i], result[j]] = [result[j], result[i]]
  }
  return result
}

/** "  Shi " → "shi", so stray spaces and capitals never count as mistakes. */
export function normalizeAnswer(input: string): string {
  return input.trim().toLowerCase()
}

export function isCorrectAnswer(kana: Kana, input: string): boolean {
  return kana.romaji.includes(normalizeAnswer(input))
}
