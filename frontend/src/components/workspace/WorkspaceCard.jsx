import { Link } from "react-router-dom";
import { Folder, ArrowUpRight } from "lucide-react";

export default function WorkspaceCard({ workspace }) {
  return (
    <Link
      to={`/workspace/${workspace.id}`}
      className="group bg-white border border-border
        rounded-xl p-6 hover:border-primary/60
        hover:shadow-sm transition-all flex flex-col"
    >
      <div className="flex items-center justify-between">

        <div className="bg-primary/10 rounded-lg p-3">
          <Folder size={23} className="text-primary" />
        </div>

        <ArrowUpRight
          size={19}
          className="text-muted group-hover:text-primary"
        />
      </div>

      <h3 className="font-semibold text-lg mt-5 break-words">
        {workspace.name}
      </h3>

      <p className="text-sm text-muted mt-2
        line-clamp-2 min-h-10 break-words">
        {workspace.description || "No description added."}
      </p>

      <div className="border-t border-border mt-5 pt-4">

        <p className="text-xs text-muted">
          Created{" "}
          {new Date(workspace.created_at).toLocaleDateString(
            "en-IN",
            {
              day: "numeric",
              month: "short",
              year: "numeric",
            }
          )}
        </p>

      </div>
    </Link>
  );
}