import { set, get, del } from 'idb-keyval'

type QItem = { id:string, url:string, init:RequestInit, ts:number }
const KEY = 'offline-queue-v1'

export async function enqueue(url:string, init:RequestInit){
  const q: QItem[] = (await get(KEY)) || []
  const item: QItem = { id: `${Date.now()}-${Math.random().toString(36).slice(2)}`, url, init, ts: Date.now() }
  q.push(item); await set(KEY, q)
}

export async function flush(){
  const q: QItem[] = (await get(KEY)) || []
  const rest: QItem[] = []
  for(const it of q){
    try{
      const r = await fetch(it.url, it.init)
      if(!r.ok) throw new Error(`HTTP ${r.status}`)
    }catch{
      rest.push(it)
    }
  }
  await set(KEY, rest)
  return { sent: q.length - rest.length, pending: rest.length }
}

window.addEventListener('online', ()=>{ flush() })
