import type { Metadata } from "next";
import { StoryWorkspace } from "./StoryWorkspace";

export const metadata: Metadata = { title: "Story" };

// Signed-in area: this segment waits for the session and its data in the browser, so it cannot be an
// instant navigation. Opt out of Next's instant-navigation check (it is not inherited from layouts).
export const instant = false;

export default function StoryPage() {
  return <StoryWorkspace />;
}
