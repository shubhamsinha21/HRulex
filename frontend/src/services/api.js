/** Handles authenticated communication with the HRULEX backend.
 * Supports chat history, document uploads, and session management.
 */

async function handleResponse(response) {
  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || 'Something went wrong.');
  }

  return data;
}

export async function sendChatMessage(question, sessionId = null) {
  const response = await fetch('/api/chat', {
    method: 'POST',
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      question,
      session_id: sessionId,
    }),
  });

  return handleResponse(response);
}

export async function getChatSessions() {
  const response = await fetch('/api/chat/sessions', {
    method: 'GET',
    credentials: 'include',
  });

  return handleResponse(response);
}

export async function getChatSession(sessionId) {
  const response = await fetch(`/api/chat/sessions/${sessionId}`, {
    method: 'GET',
    credentials: 'include',
  });

  return handleResponse(response);
}

export async function uploadHRDocument(file, options = {}) {
  const formData = new FormData();

  formData.append('file', file);

  if (options && typeof options === 'object') {
    formData.append('visibility', options.visibility || 'company');

    if (options.allowedRoles?.length) {
      formData.append('allowed_roles', options.allowedRoles.join(','));
    }

    if (options.allowedDepartments?.length) {
      formData.append(
        'allowed_departments',
        options.allowedDepartments.join(',')
      );
    }
  }

  const response = await fetch('/api/ingest', {
    method: 'POST',
    credentials: 'include',
    body: formData,
  });

  return handleResponse(response);
}