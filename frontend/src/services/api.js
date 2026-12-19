
/** Handles communication with the existing HRULEX FastAPI backend.
 * Keeps chat and document-ingestion requests separate from UI components.
 */

async function handleResponse(response) {
  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || 'Something went wrong.');
  }

  return data;
}

export async function sendChatMessage(question) {
  const response = await fetch('/api/chat', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ question }),
  });

  return handleResponse(response);
}

export async function uploadHRDocument(file, adminKey) {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch('/api/ingest', {
    method: 'POST',
    headers: {
      'X-Admin-Key': adminKey,
    },
    body: formData,
  });

  return handleResponse(response);
}
