import React from 'react'
import * as echarts from 'echarts'

type NavState = {
  ts?: number
  lat?: number
  lon?: number
  sog?: number   // speed over ground (kn)
  cog?: number   // course over ground (deg)
  yaw?: number   // heading (deg)
  mode?: string
}

export default function NavPanel(){
  const [st,setSt] = React.useState<NavState>({})
  const [err,setErr] = React.useState<string>('')
  const chartRef = React.useRef<HTMLDivElement>(null)
  const speedRef = React.useRef<HTMLDivElement>(null)
  const series = React.useRef<{t:number[],s:number[]}>({t:[], s:[]})

  React.useEffect(()=>{
    let alive=true
    const proto = location.protocol === 'https:' ? 'wss' : 'ws'
    const ws = new WebSocket(`${proto}://${location.host}/ws/nav`)
    ws.onmessage = (ev)=>{
      try{
        const j = JSON.parse(ev.data)
        if(!alive) return
        setSt(j)
        const t = j.ts || Date.now()
        const s = j.sog || 0
        series.current.t.push(t); series.current.s.push(s)
        if(series.current.t.length>7200){ series.current.t.shift(); series.current.s.shift() }
      }catch(e:any){ setErr(String(e)) }
    }
    ws.onerror = ()=>{ setErr("WS error") }
    return ()=>{ alive=false; try{ws.close()}catch{} }
  }, [])

  React.useEffect(()=>{
    if(!chartRef.current) return
    const c = echarts.init(chartRef.current)
    const ro = new ResizeObserver(()=>c.resize()); ro.observe(chartRef.current)
    const render = ()=>{
      const T = series.current.t.map(x=>new Date(x).toLocaleTimeString())
      c.setOption({
        title:{text:"Velocidad (kn)"},
        tooltip:{trigger:'axis'},
        xAxis:{type:'category', data:T},
        yAxis:{type:'value', name:'kn'},
        series:[{type:'line', data:series.current.s, smooth:true, areaStyle:{}}]
      })
    }
    const id = setInterval(render, 1000)
    return ()=>{clearInterval(id); ro.disconnect(); c.dispose()}
  }, [])

  return <div style={{display:'grid', gap:12}}>
    <div style={{display:'flex', gap:12, flexWrap:'wrap'}}>
      <Info label="Modo"  value={st.mode||'-'}/>
      <Info label="SOG"   value={`${(st.sog||0).toFixed(2)} kn`}/>
      <Info label="COG"   value={`${(st.cog||0).toFixed(0)}°`}/>
      <Info label="Yaw"   value={`${(st.yaw||0).toFixed(0)}°`}/>
      <Info label="Pos"   value={`${st.lat?.toFixed(5)||'-'}, ${st.lon?.toFixed(5)||'-'}`}/>
    </div>
    <div ref={chartRef} style={{height:300}}/>
    {err && <div style={{color:'#e53935'}}>Error: {err}</div>}
  </div>
}

function Info({label, value}:{label:string, value:string}){
  return <div style={{padding:10, border:'1px solid #333', borderRadius:8, minWidth:160}}>
    <div style={{fontSize:12, opacity:0.8}}>{label}</div>
    <div style={{fontSize:24, fontWeight:600}}>{value}</div>
  </div>
}
