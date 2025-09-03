import React from 'react'
import { get, set, del, keys } from 'idb-keyval'

type Entry = { key:string, size:number, ts:number }

export default function CacheManager(){
  const [list,setList] = React.useState<Entry[]>([])
  const [quota,setQuota] = React.useState<number>(512*1024*1024) // 512MB default

  React.useEffect(()=>{ load() },[])

  async function load(){
    const ks = await keys()
    const out: Entry[] = []
    for(const k of ks){
      if(typeof k==='string' && (k.endsWith('.pmtiles') || k.match(/\.tif{1,2}$/))){
        const b = await get(k) as Blob
        if(b) out.push({ key:k, size:b.size, ts: Date.now() })
      }
    }
    setList(out.sort((a,b)=>b.ts-a.ts))
  }

  async function purge(){
    let total = list.reduce((a,b)=>a+b.size,0)
    const arr=[...list].sort((a,b)=>a.ts-b.ts) // oldest first
    while(total>quota && arr.length){
      const r = arr.shift()!
      await del(r.key)
      total -= r.size
    }
    await load()
  }

  return <div>
    <div>Cuota: <input type="number" value={quota} onChange={e=>setQuota(parseInt(e.target.value))}/> bytes</div>
    <button onClick={purge}>Purgar LRU</button>
    <table><thead><tr><th>Clave</th><th>Tamaño</th></tr></thead>
      <tbody>{list.map(e=>(<tr key={e.key}><td>{e.key}</td><td>{e.size}</td></tr>))}</tbody>
    </table>
  </div>
}
