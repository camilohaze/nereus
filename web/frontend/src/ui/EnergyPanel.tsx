import React from 'react'
import * as echarts from 'echarts'

type Summary = {
  ts: number
  pv: { panels: { id: string, watts: number, wh_day: number }[], total_watts: number, total_wh_day: number }
  hydro: { turbines: { id: string, watts: number, wh_day: number }[], total_watts: number, total_wh_day: number }
  soc: number
}
type Point = { t: number, pv_w: number[], hydro_w: number[] }

async function getJSON<T=any>(url: string): Promise<T>{
  const r = await fetch(url, { headers: { 'accept':'application/json' } })
  if(!r.ok) throw new Error(await r.text())
  return r.json()
}


function useSummary(){
  const [data,setData] = React.useState<Summary|null>(null)
  const [err,setErr]   = React.useState<string>('')
  const wsRef = React.useRef<WebSocket|null>(null)

  React.useEffect(()=>{
    let alive=true
    // Intentar WS
    const proto = location.protocol === 'https:' ? 'wss' : 'ws'
    const wsUrl = `${proto}://${location.host}/ws/energy`
    try{
      const ws = new WebSocket(wsUrl)
      wsRef.current = ws
      ws.onmessage = (ev)=>{
        try{
          const j = JSON.parse(ev.data)
          if(alive) setData(j)
        }catch{}
      }
      ws.onerror = ()=>{ /* fallback a polling */ }
    }catch{}

    const tick=async()=>{
      try{
        const j = await getJSON<Summary>('/api/energy/summary')
        if(alive && !wsRef.current) setData(j)
      }catch(e:any){ if(alive) setErr(e.message||'ERR') }
    }

    // Fallback poll cada 5s
    const id = setInterval(tick, 5000); tick()

    return ()=>{ alive=false; clearInterval(id); try{ wsRef.current?.close() }catch{} }
  },[])
  return {data, err}
}

  const [data,setData] = React.useState<Summary|null>(null)
  const [err,setErr]   = React.useState<string>('')
  React.useEffect(()=>{
    let alive=true
    const tick=async()=>{
      try{
        const j = await getJSON<Summary>('/api/energy/summary')
        if(alive) setData(j)
      }catch(e:any){ if(alive) setErr(e.message||'ERR') }
    }
    tick()
    const id = setInterval(tick, 5000)
    return ()=>{ alive=false; clearInterval(id) }
  },[])
  return {data, err}
}

function useSeries(){
  const [rows,setRows] = React.useState<Point[]>([])
  const [err,setErr]   = React.useState<string>('')
  React.useEffect(()=>{
    let alive=true
    const load=async()=>{
      try{
        const j = await getJSON<{points:Point[]}>('/api/energy/timeseries?window=72h')
        if(alive) setRows(j.points||[])
      }catch(e:any){ if(alive) setErr(e.message||'ERR') }
    }
    load()
    const id = setInterval(load, 15000)
    return ()=>{ alive=false; clearInterval(id) }
  },[])
  return {rows, err}
}

function Gauge({label, value, unit}:{label:string,value:number,unit:string}){
  return <div style={{padding:10, border:'1px solid #333', borderRadius:8, minWidth:160}}>
    <div style={{fontSize:12, opacity:0.8}}>{label}</div>
    <div style={{fontSize:24, fontWeight:600}}>{value.toFixed(1)} {unit}</div>
  </div>
}

export default function EnergyPanel(){
  const {data, err} = useSummary()
  const {rows} = useSeries()
  const chartRef = React.useRef<HTMLDivElement>(null)
  const chartRef2 = React.useRef<HTMLDivElement>(null)

  React.useEffect(()=>{
    if(!chartRef.current) return
    const chart = echarts.init(chartRef.current)
    const t = rows.map(r=> new Date(r.t).toLocaleTimeString())
    const pvSum = rows.map(r=> r.pv_w.reduce((a,b)=>a+b,0))
    const hySum = rows.map(r=> r.hydro_w.reduce((a,b)=>a+b,0))
    chart.setOption({
      title:{ text:'Potencia (W) 72 h' },
      tooltip:{ trigger:'axis' },
      legend:{ data:['PV','Hidro']},
      xAxis:{ type:'category', data:t },
      yAxis:{ type:'value', name:'W' },
      series:[
        { name:'PV', type:'line', data: pvSum, smooth:true, areaStyle:{} },
        { name:'Hidro', type:'line', data: hySum, smooth:true, areaStyle:{} }
      ]
    })
    const ro = new ResizeObserver(()=>chart.resize()); ro.observe(chartRef.current)
    return ()=>{ ro.disconnect(); chart.dispose() }
  }, [JSON.stringify(rows)])

  React.useEffect(()=>{
    if(!chartRef2.current || !data) return
    const chart = echarts.init(chartRef2.current)
    const pv = data.pv.panels
    const hy = data.hydro.turbines
    chart.setOption({
      title:{ text:'Distribución diaria (Wh/día)' },
      tooltip:{ trigger:'item' },
      legend:{},
      series:[
        { type:'pie', radius:['30%','60%'], name:'PV', center:['30%','50%'],
          data: pv.map((p,i)=> ({ name:p.id, value:p.wh_day })) },
        { type:'pie', radius:['30%','60%'], name:'Hidro', center:['75%','50%'],
          data: hy.map((t,i)=> ({ name:t.id, value:t.wh_day })) }
      ]
    })
    const ro = new ResizeObserver(()=>chart.resize()); ro.observe(chartRef2.current)
    return ()=>{ ro.disconnect(); chart.dispose() }
  }, [JSON.stringify(data)])

  return <div style={{padding:12, display:'grid', gap:12}}>
    <div style={{display:'flex', gap:12, flexWrap:'wrap'}}>
      <Gauge label="PV actual" value={data?.pv.total_watts||0} unit="W"/>
      <Gauge label="Hidro actual" value={data?.hydro.total_watts||0} unit="W"/>
      <Gauge label="PV hoy" value={data?.pv.total_wh_day||0} unit="Wh"/>
      <Gauge label="Hidro hoy" value={data?.hydro.total_wh_day||0} unit="Wh"/>
      <Gauge label="SoC" value={data?.soc||0} unit="%"/>
    </div>
    <div style={{height:320}} ref={chartRef}/>
    <div style={{height:320}} ref={chartRef2}/>
    {err && <div style={{color:'#e53935'}}>Error: {err} — Verifica conexión a energyd o API.</div>}
  </div>
}
