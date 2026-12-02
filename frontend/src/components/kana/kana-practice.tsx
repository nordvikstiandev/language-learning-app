import { useState } from "react"

import type { Kana, KanaScript } from "@/data/kana"

import { KanaSession, type KanaResult } from "./kana-session"
import { KanaSetup } from "./kana-setup"
import { KanaSummary } from "./kana-summary"

// Which screen is showing, plus the data that screen needs
type Phase =
  | { name: "setup" }
  | { name: "practice"; kana: Kana[]; sessionId: number }
  // kana is kept so "Practice again" can rerun the same set
  | { name: "summary"; kana: Kana[]; results: KanaResult[] }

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
        onFinish={(results) => setPhase({ name: "summary", kana: phase.kana, results })}
        onQuit={() => setPhase({ name: "setup" })}
      />
    )
  }

  if (phase.name === "summary") {
    return (
      <KanaSummary
        results={phase.results}
        onPracticeMissed={startPractice}
        onPracticeAgain={() => startPractice(phase.kana)}
        onChangeSelection={() => setPhase({ name: "setup" })}
      />
    )
  }

  return <KanaSetup script={script} onStart={startPractice} />
}
