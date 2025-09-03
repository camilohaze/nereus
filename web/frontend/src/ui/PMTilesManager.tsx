import React, { useState } from 'react'

export default function PMTilesManager(){
  const [url,setUrl] = useState('https://example.com/base.pmtiles')
  const [name,setName] = useState('base')
  const [prog,setProg] = useState<{loaded:number,total?:number}>({loaded:0})
  const [hex,setHex] = useState('')
  const [list,setList] = useState<any[]>(JSON.parse(localStorage.getItem('pmtiles_sources')||'[]'))

  const download = async ()=>{
    setProg({loaded:0}); setHex('')
    const res = await fetch(url)
    const total = Number(res.headers.get('Content-Length')||0)
    const reader = res.body!.getReader()
    let recvd = 0; const chunks: Uint8Array[] = []
    while(true){
      const {value, done} = await reader.read()
      if(done) break
      if(value){ chunks.push(value); recvd+=value.length; setProg({loaded:recvd, total}) }
    }
    const blob = new Blob(chunks)
    const hbuf = await crypto.subtle.digest('SHA-256', await blob.arrayBuffer())
    const hex = Array.from(new Uint8Array(hbuf)).map(b=>b.toString(16).padStart(2,'0')).join(''); setHex(hex)
    const cache = await caches.open('pmtiles-cache'); await cache.put(url, new Response(blob))
    const entry = { name, url, hex, ts: Date.now() }
    const cur = JSON.parse(localStorage.getItem('pmtiles_sources')||'[]'); cur.push(entry)
    localStorage.setItem('pmtiles_sources', JSON.stringify(cur)); setList(cur)
    alert('PMTiles descargado y cacheado offline.')
  }

  const remove = async (u:string)=>{
    const cache = await caches.open('pmtiles-cache'); await cache.delete(u)
    const cur = (JSON.parse(localStorage.getItem('pmtiles_sources')||'[]') as any[]).filter(x=>x.url!==u)
    localStorage.setItem('pmtiles_sources', JSON.stringify(cur)); setList(cur)
  }

  return <div style={{padding:12}}>
    <h3>Capas Offline (PMTiles)</h3>
    <div>
      <label>Nombre: </label><input value={name} onChange={e=>setName(e.target.value)} style={{width:160}}/>
      <label style={{marginLeft:8}}>URL .pmtiles: </label><input value={url} onChange={e=>setUrl(e.target.value)} style={{width:'40%'}}/>
      <button onClick={download} style={{marginLeft:8}}>Descargar</button>
    </div>
    <div style={{marginTop:8}}>Progreso: {prog.total? Math.round(100*prog.loaded/(prog.total||1)) : (prog.loaded>0?'…':'0')}% {hex && <span> SHA-256: <code>{hex}</code></span>}</div>
    <h4 style={{marginTop:12}}>Capas registradas</h4>
    <ul>{list.map((e:any)=>(<li key={e.url}><strong>{e.name}</strong> — {e.url} — <code>{(e.hex||'').slice(0,10)}…</code> <button onClick={()=>remove(e.url)} style={{marginLeft:8}}>Eliminar</button></li>))}</ul>
  </div>
}

export function PrefetchList(){
  const [list,setList] = React.useState<string>('[\n  {"name":"base","url":"https://example.com/base.pmtiles"}\n]')
  async function prefetch(){
    let items:any[] = []
    try{ items = JSON.parse(list) }catch{ alert('JSON inválido'); return }
    for(const it of items){
      const res = await fetch(it.url); const blob = await res.blob()
      const hex = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', await blob.arrayBuffer()))).map(b=>b.toString(16).padStart(2,'0')).join('')
      const cache = await caches.open('pmtiles-cache'); await cache.put(it.url, new Response(blob))
      const entry = { name: it.name || it.url.split('/').pop(), url: it.url, hex, ts: Date.now() }
      const cur = JSON.parse(localStorage.getItem('pmtiles_sources')||'[]'); cur.push(entry)
      localStorage.setItem('pmtiles_sources', JSON.stringify(cur))
    }
    alert('Prefetch completado')
  }
  return <div style={{marginTop:12}}>
    <h4>Prefetch de lista</h4>
    <textarea style={{width:'100%',height:120}} value={list} onChange={e=>setList(e.target.value)}/>
    <div><button onClick={prefetch}>Prefetch</button></div>
  </div>
}
