import React from 'react'
import { get, set, del, keys } from 'idb-keyval'

type Mission = { id:string, name:string, waypoints:{lat:number,lon:number}[], updated:number, vectorClock:number }

export default function MissionEditor(){
  const [list,setList] = React.useState<Mission[]>([])
  const [sel,setSel] = React.useState<string>('')

  React.useEffect(()=>{ load() },[])

  async function load(){
    const ks = await keys()
    const missions: Mission[] = []
    for(const k of ks){
      if(typeof k === 'string' && k.startsWith('mission:')){
        const m = await get(k) as Mission
        if(m) missions.push(m)
      }
    }
    setList(missions.sort((a,b)=>b.updated-a.updated))
  }

  async function add(){
    const id = crypto.randomUUID()
    const m: Mission = { id, name:`Mission ${list.length+1}`, waypoints:[], updated: Date.now(), vectorClock:1 }
    await set('mission:'+id, m); await load(); setSel(id)
  }

  async function save(m: Mission){
    m.updated = Date.now(); m.vectorClock += 1
    await set('mission:'+m.id, m); await load()
  }

  async function remove(id:string){
    await del('mission:'+id); await load(); if(sel===id) setSel('')
  }

  const current = list.find(x=>x.id===sel)||null

  return <div style={{display:'grid', gridTemplateColumns:'280px 1fr', gap:12}}>
    <div>
      <button onClick={add}>Nueva misión</button>
      <ul>
        {list.map(m=>(
          <li key={m.id} style={{display:'flex',justifyContent:'space-between', gap:8}}>
            <a href="#" onClick={()=>setSel(m.id)}>{m.name}</a>
            <button onClick={()=>remove(m.id)}>X</button>
          </li>
        ))}
      </ul>
    </div>
    <div>
      {!current && <div>Selecciona una misión…</div>}
      {current && <Editor m={current} onSave={save}/>}
    </div>
  </div>
}

function Editor({m,onSave}:{m:Mission,onSave:(m:Mission)=>void}){
  const [name,setName]=React.useState(m.name)
  const [wps,setWps]=React.useState(m.waypoints)

  function addWP(){ setWps([...wps,{lat:0,lon:0}]) }
  function setWP(i:number, k:'lat'|'lon', v:number){
    const arr=[...wps]; arr[i]={...arr[i],[k]:v}; setWps(arr)
  }

  return <div style={{display:'grid', gap:8}}>
    <input value={name} onChange={e=>setName(e.target.value)} />
    <button onClick={addWP}>Añadir waypoint</button>
    {wps.map((p,i)=>(<div key={i}>
      <input type="number" step="0.00001" value={p.lat} onChange={e=>setWP(i,'lat',parseFloat(e.target.value))}/> ,
      <input type="number" step="0.00001" value={p.lon} onChange={e=>setWP(i,'lon',parseFloat(e.target.value))}/>
    </div>))}
    <button onClick={()=>onSave({...m, name, waypoints:wps})}>Guardar</button>
  </div>
}
