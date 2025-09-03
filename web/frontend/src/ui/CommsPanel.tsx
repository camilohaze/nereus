import React from 'react'

type Link = { name:string, rssi?:number, snr?:number, latency_ms?:number, up?:boolean, cost?:number }
type Links = { ts?:number, links: Link[] }

export default function CommsPanel(){
  const [d,setD] = React.useState<Links>({links:[]})
  const [err,setErr] = React.useState('')

  React.useEffect(()=>{
    let alive=true
    const proto = location.protocol === 'https:' ? 'wss' : 'ws'
    const ws = new WebSocket(`${proto}://${location.host}/ws/comms`)
    ws.onmessage = (ev)=>{
      try{
        const j = JSON.parse(ev.data)
        if(alive) setD(j)
      }catch(e:any){ setErr(String(e)) }
    }
    ws.onerror = ()=> setErr('WS error')
    return ()=>{ alive=false; try{ws.close()}catch{} }
  }, [])

  return <div style={{display:'grid', gap:12}}>
    <table style={{borderCollapse:'collapse', minWidth:600}}>
      <thead><tr>
        <Th>Enlace</Th><Th>Estado</Th><Th>RSSI</Th><Th>SNR</Th><Th>Latencia</Th><Th>Costo</Th>
      </tr></thead>
      <tbody>
        {(d.links||[]).map((l,idx)=> (
          <tr key={idx} style={{borderBottom:'1px solid #333'}}>
            <Td>{l.name}</Td>
            <Td>{l.up ? 'UP' : 'DOWN'}</Td>
            <Td>{fmt(l.rssi,' dBm')}</Td>
            <Td>{fmt(l.snr,' dB')}</Td>
            <Td>{fmt(l.latency_ms,' ms')}</Td>
            <Td>{fmt(l.cost,'')}</Td>
          </tr>
        ))}
      </tbody>
    </table>
    {err && <div style={{color:'#e53935'}}>Error: {err}</div>}
  </div>
}

function Th({children}:{children:any}){ return <th style={{textAlign:'left', padding:'8px 12px'}}>{children}</th> }
function Td({children}:{children:any}){ return <td style={{padding:'8px 12px'}}>{children}</td> }
function fmt(v?:number, unit:string=''){ return (v==null?'-':`${v}${unit}`) }
