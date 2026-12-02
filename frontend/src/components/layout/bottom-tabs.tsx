import { NavLink } from "react-router"

import { NAV_ITEMS } from "@/lib/navigation"
import { cn } from "@/lib/utils"

import { NavIcon } from "./nav-icon"

// Phone only (below md); desktop gets <Sidebar> instead
export function BottomTabs() {
  return (
    // safe-area padding keeps the tabs above the iPhone home indicator
    <nav
      aria-label="Main"
      className="fixed inset-x-0 bottom-0 z-40 border-t bg-background pb-[env(safe-area-inset-bottom)] md:hidden"
    >
      {/* One equal column per tab, however many tabs are visible */}
      <ul className="grid" style={{ gridTemplateColumns: `repeat(${NAV_ITEMS.length}, minmax(0, 1fr))` }}>
        {NAV_ITEMS.map((item) => (
          <li key={item.to}>
            <NavLink
              to={item.to}
              className={({ isActive }) =>
                cn(
                  "flex h-16 flex-col items-center justify-center gap-1 text-xs text-muted-foreground transition-colors",
                  isActive && "font-medium text-primary"
                )
              }
            >
              <NavIcon item={item} />
              {item.label}
            </NavLink>
          </li>
        ))}
      </ul>
    </nav>
  )
}
