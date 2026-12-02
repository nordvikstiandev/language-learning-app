import { useState } from "react"

import { Button } from "@/components/ui/button"
import type { Kana, KanaScript } from "@/data/kana"

import { KanaSession, type KanaResult } from "./kana-session"
import { KanaSetup } from "./kana-setup"

// Which screen is showing, plus the data that screen needs
type Phase =
  | { name: "setup" }
  | { name: "practice"; kana: Kana[]; sessionId: number }
  | { name: "summary"; results: KanaResult[] }

export function KanaPractice({ script }: { script: KanaScript }) {
  const [phase, setPhase] = useState<Phase>({ name: "setup" })

  // A new sessionId gives <KanaSession> a fresh key, so every run starts clean and re-shuffled
  const startPractice = (kana: Kana[]) =>
    setPhase({ name: "practice", kana, sessionId: Date.now() })

  if (phase.name === "practice") {
    return (
      <KanaSession
        key={phase.sessionId}
        kana={phase.kana}
        onFinish={(results) => setPhase({ name: "summary", results })}
        onQuit={() => setPhase({ name: "setup" })}
      />
    )
  }

  if (phase.name === "summary") {
    // Temporary: replaced by the summary screen in the next step
    const score = phase.results.filter((result) => result.correct).length
    return (
      <div className="space-y-4">
        <p>
          {score} / {phase.results.length} correct
        </p>
        <Button onClick={() => setPhase({ name: "setup" })}>Back to setup</Button>
      </div>
    )
  }

  return <KanaSetup script={script} onStart={startPractice} />
}
