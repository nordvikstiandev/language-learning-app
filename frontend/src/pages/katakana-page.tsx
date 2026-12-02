import { KanaPractice } from "@/components/kana/kana-practice"

export function KatakanaPage() {
  return (
    <section>
      <h1 className="text-2xl font-semibold tracking-tight">Katakana</h1>
      <div className="mt-8">
        <KanaPractice script="katakana" />
      </div>
    </section>
  )
}
