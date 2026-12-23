import { motion } from "framer-motion";
import {
  UploadCloud,
  MessageSquare,
  Network,
  FileCheck,
} from "lucide-react";

const steps = [
  {
    title: "Upload documents",
    description: "Build your private knowledge base with PDF documents.",
    icon: UploadCloud,
  },
  {
    title: "Ask anything",
    description: "Submit a question about your indexed documents.",
    icon: MessageSquare,
  },
  {
    title: "Agent collaboration",
    description: "Specialized agents retrieve, analyze and verify evidence.",
    icon: Network,
  },
  {
    title: "Discover insights",
    description: "Receive structured answers with supporting citations.",
    icon: FileCheck,
  },
];

export default function HowItWorks() {
  return (
    <section
      id="how-it-works"
      className="border-y border-border bg-surface/40 py-24"
    >
      <div className="max-w-7xl mx-auto px-6">
        <div className="text-center mb-14">
          <p className="text-primary-light text-xs uppercase tracking-widest font-semibold">
            How it works
          </p>

          <h2 className="text-4xl md:text-5xl font-bold tracking-tight mt-4">
            From documents to intelligence.
          </h2>
        </div>

        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-5">
          {steps.map((step, index) => {
            const Icon = step.icon;

            return (
              <motion.div
                key={step.title}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: index * 0.1 }}
                className="bg-background border border-border rounded-2xl p-6"
              >
                <div className="flex justify-between items-center mb-7">
                  <Icon
                    size={28}
                    className="text-primary-light"
                  />

                  <span className="text-3xl font-bold text-muted/30">
                    0{index + 1}
                  </span>
                </div>

                <h3 className="font-semibold text-lg">
                  {step.title}
                </h3>

                <p className="text-sm text-muted mt-3 leading-relaxed">
                  {step.description}
                </p>
              </motion.div>
            );
          })}
        </div>
      </div>
    </section>
  );
}