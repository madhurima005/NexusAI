import api from "./axios";

export const getConversations = async (workspaceId) => {
  const response = await api.get(
    `/workspaces/${workspaceId}/conversations`
  );

  return response.data;
};

export const createConversation = async (
  workspaceId,
  conversationData
) => {
  const response = await api.post(
    `/workspaces/${workspaceId}/conversations`,
    conversationData
  );

  return response.data;
};

export const getMessages = async (
  workspaceId,
  conversationId
) => {
  const response = await api.get(
    `/workspaces/${workspaceId}/conversations/${conversationId}/messages`
  );

  return response.data;
};

export const sendMessage = async (
  workspaceId,
  conversationId,
  message,
  strategy = "dense"
) => {
  const response = await api.post(
    `/workspaces/${workspaceId}/conversations/${conversationId}/messages`,
    {
      message,
      strategy,
    }
  );

  return response.data;
};