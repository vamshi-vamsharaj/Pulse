"use client";

import { usePathname } from "next/navigation";
import { Fragment } from "react";

import { MobileNav } from "@/components/layout/mobile-nav";
import { ThemeToggle } from "@/components/layout/theme-toggle";
import { UserMenu } from "@/components/layout/user-menu";
import type { User } from "@/types/user";

function useBreadcrumbs(): string[] {
  const pathname = usePathname();
  const segments = pathname.split("/").filter(Boolean);
  if (segments.length === 0) return ["Dashboard"];
  return segments.map((segment) => {
    if (segment.match(/^[0-9a-f-]{36}$/i)) return "Details";
    return segment.charAt(0).toUpperCase() + segment.slice(1);
  });
}

export function Topbar({ user }: { user: User }) {
  const breadcrumbs = useBreadcrumbs();

  return (
    <header className="flex h-14 items-center justify-between border-b border-border px-4 lg:px-6">
      <div className="flex items-center gap-3">
        <MobileNav role={user.role} />
        <nav className="flex items-center gap-1.5 text-sm text-muted-foreground">
          {breadcrumbs.map((crumb, index) => (
            <Fragment key={`${crumb}-${index}`}>
              {index > 0 && <span className="text-border">/</span>}
              <span className={index === breadcrumbs.length - 1 ? "text-foreground" : ""}>
                {crumb}
              </span>
            </Fragment>
          ))}
        </nav>
      </div>
      <div className="flex items-center gap-2">
        <ThemeToggle />
        <UserMenu user={user} />
      </div>
    </header>
  );
}