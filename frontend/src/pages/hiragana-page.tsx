import { useState } from "react"

import { KanaSetup } from "@/components/kana/kana-setup"
import { type Kana } from "@/data/kana"

export function HiraganaPage() {
  // Temporary: shows what was picked. Replaced by the practice screen in the next step.
  const [started, setStarted] = useState<Kana[] | null>(null)

  return (
    <section>
      <h1 className="text-2xl font-semibold tracking-tight">Hiragana</h1>
      <div className="mt-8">
        {started === null ? (
          <KanaSetup script="hiragana" onStart={setStarted} />
        ) : (
          <p className="text-muted-foreground">
            Starting with {started.length} characters. The practice screen comes in the next step.
          </p>
        )}
      </div>
    </section>
  )
}
