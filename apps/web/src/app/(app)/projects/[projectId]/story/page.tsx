import type { Metadata } from "next";
import { StoryWorkspace } from "./StoryWorkspace";

export const metadata: Metadata = { title: "Story" };

export default function StoryPage() {
  return <StoryWorkspace />;
}
