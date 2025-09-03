export type WSHandler = (msg:any)=>void

export function connectTelem(onmsg:WSHandler){
  const base = import.meta.env.VITE_WS_URL || (import.meta.env.VITE_API_BASE || 'http://localhost:8000').replace('http','ws') + '/ws/telem'
  let url = base.startsWith('ws') ? base : `ws://${base}`
  let tries = 0
  let ws: WebSocket | null = null
  function connect(){
    tries++
    ws = new WebSocket(url)
    ws.onopen = ()=>{ tries=0 }
    ws.onmessage = ev => { try{ onmsg(JSON.parse(ev.data)) }catch{ /* ignore */ } }
    ws.onclose = ()=>{
      const backoff = Math.min(10000, 500 * Math.pow(2,tries))
      setTimeout(()=>connect(), backoff)
    }
    ws.onerror = ()=>{ ws?.close() }
  }
  connect()
  // SSE fallback after 3 failed tries
  setTimeout(()=>{
    if(tries>=3){
      try{
        const httpBase = (import.meta.env.VITE_API_BASE || 'http://localhost:8000')
        const es = new EventSource(`${httpBase}/sse/telem`)
        es.onmessage = ev => { try{ onmsg(JSON.parse(ev.data)) }catch{} }
      }catch{ /* ignore */ }
    }
  }, 2000)
  return ()=>{ try{ ws?.close() }catch{} }
}
