import type { Metadata } from "next";
import { Overview } from "./Overview";

export const metadata: Metadata = { title: "Project overview" };

export default function ProjectOverviewPage() {
  return <Overview />;
}
