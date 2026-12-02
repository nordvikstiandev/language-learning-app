import { KanaPractice } from "@/components/kana/kana-practice"

export function HiraganaPage() {
  return (
    <section>
      <h1 className="text-2xl font-semibold tracking-tight">Hiragana</h1>
      <div className="mt-8">
        <KanaPractice script="hiragana" />
      </div>
    </section>
  )
}
