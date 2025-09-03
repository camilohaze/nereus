import React, { useEffect, useState } from 'react'

export default function SpeedPolicyPanel(){
  const [p, setP] = useState<any>({})
  useEffect(()=>{ fetch('/api/v1/policy/speed').then(r=>r.json()).then(setP) },[])
  return (<div style={{padding:16}}>
    <h3>Política de Velocidad</h3>
    <pre>{JSON.stringify(p,null,2)}</pre>
    <button onClick={()=>{
      fetch('/api/v1/policy/speed',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(p)})
    }}>Guardar</button>
  </div>)
}
