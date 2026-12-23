import { Link } from "react-router-dom";
import { ArrowUpRight, ArrowDown } from "lucide-react";

function ReasoningIllustration() {
  return (
    <figure className="relative w-full max-w-[500px] mx-auto">
      <svg
        viewBox="0 0 440 440"
        className="w-full"
        role="img"
        aria-label="Abstract illustration of interconnected reasoning"
      >
        {/* Technical reference lines */}
        <g stroke="#cfcec5" strokeWidth="1" strokeDasharray="4 6">
          <line x1="220" y1="15" x2="220" y2="425" />
          <line x1="15" y1="220" x2="425" y2="220" />
        </g>

        <circle
          cx="220"
          cy="220"
          r="190"
          fill="none"
          stroke="#cfcec5"
        />

        {/* Mathematical orbital illustration */}
        {Array.from({ length: 32 }, (_, i) => (
          <ellipse
            key={i}
            cx="220"
            cy="220"
            rx="175"
            ry={25 + i * 4}
            transform={`rotate(${i * 11.25} 220 220)`}
            fill="none"
            stroke="#42604b"
            strokeWidth="0.85"
            opacity="0.65"
          />
        ))}

        <circle cx="220" cy="220" r="6" fill="#20231f" />

        <g fill="#64695d" fontSize="10" fontFamily="monospace">
          <text x="15" y="15">NXS / 001</text>
          <text x="370" y="430">360°</text>
        </g>
      </svg>

      <figcaption className="font-mono text-[10px] tracking-widest text-muted text-center mt-4">
        FIG. 01 — COLLABORATIVE REASONING
      </figcaption>
    </figure>
  );
}

const capabilities = [
  { number: "03", label: "Specialist agents" },
  { number: "05", label: "Retrieval strategies" },
  { number: "01", label: "Research environment" },
];

export default function Hero() {
  return (
    <section className="max-w-[1440px] mx-auto px-6 lg:px-14">

      <div className="grid lg:grid-cols-[1.2fr_1fr] items-center gap-12 py-20 lg:py-28">

        <div>
          <div className="flex items-center gap-3 mb-8">
            <span className="w-2 h-2 bg-primary" />

            <span className="font-mono text-[11px] uppercase tracking-widest text-muted">
              01 / Research Intelligence
            </span>
          </div>

          <h1 className="font-editorial text-[clamp(3.5rem,6.5vw,7rem)] leading-[0.95] tracking-tight">
            Knowledge is not
            <span className="block">
              the same as
            </span>
            <span className="block italic text-primary">
              understanding.
            </span>
          </h1>

          <p className="mt-8 max-w-md text-muted leading-relaxed text-base">
            An intelligent research environment for exploring
            documents, connecting evidence and evaluating
            conclusions through specialized AI agents.
          </p>

          <div className="flex flex-wrap items-center gap-6 mt-9">
            <Link
              to="/register"
              className="inline-flex items-center gap-6 bg-ink text-background px-6 py-4 text-sm hover:bg-primary transition-colors"
            >
              Start researching
              <ArrowUpRight size={18} />
            </Link>

            <a
              href="#product-preview"
              className="inline-flex items-center gap-2 text-sm border-b border-ink pb-1"
            >
              Explore the platform
              <ArrowDown size={15} />
            </a>
          </div>
        </div>

        <ReasoningIllustration />
      </div>

      {/* Engineering capabilities */}
      <div className="grid grid-cols-3 border-y border-border">
        {capabilities.map((item, index) => (
          <div
            key={item.label}
            className={`py-6 px-3 md:px-8 ${
              index !== 0 ? "border-l border-border" : ""
            }`}
          >
            <span className="font-editorial text-5xl md:text-6xl">
              {item.number}
            </span>

            <p className="text-xs md:text-sm text-muted mt-2">
              {item.label}
            </p>
          </div>
        ))}
      </div>

    </section>
  );
}