import Link from "next/link";
import {
  Shield,
  Search,
  BarChart3,
  MessageSquare,
  BookOpen,
} from "lucide-react";

export default function HomePage() {
  return (
    <div className="min-h-screen bg-gradient-to-b from-primary-800 via-primary-700 to-primary-900 text-white">
      {/* Hero */}
      <section className="flex flex-col items-center justify-center px-6 pb-16 pt-20 text-center">
        <div className="mb-4 flex h-16 w-16 items-center justify-center rounded-2xl bg-white/10 backdrop-blur">
          <Shield className="h-8 w-8 text-gold-400" />
        </div>
        <h1 className="mb-3 text-4xl font-extrabold tracking-tight sm:text-5xl">
          Sharia Stock Screener
        </h1>
        <p className="mb-8 max-w-xl text-lg text-primary-200">
          AI-powered Sharia compliance screening for Indonesian stocks using
          AAOIFI standards. Invest with confidence and faith.
        </p>
        <div className="flex flex-wrap justify-center gap-4">
          {/* <Link
            href="/screen"
            className="btn-primary !bg-white !text-primary-700 hover:!bg-primary-50"
          >
            Start Screening
          </Link> */}
          <Link
            href="/chat"
            className="btn-secondary !border-white/20 !bg-white/10 !text-white hover:!bg-white/20"
          >
            Ask AI Assistant
          </Link>
        </div>
      </section>

      {/* Feature cards */}
      <section className="mx-auto grid max-w-5xl gap-6 px-6 pb-24 sm:grid-cols-1 lg:grid-cols-1">
        {/* <FeatureCard
          href="/screen"
          icon={<Search className="h-6 w-6" />}
          title="Stock Screening"
          description="Screen any IDX stock for Sharia compliance with one click"
        />
        <FeatureCard
          href="/portfolio"
          icon={<BarChart3 className="h-6 w-6" />}
          title="Portfolio Check"
          description="Screen your entire portfolio and get a compliance summary"
        /> */}
        <FeatureCard
          href="/chat"
          icon={<MessageSquare className="h-6 w-6" />}
          title="AI Assistant"
          description="Ask questions about Sharia compliance and Islamic finance"
        />
        {/* <FeatureCard
          href="/issi"
          icon={<BookOpen className="h-6 w-6" />}
          title="OJK ISSI List"
          description="Browse the official OJK Sharia-compliant stock list"
        /> */}
      </section>
    </div>
  );
}

function FeatureCard({
  href,
  icon,
  title,
  description,
}: {
  href: string;
  icon: React.ReactNode;
  title: string;
  description: string;
}) {
  return (
    <Link
      href={href}
      className="group rounded-2xl border border-white/10 bg-white/5 p-6 backdrop-blur transition-all hover:border-white/20 hover:bg-white/10"
    >
      <div className="mb-3 text-gold-400">{icon}</div>
      <h3 className="mb-1 font-semibold">{title}</h3>
      <p className="text-sm text-primary-200">{description}</p>
    </Link>
  );
}
