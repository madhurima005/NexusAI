import {
  FileText,
  Trash2,
  Loader2,
  CheckCircle2,
  Clock,
  AlertCircle,
} from "lucide-react";

const statusConfig = {
  pending: {
    label: "Pending",
    color: "text-amber-600",
    icon: Clock,
  },
  processing: {
    label: "Processing",
    color: "text-blue-600",
    icon: Loader2,
  },
  indexed: {
    label: "Indexed",
    color: "text-green-700",
    icon: CheckCircle2,
  },
  failed: {
    label: "Failed",
    color: "text-red-600",
    icon: AlertCircle,
  },
  deleting: {
    label: "Deleting",
    color: "text-muted",
    icon: Loader2,
  },
};

export default function DocumentCard({
  document,
  deleting,
  onDelete,
}) {
  const status =
    statusConfig[document.status] || statusConfig.pending;

  const StatusIcon = status.icon;

  const isProcessing = ["pending", "processing"].includes(
    document.status
  );

  return (
    <div className="border border-border rounded-lg
      bg-surface p-3">

      {/* Document name */}
      <div className="flex items-center gap-2">

        <FileText
          size={18}
          className="text-primary shrink-0"
        />

        <p
          title={document.filename}
          className="text-xs font-medium truncate flex-1"
        >
          {document.filename}
        </p>

        <button
          onClick={() => onDelete(document)}
          disabled={deleting || isProcessing}
          title="Delete document"
          aria-label={`Delete ${document.filename}`}
          className="p-1.5 rounded text-muted
            hover:bg-red-100 hover:text-red-600
            disabled:opacity-40 transition-colors"
        >
          {deleting ? (
            <Loader2 size={15} className="animate-spin" />
          ) : (
            <Trash2 size={15} />
          )}
        </button>

      </div>

      {/* Indexing status */}
      <div className={`flex items-center gap-1.5
        mt-3 text-xs ${status.color}`}>

        <StatusIcon
          size={13}
          className={
            ["processing", "deleting"].includes(document.status)
              ? "animate-spin"
              : ""
          }
        />

        {status.label}

      </div>

      {/* Document statistics */}
      {document.status === "indexed" && (
        <p className="text-xs text-muted mt-2">
          {document.page_count} pages
          {" · "}
          {document.chunk_count} chunks
        </p>
      )}

      {/* Error message */}
      {document.status === "failed" && (
        <p className="text-xs text-red-600 mt-2 break-words">
          {document.error_message || "Indexing failed."}
        </p>
      )}

    </div>
  );
}