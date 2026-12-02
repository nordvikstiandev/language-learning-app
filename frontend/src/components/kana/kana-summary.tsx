import { Button } from "@/components/ui/button"
import type { Kana } from "@/data/kana"

import type { KanaResult } from "./kana-session"

type KanaSummaryProps = {
  results: KanaResult[]
  onPracticeMissed: (kana: Kana[]) => void
  onPracticeAgain: () => void
  onChangeSelection: () => void
}

export function KanaSummary({
  results,
  onPracticeMissed,
  onPracticeAgain,
  onChangeSelection,
}: KanaSummaryProps) {
  const missed = results.filter((result) => !result.correct).map((result) => result.kana)
  const score = results.length - missed.length
  const percent = Math.round((score / results.length) * 100)

  return (
    <div className="space-y-10">
      <div>
        <h2 className="text-lg font-medium">Practice complete</h2>
        <p className="mt-4 flex items-baseline gap-3">
          <span className="text-5xl font-semibold tracking-tight tabular-nums">
            {score} / {results.length}
          </span>
          <span className="text-muted-foreground tabular-nums">{percent}%</span>
        </p>
      </div>

      <section aria-label="Missed characters">
        <h3 className="text-xs font-medium tracking-wide text-muted-foreground uppercase">
          Missed <span className="font-normal">· {missed.length}</span>
        </h3>
        {missed.length === 0 ? (
          <p className="mt-3 text-muted-foreground">No mistakes this time.</p>
        ) : (
          // Same layout as the setup chart, so the missed kana are easy to review
          <ul className="mt-3 flex flex-wrap gap-x-2 gap-y-4">
            {missed.map((kana) => (
              <li key={kana.char} className="flex min-w-12 flex-col items-center">
                <span className="font-jp text-2xl leading-tight" lang="ja">
                  {kana.char}
                </span>
                <span className="mt-1 text-sm text-muted-foreground">{kana.romaji[0]}</span>
              </li>
            ))}
          </ul>
        )}
      </section>

      <div className="flex flex-col gap-2 border-t pt-6 sm:flex-row">
        {missed.length > 0 && (
          <Button size="lg" className="px-6" onClick={() => onPracticeMissed(missed)}>
            Practice missed only
          </Button>
        )}
        {/* The main button when there's nothing to retry */}
        <Button
          size="lg"
          variant={missed.length > 0 ? "outline" : "default"}
          className="px-6"
          onClick={onPracticeAgain}
        >
          Practice again
        </Button>
        <Button size="lg" variant="ghost" className="px-6 sm:ml-auto" onClick={onChangeSelection}>
          Change selection
        </Button>
      </div>
    </div>
  )
}
