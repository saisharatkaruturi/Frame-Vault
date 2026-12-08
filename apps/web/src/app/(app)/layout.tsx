import { Suspense } from "react";
import { AppShell } from "@/components/AppShell";
import { PageSkeleton } from "@/components/ui";

// Everything under here needs a signed-in user; data is fetched in the browser with the session cookie.
export default function AppLayout({ children }: LayoutProps<"/">) {
  return (
    <Suspense fallback={<PageSkeleton />}>
      <AppShell>{children}</AppShell>
    </Suspense>
  );
}
