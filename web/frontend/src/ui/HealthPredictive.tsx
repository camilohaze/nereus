import React, { useEffect, useRef } from 'react'
import * as echarts from 'echarts'
import { apiFetch } from '../lib/fetch'
const API = (import.meta as any).env.VITE_API_BASE || 'http://localhost:8000'

export default function HealthPredictive(){
  const ref = useRef<HTMLDivElement>(null)
  useEffect(()=>{
    let chart: echarts.ECharts | null = null
    async function run(){
      const r = await apiFetch(`${API}/health/fft`)
      const j = r.ok ? await r.json() : { f:[], mag:[] }
      chart = echarts.init(ref.current!)
      chart.setOption({
        title:{ text:'Vibración (FFT)' },
        tooltip:{ trigger:'axis' },
        xAxis:{ type:'category', data:j.f },
        yAxis:{ type:'value', name:'mag' },
        series:[{ type:'line', data:j.mag }]
      })
    }
    run()
    return ()=>{ chart && chart.dispose() }
  },[])
  return <div style={{padding:12}}>
    <h3>Salud predictiva</h3>
    <div ref={ref} style={{height:260}}/>
  </div>
}
