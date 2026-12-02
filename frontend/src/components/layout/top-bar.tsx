import { Link } from "react-router"

import { SITE_NAME } from "@/lib/site"

import { ProfileMenu } from "./profile-menu"

export function TopBar() {
  return (
    <header className="sticky top-0 z-40 flex h-14 items-center justify-between border-b bg-background px-4 md:px-6">
      <Link to="/" className="text-[1.4rem] font-semibold tracking-tight">
        {SITE_NAME}
      </Link>
      <ProfileMenu />
    </header>
  )
}
