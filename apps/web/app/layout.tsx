import type { Metadata } from "next";
import "./globals.css";
import { Header } from "@/components/Header";
import { CommandPalette } from "@/components/CommandPalette";

export const metadata: Metadata = {
  title: "VibeSearch — Search the web by interface",
  description: "Upload a screenshot, describe a UI, or paste a URL. Find the closest existing implementations.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark" suppressHydrationWarning>
      <body>
        <a href="#main" className="sr-only focus:not-sr-only focus:absolute focus:p-2">
          Skip to content
        </a>
        <Header />
        <main id="main" className="mx-auto min-h-[calc(100vh-3.5rem)] w-full max-w-7xl px-4 pb-24 sm:px-6">
          {children}
        </main>
        <CommandPalette />
        <script
          dangerouslySetInnerHTML={{
            __html: `(function(){try{var t=localStorage.getItem('vs-theme');if(t==='light'){document.documentElement.classList.remove('dark')}}catch(e){}})()`,
          }}
        />
      </body>
    </html>
  );
}
