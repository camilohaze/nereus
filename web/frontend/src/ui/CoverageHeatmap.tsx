import React, { useEffect, useRef } from 'react'
import maplibregl from 'maplibre-gl'
import 'maplibre-gl/dist/maplibre-gl.css'
import { apiFetch } from '../lib/fetch'
const API = (import.meta as any).env.VITE_API_BASE || 'http://localhost:8000'

export default function CoverageHeatmap(){
  const ref = useRef<HTMLDivElement>(null)
  useEffect(()=>{
    const map = new maplibregl.Map({ container: ref.current!, style:'https://demotiles.maplibre.org/style.json', center:[-75.58,6.24], zoom:5 })
    ;(ref.current as any)._map = map
    map.on('load', async ()=>{
      const r = await apiFetch(`${API}/comms/coverage/grid?res=0.2`)
      const j = r.ok ? await r.json() : {type:'FeatureCollection',features:[]}
      map.addSource('cov',{type:'geojson',data:j} as any)
      map.addLayer({id:'cov',type:'heatmap',source:'cov',paint:{'heatmap-weight':['get','score'],'heatmap-intensity':1.0,'heatmap-radius':20}})
    })
    return ()=>{ map.remove() }
  },[])
  return <div style={{padding:12}}>
    <h3>Heatmap de Cobertura</h3>
    <div ref={ref} style={{height:360}}/>
  </div>
}
