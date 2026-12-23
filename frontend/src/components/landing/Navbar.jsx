import { useState } from "react";
import { Link } from "react-router-dom";
import { ArrowUpRight, Menu, X } from "lucide-react";

const links = [
  { name: "Platform", href: "#features" },
  { name: "Workflow", href: "#how-it-works" },
  { name: "Technology", href: "#architecture" },
];

export default function Navbar() {
  const [open, setOpen] = useState(false);

  return (
    <header className="sticky top-0 z-50 bg-background border-b border-border">
      <nav className="max-w-[1440px] mx-auto px-6 lg:px-14 h-20 flex items-center justify-between">

        <Link to="/" className="font-editorial text-4xl tracking-tight">
          nexus<span className="text-primary">.</span>
        </Link>

        <div className="hidden md:flex items-center gap-9">
          {links.map((link) => (
            <a
              key={link.name}
              href={link.href}
              className="text-sm text-muted hover:text-ink transition-colors"
            >
              {link.name}
            </a>
          ))}
        </div>

        <div className="hidden md:flex items-center gap-6">
          <Link to="/login" className="text-sm">
            Sign in
          </Link>

          <Link
            to="/register"
            className="flex items-center gap-3 bg-ink text-background px-5 py-3 text-sm hover:bg-primary transition-colors"
          >
            Get started
            <ArrowUpRight size={16} />
          </Link>
        </div>

        <button
          className="md:hidden"
          onClick={() => setOpen(!open)}
          aria-label="Toggle navigation"
          aria-expanded={open}
        >
          {open ? <X /> : <Menu />}
        </button>
      </nav>

      {open && (
        <div className="md:hidden border-t border-border px-6 py-6 flex flex-col gap-5">
          {links.map((link) => (
            <a
              key={link.name}
              href={link.href}
              onClick={() => setOpen(false)}
              className="text-sm"
            >
              {link.name}
            </a>
          ))}

          <Link to="/login" onClick={() => setOpen(false)}>
            Sign in
          </Link>

          <Link
            to="/register"
            className="bg-ink text-background p-3 text-center"
            onClick={() => setOpen(false)}
          >
            Get started
          </Link>
        </div>
      )}
    </header>
  );
}