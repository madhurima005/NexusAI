import { useRef, useState } from "react";
import {
  UploadCloud,
  FileText,
  Loader2,
} from "lucide-react";

import { useSelector, useDispatch } from "react-redux";
import { toast } from "sonner";

import {
  addDocument,
  removeDocument,
} from "../../features/documents/documentSlice";

import DocumentCard from "./DocumentCard";
import DeleteDocumentModal from "./DeleteDocumentModal";

export default function DocumentPanel() {
  const dispatch = useDispatch();
  const fileInputRef = useRef(null);

  const [selectedDocument, setSelectedDocument] =
    useState(null);

  const {
    workspaceId,
    documents,
    loading,
    uploading,
    deletingIds,
    error,
  } = useSelector((state) => state.documents);

  const isDeleting = selectedDocument
    ? deletingIds.includes(selectedDocument.id)
    : false;

  // Upload PDF
  const handleUpload = async (event) => {
    const file = event.target.files?.[0];

    event.target.value = "";

    if (!file || !workspaceId || uploading) return;

    if (!file.name.toLowerCase().endsWith(".pdf")) {
      toast.error("Only PDF files are allowed.");
      return;
    }

    if (file.size === 0) {
      toast.error("The file is empty.");
      return;
    }

    if (file.size > 20 * 1024 * 1024) {
      toast.error("Maximum file size is 20 MB.");
      return;
    }

    try {
      const result = await dispatch(
        addDocument({ workspaceId, file })
      ).unwrap();

      if (result.document.status === "indexed") {
        toast.success("Document is already indexed.");
      } else {
        toast.success("Document submitted for indexing.");
      }

    } catch (error) {
      toast.error(
        typeof error === "string" ? error : "Upload failed."
      );
    }
  };

  // Delete document
  const handleDelete = async () => {
    if (!selectedDocument || !workspaceId || isDeleting) {
      return;
    }

    try {
      await dispatch(
        removeDocument({
          workspaceId,
          documentId: selectedDocument.id,
        })
      ).unwrap();

      toast.success("Document deleted successfully.");

      setSelectedDocument(null);

    } catch (error) {
      toast.error(
        typeof error === "string" ? error : "Deletion failed."
      );
    }
  };

  return (
    <aside className="w-full h-full bg-background
      border-l border-border flex flex-col p-4">

      {/* Header */}
      <div className="mb-5">

        <h2 className="font-semibold">
          Sources
        </h2>

        <p className="text-xs text-muted mt-1">
          Workspace knowledge base
        </p>

      </div>

      {/* File input */}
      <input
        ref={fileInputRef}
        type="file"
        accept=".pdf,application/pdf"
        onChange={handleUpload}
        className="hidden"
      />

      {/* Upload button */}
      <button
        onClick={() => fileInputRef.current?.click()}
        disabled={uploading || loading || !workspaceId}
        className="border border-dashed border-primary/40
          rounded-lg p-5 flex flex-col items-center
          gap-3 hover:bg-surface transition-colors
          disabled:opacity-60"
      >

        {uploading ? (
          <Loader2
            size={28}
            className="animate-spin text-primary"
          />
        ) : (
          <UploadCloud
            size={28}
            className="text-primary"
          />
        )}

        <span className="text-sm font-medium text-primary">
          {uploading ? "Uploading..." : "Upload PDF"}
        </span>

        <span className="text-xs text-muted">
          Maximum 20 MB per file
        </span>

      </button>

      {/* Document list */}
      <div className="flex-1 min-h-0 overflow-y-auto mt-8">

        <h3 className="text-xs font-semibold
          uppercase tracking-wider text-muted">

          Documents ({documents.length})

        </h3>

        {loading ? (
          <div className="flex justify-center py-10">

            <Loader2
              size={22}
              className="animate-spin text-primary"
            />

          </div>

        ) : error ? (
          <p className="text-xs text-red-600 py-6">
            {error}
          </p>

        ) : documents.length === 0 ? (
          <div className="text-center py-10">

            <FileText
              size={26}
              className="mx-auto text-muted mb-3"
            />

            <p className="text-xs text-muted">
              No documents uploaded.
            </p>

          </div>

        ) : (
          <div className="space-y-3 mt-4">

            {documents.map((document) => (
              <DocumentCard
                key={document.id}
                document={document}
                deleting={deletingIds.includes(document.id)}
                onDelete={setSelectedDocument}
              />
            ))}

          </div>
        )}

      </div>

      {/* Delete confirmation */}
      {selectedDocument && (
        <DeleteDocumentModal
          document={selectedDocument}
          deleting={isDeleting}
          onClose={() => setSelectedDocument(null)}
          onConfirm={handleDelete}
        />
      )}

    </aside>
  );
}