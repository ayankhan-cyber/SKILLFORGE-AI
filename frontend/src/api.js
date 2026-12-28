async function call(path, options) {
  let reply
  try {
    reply = await fetch(`/api${path}`, options)
  } catch {
    throw new Error('The SkillForge server is not answering. Check that it is running.')
  }
  const body = await reply.json().catch(() => null)
  if (!reply.ok) {
    const detail = typeof body?.detail === 'string' ? body.detail : 'Something went wrong. Please try again.'
    throw Object.assign(new Error(detail), { status: reply.status })
  }
  return body
}

const post = (path, body = {}) =>
  call(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })

export const api = {
  health: () => call('/health'),
  load: (id) => call(`/sessions/${id}`),
  create: (file, text) => {
    const form = new FormData()
    if (file) form.append('file', file)
    else form.append('text', text)
    return call('/sessions', { method: 'POST', body: form })
  },
  act: (id, action, body) => post(`/sessions/${id}/${action}`, body),
}
