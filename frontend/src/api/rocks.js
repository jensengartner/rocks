const API_BASE = 'http://localhost:8000'

async function handleResponse(response) {
  if (!response.ok) {
    const body = await response.json().catch(() => ({}))
    const message = body.detail || response.statusText || 'Request failed'
    throw new Error(typeof message === 'string' ? message : JSON.stringify(message))
  }
  if (response.status === 204) {
    return null
  }
  return response.json()
}

export function uploadUrl(filename) {
  if (!filename) return null
  return `${API_BASE}/uploads/${filename}`
}

export function listRocks({ search, sort, order } = {}) {
  const params = new URLSearchParams()
  if (search) params.set('search', search)
  if (sort) params.set('sort', sort)
  if (order) params.set('order', order)
  const query = params.toString()
  return fetch(`${API_BASE}/rocks${query ? `?${query}` : ''}`).then(handleResponse)
}

export function getRock(id) {
  return fetch(`${API_BASE}/rocks/${id}`).then(handleResponse)
}

export function createRock(formData) {
  return fetch(`${API_BASE}/rocks`, {
    method: 'POST',
    body: formData,
  }).then(handleResponse)
}

export function updateRock(id, formData) {
  return fetch(`${API_BASE}/rocks/${id}`, {
    method: 'PUT',
    body: formData,
  }).then(handleResponse)
}

export function deleteRock(id) {
  return fetch(`${API_BASE}/rocks/${id}`, {
    method: 'DELETE',
  }).then(handleResponse)
}

// TODO: Wire up when ML identify service is implemented (Phase 2).
export function identifyRock(formData) {
  return fetch(`${API_BASE}/rocks/identify`, {
    method: 'POST',
    body: formData,
  }).then(handleResponse)
}
