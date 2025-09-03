import { apiFetch } from '../lib/fetch'
import React from 'react'
import { useQuery } from '@tanstack/react-query'
import { getAssetsChecklist } from '../lib/api'

export default function AssetsPanel(){
  const { data } = useQuery({ queryKey:['assets'], queryFn: getAssetsChecklist, refetchInterval: 5000 })
  const items = data?.items || []
  return <div style={{padding:12}}>
    <h3>Assets requeridos</h3>
    <ul>
      {items.map((it:any,idx:number)=>(
        <li key={idx}>
          <strong>{it.name}</strong> — {it.status ? 'OK' : 'FALTA'} {it.details ? `(${it.details})` : ''}
        </li>
      ))}
    </ul>
  </div>
}
