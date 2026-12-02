import { useEffect, useEffectEvent, useRef, useState, type FormEvent } from "react"

import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import type { Kana } from "@/data/kana"
import { isCorrectAnswer, shuffle } from "@/lib/kana-practice"
import { cn } from "@/lib/utils"

export type KanaResult = {
  kana: Kana
  correct: boolean
}

// How long "Correct" stays on screen before moving on
const CORRECT_DELAY_MS = 700

type Feedback = "correct" | "wrong" | null

type KanaSessionProps = {
  kana: Kana[]
  onFinish: (results: KanaResult[]) => void
  onQuit: () => void
}

export function KanaSession({ kana, onFinish, onQuit }: KanaSessionProps) {
  // Shuffled once when the session starts; the lazy initializer stops a re-shuffle on every render
  const [queue] = useState(() => shuffle(kana))
  const [index, setIndex] = useState(0)
  const [answer, setAnswer] = useState("")
  const [feedback, setFeedback] = useState<Feedback>(null)
  const [results, setResults] = useState<KanaResult[]>([])
  const inputRef = useRef<HTMLInputElement>(null)

  const current = queue[index]
  // Counts the current card as done once it has been answered
  const answeredCount = index + (feedback === null ? 0 : 1)

  function advance() {
    if (index + 1 >= queue.length) {
      onFinish(results)
      return
    }
    setIndex(index + 1)
    setAnswer("")
    setFeedback(null)
  }

  // useEffectEvent lets the timer call the latest advance() without restarting the timer
  const autoAdvance = useEffectEvent(advance)

  useEffect(() => {
    if (feedback !== "correct") return
    const timer = setTimeout(autoAdvance, CORRECT_DELAY_MS)
    // Cleared if the user presses Enter first, or leaves the session
    return () => clearTimeout(timer)
  }, [feedback])

  // Keep the cursor in the input for every new card
  useEffect(() => {
    inputRef.current?.focus()
  }, [index])

  function handleSubmit(event: FormEvent) {
    event.preventDefault()

    // Already answered: Enter moves on (skips the wait after a correct answer)
    if (feedback !== null) {
      advance()
      return
    }

    // An empty answer counts as "I don't know" and reveals the answer
    const correct = isCorrectAnswer(current, answer)
    setResults([...results, { kana: current, correct }])
    setFeedback(correct ? "correct" : "wrong")
  }

  return (
    <div className="space-y-8">
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <p className="text-sm text-muted-foreground tabular-nums">
            {answeredCount} / {queue.length}
          </p>
          <Button variant="ghost" size="sm" onClick={onQuit}>
            End practice
          </Button>
        </div>
        <div
          className="h-1 overflow-hidden rounded-full bg-muted"
          role="progressbar"
          aria-label="Progress"
          aria-valuemin={0}
          aria-valuemax={queue.length}
          aria-valuenow={answeredCount}
        >
          <div
            className="h-full bg-primary transition-[width] duration-300"
            style={{ width: `${(answeredCount / queue.length) * 100}%` }}
          />
        </div>
      </div>

      <p className="py-10 text-center font-jp text-8xl leading-none md:py-16 md:text-9xl" lang="ja">
        {current.char}
      </p>

      <form onSubmit={handleSubmit} className="mx-auto max-w-xs space-y-3">
        <Input
          ref={inputRef}
          value={answer}
          onChange={(event) => setAnswer(event.target.value)}
          // Stay focused while showing feedback, so Enter still works
          readOnly={feedback !== null}
          aria-label="Romaji"
          aria-invalid={feedback === "wrong"}
          autoFocus
          // Phone keyboards: no auto-capitals, autocorrect or suggestions
          autoCapitalize="none"
          autoCorrect="off"
          autoComplete="off"
          spellCheck={false}
          enterKeyHint={feedback === null ? "done" : "next"}
          className={cn(
            "h-12 text-center text-xl md:text-xl",
            feedback === "correct" && "border-primary"
          )}
        />

        {/* Fixed height so the layout doesn't jump when feedback appears */}
        <div className="min-h-12 text-center" aria-live="polite">
          {feedback === "correct" && <p className="font-medium text-primary">Correct</p>}
          {feedback === "wrong" && (
            <>
              <p className="font-medium text-destructive">
                {current.romaji.join(" / ")}
              </p>
              <p className="mt-1 text-sm text-muted-foreground">Press Enter to continue</p>
            </>
          )}
        </div>

        <Button type="submit" size="lg" className="w-full">
          {feedback === null ? "Check" : "Next"}
        </Button>
      </form>
    </div>
  )
}
