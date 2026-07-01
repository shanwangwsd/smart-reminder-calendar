import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "Smart Reminder Calendar",
  description: "AI-powered reminder calendar",
};

const demoMode = process.env.NEXT_PUBLIC_DEMO_MODE === "true";

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>
        <nav className="top-nav">
          <Link href="/settings">Settings</Link>
          <Link href="/">Calendar</Link>
          <Link href="/events">Events</Link>
          <Link href="/routines">Routines</Link>
          {demoMode && <span className="nav-badge">Demo Mode</span>}
        </nav>
        {children}
      </body>
    </html>
  );
}
