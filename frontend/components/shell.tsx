"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { BarChart3, Bot, Columns3, Home, Mail, MessageSquare, Moon, Search, Settings, Sun, Zap } from "lucide-react";
import { ToastProvider } from "./ui";

const NAV = [
  ["/", "Overview", Home], ["/discover", "Discover Authors", Search], ["/pipeline", "Author Pipeline", Columns3],
  ["/research", "AI Research", Bot], ["/outreach", "Outreach Studio", Mail], ["/community", "Community", MessageSquare],
  ["/automations", "Automations", Zap], ["/analytics", "Analytics", BarChart3], ["/settings", "Settings", Settings],
] as const;

export default function Shell({ children }: { children: React.ReactNode }) {
  const path = usePathname();
  const [dark, setDark] = useState(false);
  useEffect(() => {
    let saved = false;
    try { saved = localStorage.getItem("theme") === "dark"; } catch {}
    setDark(saved);
    document.documentElement.classList.toggle("dark", saved);
  }, []);
  const toggle = () => {
    const next = !dark;
    setDark(next);
    document.documentElement.classList.toggle("dark", next);
    try { localStorage.setItem("theme", next ? "dark" : "light"); } catch {}
  };
  return (
    <ToastProvider>
      <div className="min-h-screen md:flex">
        <aside className="border-b border-zinc-200 p-3 dark:border-zinc-800 md:w-56 md:shrink-0 md:border-b-0 md:border-r">
          <div className="mb-3 flex items-center justify-between">
            <strong>AuthorFlow AI</strong>
            <button onClick={toggle} aria-label="Toggle theme">{dark ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}</button>
          </div>
          <nav className="flex gap-1 overflow-x-auto md:flex-col">
            {NAV.map(([href, text, Icon]) => (
              <Link key={href} href={href} className={`flex items-center gap-2 whitespace-nowrap rounded-md px-2 py-1.5 text-sm ${path === href ? "bg-indigo-600 text-white" : "hover:bg-zinc-200 dark:hover:bg-zinc-800"}`}>
                <Icon className="h-4 w-4" />{text}
              </Link>
            ))}
          </nav>
        </aside>
        <main className="min-w-0 flex-1 space-y-4 p-4 md:p-6">{children}</main>
      </div>
    </ToastProvider>
  );
}
