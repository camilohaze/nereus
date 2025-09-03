export async function apiFetch(input: RequestInfo, init: RequestInit = {}){
  const t = localStorage.getItem('token')
  const headers = new Headers(init.headers || {})
  if(t) headers.set('Authorization', `Bearer ${t}`)
  return fetch(input, { ...init, headers })
}
