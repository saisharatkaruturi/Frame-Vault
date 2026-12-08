import type { Metadata } from "next";
import { NewProject } from "./NewProject";

export const metadata: Metadata = { title: "New project" };

// Signed-in area: this segment waits for the session and its data in the browser, so it cannot be an
// instant navigation. Opt out of Next's instant-navigation check (it is not inherited from layouts).
export const instant = false;

export default function NewProjectPage() {
  return <NewProject />;
}
