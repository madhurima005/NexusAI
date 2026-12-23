import { Link } from "react-router-dom";
import { ArrowUpRight } from "lucide-react";

export default function AuthLayout({
  title,
  subtitle,
  children,
}) {
  return (
    <div className="min-h-screen bg-background flex flex-col">

      <header className="flex items-center justify-between
        px-6 md:px-12 py-6">

        <Link to="/" className="font-editorial text-4xl">
          nexus<span className="text-primary">.</span>
        </Link>

        <Link
          to="/"
          className="flex items-center gap-2 text-sm text-muted"
        >
          Back to home
          <ArrowUpRight size={16} />
        </Link>
      </header>

      <main className="flex-1 flex items-center
        justify-center px-5 py-12">

        <div className="w-full max-w-md">

          <div className="text-center mb-8">
            <h1 className="font-editorial text-5xl">
              {title}
            </h1>

            <p className="text-sm text-muted mt-3">
              {subtitle}
            </p>
          </div>

          <div className="bg-white border border-border
            rounded-xl p-6 md:p-8">
            {children}
          </div>

        </div>
      </main>

      <footer className="text-center text-xs text-muted py-6">
        NexusAI — Research Intelligence Platform
      </footer>
    </div>
  );
}