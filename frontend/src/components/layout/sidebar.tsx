"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { clsx } from "clsx";
import {
  Shield,
  Search,
  BarChart3,
  MessageSquare,
  BookOpen,
  Home,
  LogOut,
  LogIn,
  User,
} from "lucide-react";
import { useRouter } from "next/navigation";
import { getSupabaseBrowserClient } from "@/lib/supabase/client";

const NAV_ITEMS = [
  { href: "/", label: "Home", icon: Home },
  // { href: "/screen", label: "Screen Stock", icon: Search },
  // { href: "/portfolio", label: "Portfolio", icon: BarChart3 },
  { href: "/chat", label: "AI Assistant", icon: MessageSquare },
  // { href: "/issi", label: "ISSI List", icon: BookOpen },
];

export function Sidebar() {
  const pathname = usePathname();
  const router = useRouter();
  const [email, setEmail] = useState<string | null>(null);

  useEffect(() => {
    const supabase = getSupabaseBrowserClient();
    if (!supabase) return;

    supabase.auth.getUser().then(({ data }) => {
      setEmail(data.user?.email ?? null);
    });

    const {
      data: { subscription },
    } = supabase.auth.onAuthStateChange((_event, session) => {
      setEmail(session?.user?.email ?? null);
    });

    return () => subscription.unsubscribe();
  }, []);

  async function handleSignOut() {
    const supabase = getSupabaseBrowserClient();
    if (!supabase) return;
    await supabase.auth.signOut();
    router.push("/auth");
    router.refresh();
  }

  return (
    <aside className="hidden w-64 flex-col border-r border-slate-200 bg-white lg:flex">
      {/* Logo */}
      <div className="flex items-center gap-3 border-b border-slate-200 px-5 py-4">
        <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-primary-600">
          <Shield className="h-5 w-5 text-white" />
        </div>
        <div>
          <h1 className="text-sm font-bold text-slate-900">Sharia Screener</h1>
          <p className="text-[11px] text-slate-400">AAOIFI Compliant</p>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 space-y-1 p-3">
        {NAV_ITEMS.map((item) => {
          const isActive =
            item.href === "/"
              ? pathname === "/"
              : pathname.startsWith(item.href);
          const Icon = item.icon;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={clsx(
                "flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-colors",
                isActive
                  ? "bg-primary-50 text-primary-700"
                  : "text-slate-600 hover:bg-slate-50 hover:text-slate-900",
              )}
            >
              <Icon className="h-[18px] w-[18px]" />
              {item.label}
            </Link>
          );
        })}
      </nav>

      {/* Footer */}
      <div className="border-t border-slate-200 px-5 py-4">
        {email ? (
          <div className="mb-3 rounded-lg bg-slate-50 p-2.5">
            <p className="mb-1 text-[11px] font-medium text-slate-500">
              Signed in as
            </p>
            <p className="truncate text-xs text-slate-700">{email}</p>
          </div>
        ) : (
          <div className="mb-3 rounded-lg bg-slate-50 p-2.5">
            <p className="text-[11px] text-slate-500">You are not signed in</p>
          </div>
        )}

        {email ? (
          <button
            onClick={handleSignOut}
            className="mb-3 inline-flex w-full items-center justify-center gap-2 rounded-lg border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-700 transition-colors hover:bg-slate-50"
          >
            <LogOut className="h-3.5 w-3.5" />
            Sign out
          </button>
        ) : (
          <Link
            href="/auth"
            className="mb-3 inline-flex w-full items-center justify-center gap-2 rounded-lg border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-700 transition-colors hover:bg-slate-50"
          >
            <LogIn className="h-3.5 w-3.5" />
            Sign in
          </Link>
        )}

        {!getSupabaseBrowserClient() && (
          <p className="mb-2 text-[10px] text-amber-600">
            Supabase env vars are missing.
          </p>
        )}

        <p className="text-[11px] text-slate-400">
          Powered by AAOIFI Standards
        </p>
        <p className="text-[11px] text-slate-400">
          Not a fatwa — consult scholars
        </p>
      </div>
    </aside>
  );
}
