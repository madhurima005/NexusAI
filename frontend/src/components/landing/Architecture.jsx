import { motion } from "framer-motion";
import {
  Network,
  Search,
  Brain,
  ShieldCheck,
  ArrowDown,
  ArrowUpDown,
  Database,
  FileCheck,
  GitBranch,
} from "lucide-react";

const agents = [
  {
    name: "Research Agent",
    icon: Search,
    description: "Query planning and evidence retrieval",
  },
  {
    name: "Analysis Agent",
    icon: Brain,
    description: "Evidence-backed claim generation",
  },
  {
    name: "Verification Agent",
    icon: ShieldCheck,
    description: "Groundedness and citation validation",
  },
];

function FlowArrow() {
  return (
    <ArrowDown
      size={24}
      className="mx-auto my-4 text-primary-light/60"
    />
  );
}

export default function Architecture() {
  return (
    <section
      id="architecture"
      className="max-w-6xl mx-auto px-6 py-24"
    >
      <div className="text-center mb-14">
        <p className="text-primary-light text-xs uppercase tracking-widest font-semibold">
          Under the hood
        </p>

        <h2 className="text-4xl md:text-5xl font-bold tracking-tight mt-4">
          Intelligence through collaboration.
        </h2>

        <p className="text-muted max-w-2xl mx-auto mt-4">
          A supervisor-driven LangGraph architecture with
          specialized agents, conditional routing and
          controlled revision cycles.
        </p>
      </div>

      <motion.div
        initial={{ opacity: 0, y: 25 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true }}
        className="bg-surface border border-border rounded-3xl p-5 md:p-10"
      >
        {/* Input */}
        <div className="max-w-xs mx-auto text-center border border-border bg-background rounded-xl p-4">
          <p className="font-medium">User Query</p>
        </div>

        <FlowArrow />

        {/* Supervisor */}
        <div className="max-w-sm mx-auto bg-primary/10 border border-primary/40 rounded-xl p-6 text-center">
          <Network
            size={30}
            className="mx-auto text-primary-light mb-3"
          />

          <h3 className="font-semibold text-lg">
            Supervisor Agent
          </h3>

          <p className="text-xs text-muted mt-2">
            Task classification and conditional routing
          </p>
        </div>

        {/* Specialists */}
        <div className="grid md:grid-cols-3 gap-4">
          {agents.map((agent) => {
            const Icon = agent.icon;

            return (
              <div key={agent.name}>
                <ArrowUpDown
                  size={24}
                  className="mx-auto my-5 text-primary-light/60"
                />

                <div className="bg-background border border-border hover:border-primary/40 rounded-xl p-6 text-center transition-colors">
                  <Icon
                    size={28}
                    className="mx-auto text-primary-light mb-4"
                  />

                  <h3 className="font-semibold">
                    {agent.name}
                  </h3>

                  <p className="text-xs text-muted mt-2">
                    {agent.description}
                  </p>
                </div>
              </div>
            );
          })}
        </div>

        {/* Architecture capabilities */}
        <div className="grid md:grid-cols-2 gap-4 mt-6">
          <div className="flex items-center gap-4 border border-border rounded-xl p-4">
            <Database
              size={24}
              className="text-primary-light shrink-0"
            />

            <div>
              <p className="text-sm font-medium">
                Workspace Knowledge Base
              </p>

              <p className="text-xs text-muted mt-1">
                FAISS, BM25 and cross-encoder reranking
              </p>
            </div>
          </div>

          <div className="flex items-center gap-4 border border-border rounded-xl p-4">
            <GitBranch
              size={24}
              className="text-primary-light shrink-0"
            />

            <div>
              <p className="text-sm font-medium">
                Controlled Revision Loop
              </p>

              <p className="text-xs text-muted mt-1">
                Evidence refinement with execution limits
              </p>
            </div>
          </div>
        </div>

        <p className="text-center text-xs text-muted mt-7">
          Supervisor evaluates termination conditions
        </p>

        <FlowArrow />

        {/* Output */}
        <div className="max-w-sm mx-auto bg-emerald-500/5 border border-emerald-500/25 rounded-xl p-6 text-center">
          <FileCheck
            size={28}
            className="mx-auto text-emerald-400 mb-3"
          />

          <h3 className="font-semibold">
            Response Finalizer
          </h3>

          <p className="text-xs text-muted mt-2">
            Evidence-backed answer or insufficient-evidence fallback
          </p>
        </div>
      </motion.div>

      {/* Technology stack */}
      <div className="flex flex-wrap justify-center gap-3 mt-10">
        {[
          "LangGraph",
          "FastAPI",
          "PostgreSQL",
          "FAISS",
          "Gemini",
          "React",
        ].map((tech) => (
          <span
            key={tech}
            className="border border-border bg-surface rounded-lg px-4 py-2 text-xs text-muted"
          >
            {tech}
          </span>
        ))}
      </div>
    </section>
  );
}