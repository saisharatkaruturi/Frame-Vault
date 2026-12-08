import type { Metadata } from "next";
import { ProjectSettings } from "./ProjectSettings";

export const metadata: Metadata = { title: "Project settings" };

export default function SettingsPage() {
  return <ProjectSettings />;
}
