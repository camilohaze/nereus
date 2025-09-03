import React, { useEffect, useRef } from 'react'
import maplibregl from 'maplibre-gl'
import 'maplibre-gl/dist/maplibre-gl.css'
import * as pmtiles from 'pmtiles'

export default function MapView(){
  const ref = useRef<HTMLDivElement>(null)
  useEffect(()=>{
    const proto = new pmtiles.Protocol(); (maplibregl as any).addProtocol('pmtiles', proto.tile)
    const map = new maplibregl.Map({ container: ref.current!, style:'https://demotiles.maplibre.org/style.json', center:[-75.58,6.24], zoom:5 })
    map.addControl(new maplibregl.NavigationControl())

    map.on('load', ()=>{
      // PMTiles sources from localStorage
      try{
        const srcs = JSON.parse(localStorage.getItem('pmtiles_sources')||'[]')
        srcs.forEach((s:any, idx:number)=>{
          const id = `pm_${idx}`
          const url = s.url.startsWith('pmtiles://') ? s.url : `pmtiles://${s.url}`
          map.addSource(id, { type:'vector', url } as any)
          map.addLayer({ id:`pm_${idx}_layer`, type:'line', source:id, 'source-layer':'transportation', paint:{'line-color':'#9e9e9e','line-width':1} })
        })
      }catch{}
      // GeoTIFF overlays (image sources)
      try{
        const tifs = JSON.parse(localStorage.getItem('geotiff_sources')||'[]')
        tifs.forEach((t:any, idx:number)=>{
          const id = `tif_${idx}`
          const [minLon,minLat,maxLon,maxLat] = t.bounds || [-80,-10,-60,10]
          map.addSource(id, { type:'image', url:t.url, coordinates:[[minLon,maxLat],[maxLon,maxLat],[maxLon,minLat],[minLon,minLat]] } as any)
          map.addLayer({ id:`${id}_layer`, type:'raster', source:id })
        })
      }catch{}
    })
    return ()=>{ map.remove() }
  },[])
  return <div style={{height:'100%'}} ref={ref}/>
}
