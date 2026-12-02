import { Outlet } from "react-router"

import { BottomTabs } from "./bottom-tabs"
import { Sidebar } from "./sidebar"
import { TopBar } from "./top-bar"

export function AppLayout() {
  return (
    <div className="flex min-h-svh flex-col">
      <TopBar />
      <div className="flex flex-1">
        <Sidebar />
        {/* pb-24 leaves room for the fixed bottom tabs on phones */}
        <main className="min-w-0 flex-1 pb-24 md:pb-0">
          <div className="mx-auto w-full max-w-3xl px-4 py-8 md:px-8 md:py-12">
            {/* The current page renders here */}
            <Outlet />
          </div>
        </main>
      </div>
      <BottomTabs />
    </div>
  )
}
