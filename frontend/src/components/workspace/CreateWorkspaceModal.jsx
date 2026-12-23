import { useEffect, useRef, useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { X, Loader2 } from "lucide-react";
import { toast } from "sonner";

import { addWorkspace } from "../../features/workspace/workspaceSlice";
import FormInput from "../ui/FormInput";

export default function CreateWorkspaceModal({ onClose }) {
  const dialogRef = useRef(null);
  const dispatch = useDispatch();

  const { creating } = useSelector(
    (state) => state.workspace
  );

  const [form, setForm] = useState({
    name: "",
    description: "",
  });

  useEffect(() => {
    const dialog = dialogRef.current;

    if (!dialog.open) {
      dialog.showModal();
    }

    return () => {
      if (dialog.open) dialog.close();
    };
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!form.name.trim()) {
      toast.error("Workspace name is required");
      return;
    }

    try {
      await dispatch(
        addWorkspace({
          name: form.name.trim(),
          description: form.description.trim() || null,
        })
      ).unwrap();

      toast.success("Workspace created");
      onClose();

    } catch (error) {
      toast.error(error || "Failed to create workspace");
    }
  };

  return (
    <dialog
      ref={dialogRef}
      aria-labelledby="workspace-modal-title"
      onCancel={(e) => {
        e.preventDefault();
        if (!creating) onClose();
      }}
      className="fixed inset-0 m-auto w-[calc(100%-2rem)]
        max-w-md bg-white text-ink rounded-xl
        border border-border p-6 shadow-xl
        backdrop:bg-black/35"
    >
      <div className="flex items-center justify-between">

        <h2
          id="workspace-modal-title"
          className="text-xl font-semibold"
        >
          Create workspace
        </h2>

        <button
          onClick={onClose}
          disabled={creating}
          aria-label="Close dialog"
          className="text-muted"
        >
          <X size={20} />
        </button>
      </div>

      <p className="text-sm text-muted mt-3 mb-6">
        Create a dedicated space for your research documents.
      </p>

      <form onSubmit={handleSubmit} className="space-y-5">

        <FormInput
          label="Workspace name"
          placeholder="e.g. System Design"
          value={form.name}
          onChange={(e) =>
            setForm({ ...form, name: e.target.value })
          }
          maxLength={100}
          required
        />

        <div>
          <label
            htmlFor="workspace-description"
            className="block text-sm font-medium mb-2"
          >
            Description (optional)
          </label>

          <textarea
            id="workspace-description"
            value={form.description}
            onChange={(e) =>
              setForm({ ...form, description: e.target.value })
            }
            placeholder="What are you researching?"
            maxLength={2000}
            rows={4}
            className="w-full border border-border rounded-lg
              p-3 text-sm resize-none focus:border-primary
              outline-none"
          />
        </div>

        <div className="flex justify-end gap-3">

          <button
            type="button"
            onClick={onClose}
            disabled={creating}
            className="border border-border rounded-lg
              px-4 py-3 text-sm"
          >
            Cancel
          </button>

          <button
            type="submit"
            disabled={creating}
            className="bg-primary text-white rounded-lg
              px-4 py-3 text-sm flex items-center gap-2
              disabled:opacity-60"
          >
            {creating && (
              <Loader2 size={16} className="animate-spin" />
            )}

            {creating ? "Creating..." : "Create workspace"}
          </button>

        </div>
      </form>
    </dialog>
  );
}