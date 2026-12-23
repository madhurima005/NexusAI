import { Link } from "react-router-dom";
import {
  PanelLeft,
  PanelRight,
  ChevronRight,
} from "lucide-react";

export default function WorkspaceHeader({
  workspace,
  leftOpen,
  rightOpen,
  toggleLeft,
  toggleRight,
}) {
  return (
    <header className="h-16 shrink-0 border-b border-border
      bg-background flex items-center justify-between px-4 gap-3">

      <div className="flex items-center gap-3 min-w-0">

        <button
          onClick={toggleLeft}
          aria-label="Toggle conversation sidebar"
          aria-expanded={leftOpen}
          className="p-2 rounded-md hover:bg-surface-light"
        >
          <PanelLeft size={20} />
        </button>

        <Link
          to="/dashboard"
          className="font-editorial text-3xl hidden sm:block"
        >
          nexus<span className="text-primary">.</span>
        </Link>

        <ChevronRight
          size={15}
          className="text-muted shrink-0"
        />

        <span className="text-sm font-medium truncate">
          {workspace.name}
        </span>

      </div>

      <button
        onClick={toggleRight}
        aria-label="Toggle document sidebar"
        aria-expanded={rightOpen}
        className="p-2 rounded-md hover:bg-surface-light"
      >
        <PanelRight size={20} />
      </button>

    </header>
  );
}