import { Suspense } from "react";
import { ProjectShell } from "@/components/ProjectShell";
import { PageSkeleton } from "@/components/ui";

export default function ProjectLayout({ children }: LayoutProps<"/projects/[projectId]">) {
  return (
    <Suspense fallback={<PageSkeleton />}>
      <ProjectShell>{children}</ProjectShell>
    </Suspense>
  );
}
