import { apiFetch } from '../lib/fetch'
import React, { useEffect, useRef, useState } from 'react'
const API = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

export default function VisionPanel(){
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const [imgUrl,setImgUrl] = useState<string | null>(null)
  const [dets,setDets] = useState<any[]>([])

  useEffect(()=>{
    const iv1 = setInterval(async ()=>{
      const r = await apiFetch(`${API}/vision/frame.jpg`)
      if(r.ok){ setImgUrl(URL.createObjectURL(await r.blob())) }
    }, 800)
    const iv2 = setInterval(async ()=>{
      const r = await apiFetch(`${API}/vision/detections`)
      if(r.ok){ setDets(await r.json()) }
    }, 1000)
    return ()=>{ clearInterval(iv1); clearInterval(iv2) }
  },[])

  useEffect(()=>{
    if(!imgUrl || !canvasRef.current) return
    const img = new Image()
    img.onload = ()=>{
      const c = canvasRef.current!
      c.width = img.width; c.height = img.height
      const ctx = c.getContext('2d')!
      ctx.drawImage(img, 0, 0)
      // overlays
      dets.forEach(d=>{
        const {x,y,w,h,label,score} = d
        ctx.strokeStyle = 'lime'; ctx.lineWidth = 2; ctx.strokeRect(x,y,w,h)
        ctx.fillStyle = 'rgba(0,0,0,0.5)'; ctx.fillRect(x, y-18, ctx.measureText(label||'obj').width+60, 18)
        ctx.fillStyle = '#fff'; ctx.fillText(`${label||'obj'} ${(score??0).toFixed(2)}`, x+4, y-6)
      })
    }
    img.src = imgUrl
  },[imgUrl, dets])

  return <div style={{padding:8}}>
    <h3>Visión</h3>
    <canvas ref={canvasRef} style={{width:'100%', maxHeight:260, border:'1px solid #333'}}/>
  </div>
}
