import { motion } from "framer-motion";
import { Link } from "react-router-dom";
import { Orbit, ArrowRight } from "lucide-react";

export default function CallToAction() {
  return (
    <section className="max-w-6xl mx-auto px-6 py-24">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true }}
        className="relative overflow-hidden rounded-3xl
          border border-primary/25 bg-surface
          px-6 py-20 text-center"
      >
        {/* Background glow */}
        <div className="absolute inset-0 pointer-events-none">
          <div className="absolute top-0 left-1/2
            -translate-x-1/2 w-[500px] h-[300px]
            bg-primary/15 blur-[100px] rounded-full"
          />
        </div>

        <div className="relative z-10">
          <Orbit
            size={48}
            className="mx-auto text-primary-light mb-7"
          />

          <h2 className="text-4xl md:text-6xl font-bold tracking-tight">
            Turn information into
            <span className="block mt-2 text-primary-light">
              intelligence.
            </span>
          </h2>

          <p className="max-w-xl mx-auto text-muted mt-6 leading-relaxed">
            Your documents. Specialized AI agents.
            Evidence-backed insights. All in one intelligent
            research workspace.
          </p>

          <Link
            to="/register"
            className="group inline-flex items-center gap-3
              bg-primary hover:bg-violet-500 px-7 py-4
              rounded-xl font-medium mt-9 transition
              shadow-lg shadow-primary/20"
          >
            Create your workspace
            <ArrowRight
              size={18}
              className="group-hover:translate-x-1 transition-transform"
            />
          </Link>

          <p className="text-xs text-muted mt-5">
            Start your research journey with NexusAI.
          </p>
        </div>
      </motion.div>
    </section>
  );
}