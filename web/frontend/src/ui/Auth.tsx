import React from 'react'

export default function Auth(){
  const [token,setToken] = React.useState(localStorage.getItem('token')||'')
  const save = ()=>{
    localStorage.setItem('token', token)
    alert('Token guardado. Se enviará en Authorization: Bearer ...')
  }
  return <div style={{padding:12}}>
    <h3>Autenticación</h3>
    <input value={token} onChange={e=>setToken(e.target.value)} placeholder="Bearer token" style={{width:'60%'}}/>
    <button onClick={save} style={{marginLeft:8}}>Guardar</button>
  </div>
}
