import { Link } from "react-router-dom";
import { Orbit } from "lucide-react";

const productLinks = [
  { name: "Features", href: "#features" },
  { name: "How it works", href: "#how-it-works" },
  { name: "Architecture", href: "#architecture" },
];

const technologies = [
  "LangGraph",
  "FastAPI",
  "React",
  "PostgreSQL",
];

export default function Footer() {
  return (
    <footer className="border-t border-border bg-surface/30">
      <div className="max-w-7xl mx-auto px-6 pt-16 pb-8">

        <div className="grid grid-cols-2 lg:grid-cols-5 gap-10">

          {/* Brand */}
          <div className="col-span-2">
            <Link to="/" className="flex items-center gap-2">
              <Orbit size={30} className="text-primary-light" />

              <span className="text-xl font-bold">
                Nexus<span className="text-primary-light">AI</span>
              </span>
            </Link>

            <p className="text-sm text-muted mt-4 max-w-xs leading-relaxed">
              Agentic Knowledge & Research Intelligence
              Platform. Built for deeper understanding
              and evidence-backed research.
            </p>
          </div>

          {/* Product */}
          <div>
            <h3 className="font-semibold text-sm mb-5">
              Product
            </h3>

            <div className="flex flex-col gap-3">
              {productLinks.map((link) => (
                <a
                  key={link.name}
                  href={link.href}
                  className="text-sm text-muted hover:text-white transition"
                >
                  {link.name}
                </a>
              ))}
            </div>
          </div>

          {/* Technology */}
          <div>
            <h3 className="font-semibold text-sm mb-5">
              Technology
            </h3>

            <div className="flex flex-col gap-3">
              {technologies.map((tech) => (
                <span key={tech} className="text-sm text-muted">
                  {tech}
                </span>
              ))}
            </div>
          </div>

          {/* Account */}
          <div>
            <h3 className="font-semibold text-sm mb-5">
              Account
            </h3>

            <div className="flex flex-col gap-3">
              <Link
                to="/login"
                className="text-sm text-muted hover:text-white transition"
              >
                Log in
              </Link>

              <Link
                to="/register"
                className="text-sm text-muted hover:text-white transition"
              >
                Create account
              </Link>
            </div>
          </div>
        </div>

        {/* Bottom footer */}
        <div className="border-t border-border mt-14 pt-7
          flex flex-col sm:flex-row items-center
          justify-between gap-4"
        >
          <p className="text-xs text-muted">
            © {new Date().getFullYear()} NexusAI.
          </p>

          <p className="text-xs text-muted">
            Built for intelligent research.
          </p>
        </div>
      </div>
    </footer>
  );
}