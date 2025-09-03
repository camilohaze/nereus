import { apiFetch } from '../lib/fetch'
import React, { useRef } from 'react'
import { useQuery } from '@tanstack/react-query'
import { listQgisSources, uploadQgisSource, listQgisLayers } from '../lib/api'

export default function QGISManager(){
  const fileRef = useRef<HTMLInputElement>(null)
  const { data: sources, refetch: refSources } = useQuery({ queryKey:['qgis_sources'], queryFn: listQgisSources })
  const { data: layers, refetch: refLayers } = useQuery({ queryKey:['qgis_layers'], queryFn: listQgisLayers })
  const onUpload = async ()=>{
    const f = fileRef.current?.files?.[0]; if(!f) return
    const fd = new FormData(); fd.append('file', f)
    await uploadQgisSource(fd); await refSources(); await refLayers()
  }
  return <div style={{padding:12}}>
    <h3>QGIS Fuentes y Capas</h3>
    <div>
      <input type="file" ref={fileRef} />
      <button onClick={onUpload}>Subir fuente</button>
    </div>
    <h4>Fuentes</h4>
    <pre>{JSON.stringify(sources, null, 2)}</pre>
    <h4>Capas</h4>
    <pre>{JSON.stringify(layers, null, 2)}</pre>
  </div>
}
