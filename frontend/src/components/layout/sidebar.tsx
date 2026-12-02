import { NavLink } from "react-router"

import { NAV_ITEMS } from "@/lib/navigation"
import { cn } from "@/lib/utils"

import { NavIcon } from "./nav-icon"

// Desktop only (md and up); phones get <BottomTabs> instead
export function Sidebar() {
  return (
    <nav aria-label="Main" className="hidden w-56 shrink-0 border-r md:block">
      {/* sticky keeps the links in view while the page scrolls; top-14 = below the top bar */}
      <ul className="sticky top-14 flex flex-col gap-1 p-3">
        {NAV_ITEMS.map((item) => (
          <li key={item.to}>
            <NavLink
              to={item.to}
              className={({ isActive }) =>
                cn(
                  "flex items-center gap-3 rounded-lg px-3 py-2 text-sm text-muted-foreground transition-colors hover:bg-muted hover:text-foreground",
                  isActive && "bg-muted font-medium text-primary hover:text-primary"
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
