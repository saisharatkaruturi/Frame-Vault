import { Suspense } from "react";
import { ProjectShell } from "@/components/ProjectShell";
import { PageSkeleton } from "@/components/ui";

// Signed-in area: this segment waits for the session and its data in the browser, so it cannot be an
// instant navigation. Opt out of Next's instant-navigation check (it is not inherited from layouts).
export const instant = false;

export default function ProjectLayout({ children }: LayoutProps<"/projects/[projectId]">) {
  return (
    <Suspense fallback={<PageSkeleton />}>
      <ProjectShell>{children}</ProjectShell>
    </Suspense>
  );
}
