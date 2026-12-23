import { useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";

import {
  fetchDocumentStatus,
} from "../features/documents/documentSlice";

export default function useDocumentPolling(workspaceId) {
  const dispatch = useDispatch();

  const documents = useSelector(
    (state) => state.documents.documents
  );

  const currentWorkspaceId = useSelector(
    (state) => state.documents.workspaceId
  );

  const activeIds =
    currentWorkspaceId === workspaceId
      ? documents
          .filter((doc) =>
            ["pending", "processing"].includes(doc.status)
          )
          .map((doc) => doc.id)
          .sort()
          .join(",")
      : "";

  useEffect(() => {
    if (!workspaceId || !activeIds) return;

    let cancelled = false;
    let timer;

    const poll = async () => {
      if (cancelled) return;

      const documentIds = activeIds.split(",");

      await Promise.all(
        documentIds.map((documentId) =>
          dispatch(
            fetchDocumentStatus({
              workspaceId,
              documentId,
            })
          )
        )
      );

      if (!cancelled) {
        timer = setTimeout(poll, 3000);
      }
    };

    timer = setTimeout(poll, 3000);

    return () => {
      cancelled = true;
      clearTimeout(timer);
    };
  }, [workspaceId, activeIds, dispatch]);
}