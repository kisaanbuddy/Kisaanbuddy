import type { Metadata } from "next";
import AdminClient from "./AdminClient";
import { buildNoIndexMetadata } from "@/lib/seo";

export const metadata: Metadata = buildNoIndexMetadata({
  path: "/admin",
  title: "Owner Portal | KisaanBuddy",
  description: "Internal administration portal for KisaanBuddy platform operations.",
});

export default function AdminPage() {
  return <AdminClient />;
}
