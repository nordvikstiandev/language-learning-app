import { useState } from "react"

import { Button } from "@/components/ui/button"
import { Toggle } from "@/components/ui/toggle"
import { KANA, KANA_GROUPS, type Kana, type KanaGroup, type KanaScript } from "@/data/kana"

const ALL_GROUPS = KANA_GROUPS.map((group) => group.id)

// Outline chip by default; indigo border, tint and text when selected
const CHIP_CLASS =
  "h-9 rounded-full px-4 data-[state=on]:border-primary data-[state=on]:bg-primary/10 data-[state=on]:text-primary"

type KanaSetupProps = {
  script: KanaScript
  onStart: (kana: Kana[]) => void
}

export function KanaSetup({ script, onStart }: KanaSetupProps) {
  const [selected, setSelected] = useState<Set<KanaGroup>>(() => new Set(["main"]))

  const allSelected = ALL_GROUPS.every((group) => selected.has(group))
  const selectedKana = KANA[script].filter((kana) => selected.has(kana.group))

  const toggleGroup = (group: KanaGroup, pressed: boolean) => {
    // Always build a new Set: React only re-renders when state is a new object
    setSelected((current) => {
      const next = new Set(current)
      if (pressed) {
        next.add(group)
      } else {
        next.delete(group)
      }
      return next
    })
  }

  // "All kana" isn't a group of its own: on selects all three, off clears them
  const toggleAll = (pressed: boolean) => {
    setSelected(pressed ? new Set(ALL_GROUPS) : new Set())
  }

  return (
    <div className="space-y-8">
      <div>
        <h2 className="text-lg font-medium">Choose what to practice</h2>
        <p className="mt-1 text-sm text-muted-foreground">
          Each character is shown one at a time. Type its romaji and press Enter.
        </p>
      </div>

      <div className="flex flex-wrap gap-2" role="group" aria-label="Kana groups">
        {KANA_GROUPS.map((group) => (
          <Toggle
            key={group.id}
            variant="outline"
            className={CHIP_CLASS}
            pressed={selected.has(group.id)}
            onPressedChange={(pressed) => toggleGroup(group.id, pressed)}
          >
            {group.label}
          </Toggle>
        ))}
        <Toggle variant="outline" className={CHIP_CLASS} pressed={allSelected} onPressedChange={toggleAll}>
          All kana
        </Toggle>
      </div>

      {/* Preview of exactly what will be practiced */}
      <p
        className="min-h-16 font-jp text-2xl leading-relaxed tracking-widest break-all text-muted-foreground"
        aria-label="Selected characters"
      >
        {selectedKana.map((kana) => kana.char).join(" ")}
      </p>

      <div className="flex items-center justify-between gap-4 border-t pt-6">
        <p className="text-sm text-muted-foreground" aria-live="polite">
          <span className="font-medium text-foreground">{selectedKana.length}</span> characters selected
        </p>
        <Button size="lg" className="px-6" disabled={selectedKana.length === 0} onClick={() => onStart(selectedKana)}>
          Start
        </Button>
      </div>
    </div>
  )
}
