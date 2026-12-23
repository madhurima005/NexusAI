import { motion } from "framer-motion";
import {
  Network,
  Search,
  ShieldCheck,
  Layers,
  Activity,
  MessagesSquare,
} from "lucide-react";

const features = [
  {
    title: "Multi-agent intelligence",
    description:
      "Specialized research, analysis and verification agents collaborate to deliver evidence-backed insights.",
    icon: Network,
    span: "md:col-span-2",
    tags: ["Supervisor", "Research", "Analysis", "Verification"],
  },
  {
    title: "Advanced retrieval",
    description:
      "Find relevant information using five configurable retrieval strategies.",
    icon: Search,
    tags: ["Dense", "MMR", "BM25", "Hybrid", "Reranked"],
  },
  {
    title: "Evidence verification",
    description:
      "Evaluate generated claims against retrieved evidence and provide source citations.",
    icon: ShieldCheck,
  },
  {
    title: "Private workspaces",
    description:
      "Organize multiple documents into isolated, access-controlled knowledge bases.",
    icon: Layers,
  },
  {
    title: "Live agent execution",
    description:
      "Observe agent progress through real-time streaming events.",
    icon: Activity,
  },
  {
    title: "Persistent conversations",
    description:
      "Resume previous research sessions with stored conversation history.",
    icon: MessagesSquare,
    span: "md:col-span-3",
  },
];

export default function Features() {
  return (
    <section
      id="features"
      className="max-w-7xl mx-auto px-6 py-24"
    >
      <div className="text-center mb-14">
        <p className="text-primary-light text-xs font-semibold uppercase tracking-widest">
          Powerful by design
        </p>

        <h2 className="mt-4 text-4xl md:text-5xl font-bold tracking-tight">
          More than a chatbot.
        </h2>

        <p className="mt-4 text-muted max-w-xl mx-auto">
          Engineered for research, reasoning and reliable
          knowledge discovery.
        </p>
      </div>

      <div className="grid md:grid-cols-3 gap-4">
        {features.map((feature, index) => {
          const Icon = feature.icon;

          return (
            <motion.article
              key={feature.title}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{
                duration: 0.4,
                delay: index * 0.06,
              }}
              className={`group relative overflow-hidden
                border border-border bg-surface rounded-2xl
                p-7 hover:border-primary/40 transition-colors
                ${feature.span || ""}`}
            >
              <div className="absolute -top-16 -right-16 w-40 h-40 bg-primary/10 blur-3xl rounded-full opacity-0 group-hover:opacity-100 transition-opacity" />

              <div className="relative">
                <div className="w-12 h-12 rounded-xl bg-primary/10 border border-primary/20 flex items-center justify-center mb-6">
                  <Icon
                    size={24}
                    className="text-primary-light"
                  />
                </div>

                <h3 className="text-xl font-semibold">
                  {feature.title}
                </h3>

                <p className="text-sm text-muted leading-relaxed mt-3">
                  {feature.description}
                </p>

                {feature.tags && (
                  <div className="flex flex-wrap gap-2 mt-6">
                    {feature.tags.map((tag) => (
                      <span
                        key={tag}
                        className="text-xs text-primary-light bg-primary/10 border border-primary/15 rounded-lg px-3 py-2"
                      >
                        {tag}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            </motion.article>
          );
        })}
      </div>
    </section>
  );
}