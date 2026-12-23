export async function streamMessage({
  workspaceId,
  conversationId,
  message,
  strategy = "dense",
  onEvent,
  signal,
}) {
  const token = localStorage.getItem("access_token");
  const baseURL = import.meta.env.VITE_API_URL;

  const response = await fetch(
    `${baseURL}/workspaces/${workspaceId}/conversations/${conversationId}/stream`,
    {
      method: "POST",

      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
        Accept: "text/event-stream",
      },

      body: JSON.stringify({
        message,
        strategy,
      }),

      signal,
    }
  );

  if (!response.ok) {
    const error = await response.json().catch(() => null);

    throw new Error(
      typeof error?.detail === "string"
        ? error.detail
        : `Request failed: ${response.status}`
    );
  }

  if (!response.body) {
    throw new Error("Streaming is unavailable.");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();

  let buffer = "";
  let completed = false;

  const processEvent = (block) => {
    let event = "message";
    const dataLines = [];

    for (const line of block.split(/\r?\n/)) {
      if (line.startsWith("event:")) {
        event = line.slice(6).trim();
      }

      if (line.startsWith("data:")) {
        dataLines.push(line.slice(5).trimStart());
      }
    }

    if (!dataLines.length) return;

    const data = JSON.parse(dataLines.join("\n"));

    if (event === "error") {
      throw new Error(
        data.message ||
        data.detail ||
        data.error ||
        "Agent execution failed."
      );
    }

    onEvent?.(event, data);

    if (event === "completed") {
      completed = true;
    }
  };

  try {
    while (!completed) {
      const { value, done } = await reader.read();

      if (done) break;

      buffer += decoder.decode(value, {
        stream: true,
      });

      let separator;

      while ((separator = /\r?\n\r?\n/.exec(buffer))) {
        const block = buffer.slice(0, separator.index);

        buffer = buffer.slice(
          separator.index + separator[0].length
        );

        processEvent(block);

        if (completed) break;
      }
    }

    if (!completed) {
      buffer += decoder.decode();

      if (buffer.trim()) {
        processEvent(buffer);
      }
    }

    if (!completed) {
      throw new Error(
        "Connection closed before execution completed."
      );
    }

  } finally {
    await reader.cancel().catch(() => {});
    reader.releaseLock();
  }
}