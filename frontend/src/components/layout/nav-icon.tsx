import type { NavItem } from "@/lib/navigation"
import { cn } from "@/lib/utils"

export function NavIcon({ item, className }: { item: NavItem; className?: string }) {
  if (item.icon) {
    const Icon = item.icon
    return <Icon aria-hidden="true" className={cn("size-5", className)} />
  }
  // A Japanese character, sized and aligned like a Lucide icon
  return (
    <span
      aria-hidden="true"
      className={cn(
        "inline-flex size-5 items-center justify-center font-jp text-base leading-none",
        className
      )}
    >
      {item.glyph}
    </span>
  )
}
