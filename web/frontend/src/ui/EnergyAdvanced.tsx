import React from 'react'
import * as echarts from 'echarts'
import { useEffect, useRef } from 'react'
import { apiFetch } from '../lib/fetch'

export default function EnergyAdvanced(){
  const ref = useRef<HTMLDivElement>(null)
  useEffect(()=>{
    let chart: echarts.ECharts | null = null
    async function run(){
      const r = await apiFetch((import.meta as any).env.VITE_API_BASE + '/energy/timeseries')
      const data = r.ok ? await r.json() : { t:[], pv:[], load:[], soc:[] }
      const el = ref.current!; chart = echarts.init(el)
      chart.setOption({
        title:{ text:'Energía 24–48h' },
        tooltip:{ trigger:'axis' },
        legend:{ data:['PV W','Load W','SoC %'] },
        xAxis:{ type:'category', data:data.t },
        yAxis:[{ type:'value', name:'W' }, { type:'value', name:'SoC %', min:0, max:100 }],
        series:[
          { name:'PV W', type:'line', data:data.pv },
          { name:'Load W', type:'line', data:data.load },
          { name:'SoC %', type:'line', yAxisIndex:1, data:data.soc }
        ]
      })
    }
    run()
    return ()=>{ chart && chart.dispose() }
  },[])
  return <div style={{padding:12}}>
    <h3>Panel de Energía</h3>
    <div ref={ref} style={{height:320}}/>
  </div>
}
