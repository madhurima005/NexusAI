import { useEffect, useRef } from "react";
import { AlertTriangle, Loader2 } from "lucide-react";

export default function DeleteDocumentModal({
  document,
  deleting,
  onClose,
  onConfirm,
}) {
  const dialogRef = useRef(null);

  useEffect(() => {
    const dialog = dialogRef.current;

    dialog.showModal();

    return () => {
      dialog.close();
    };
  }, []);

  return (
    <dialog
      ref={dialogRef}
      onCancel={(event) => {
        event.preventDefault();

        if (!deleting) onClose();
      }}
      className="m-auto w-[90%] max-w-sm
        rounded-xl border border-border
        bg-background text-ink p-6
        backdrop:bg-black/40"
    >

      <div className="w-11 h-11 rounded-full
        bg-red-100 flex items-center justify-center mb-4">

        <AlertTriangle
          size={22}
          className="text-red-600"
        />

      </div>

      <h2 className="text-lg font-semibold">
        Delete document?
      </h2>

      <p className="text-sm text-muted mt-3 break-words">
        Are you sure you want to delete{" "}
        <strong>{document.filename}</strong>?
      </p>

      <p className="text-xs text-muted mt-2">
        The PDF and its indexed knowledge will be
        permanently removed from this workspace.
      </p>

      <div className="flex justify-end gap-3 mt-6">

        <button
          onClick={onClose}
          disabled={deleting}
          className="px-4 py-2 text-sm rounded-lg
            border border-border disabled:opacity-50"
        >
          Cancel
        </button>

        <button
          onClick={onConfirm}
          disabled={deleting}
          className="px-4 py-2 text-sm rounded-lg
            bg-red-600 text-white flex items-center
            gap-2 disabled:opacity-50"
        >
          {deleting && (
            <Loader2 size={15} className="animate-spin" />
          )}

          {deleting ? "Deleting..." : "Delete"}

        </button>

      </div>

    </dialog>
  );
}