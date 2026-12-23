import "./globals.css";
import { cookies } from "next/headers";
export const metadata = {
  title: "EventHub · Discover events",
  description:
    "Find live music, workshops, sport and design events across India.",
};
export default async function Layout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html
      lang="en"
      data-theme={
        (await cookies()).get("eventhub-theme")?.value === "light"
          ? "light"
          : "dark"
      }
    >
      <body>{children}</body>
    </html>
  );
}
