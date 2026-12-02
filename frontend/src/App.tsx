import { Navigate, Route, Routes } from "react-router"

import { AppLayout } from "@/components/layout/app-layout"
import { HOME_PATH } from "@/lib/navigation"
import { FlashcardsPage } from "@/pages/flashcards-page"
import { HiraganaPage } from "@/pages/hiragana-page"
import { KanjiPage } from "@/pages/kanji-page"
import { KatakanaPage } from "@/pages/katakana-page"
import { LoginPage } from "@/pages/login-page"
import { NotFoundPage } from "@/pages/not-found-page"
import { RegisterPage } from "@/pages/register-page"

export default function App() {
  return (
    <Routes>
      {/* Every page shares the layout: top bar, sidebar / bottom tabs */}
      <Route element={<AppLayout />}>
        <Route index element={<Navigate to={HOME_PATH} replace />} />
        <Route path="flashcards" element={<FlashcardsPage />} />
        <Route path="kanji" element={<KanjiPage />} />
        <Route path="hiragana" element={<HiraganaPage />} />
        <Route path="katakana" element={<KatakanaPage />} />
        <Route path="login" element={<LoginPage />} />
        <Route path="register" element={<RegisterPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  )
}
