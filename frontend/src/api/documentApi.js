import api from "./axios";

export const getDocuments = async (workspaceId) => {
  const response = await api.get(
    `/workspaces/${workspaceId}/documents`
  );

  return response.data;
};

export const uploadDocument = async (workspaceId, file) => {
  const formData = new FormData();

  formData.append("file", file);

  const response = await api.post(
    `/workspaces/${workspaceId}/documents`,
    formData,
    {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    }
  );

  return response.data;
};

export const getDocument = async (workspaceId, documentId) => {
  const response = await api.get(
    `/workspaces/${workspaceId}/documents/${documentId}`
  );

  return response.data;
};

export const deleteDocument = async (workspaceId, documentId) => {
  await api.delete(
    `/workspaces/${workspaceId}/documents/${documentId}`
  );

  return documentId;
};