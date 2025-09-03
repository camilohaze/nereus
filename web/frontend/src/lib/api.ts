import { z } from 'zod'

export const API = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

export const TelemetrySummary = z.object({
  soc: z.number(),
  pv_w: z.number().optional(),
  load_w: z.number().optional(),
  alarms: z.array(z.string()).optional()
})
export type TelemetrySummary = z.infer<typeof TelemetrySummary>

export async function getSummary(): Promise<TelemetrySummary> {
  const r = await fetch(`${API}/telem/summary`)
  const j = await r.json()
  return TelemetrySummary.parse(j)
}

export async function setPlannerWeights(w:{time_cost:number;energy_cost:number;risk_cost:number;wave_cost:number}){
  await fetch(`${API}/control/planner/weights`, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(w)})
}

export async function testManeuver(cmd:{yaw_rate:number;seconds:number;speed:number}){
  await fetch(`${API}/control/test-maneuver`, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(cmd)})
}

export async function exportRoute(geojson:any, fmt:'gpx'|'geojson'){
  const r = await fetch(`${API}/export/route?fmt=${fmt}`, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(geojson)})
  return r
}

// QGIS sources/layers
export async function listQgisSources(){ const r = await fetch(`${API}/qgis/sources`); return r.json() }
export async function uploadQgisSource(fd:FormData){ const r = await fetch(`${API}/qgis/sources`, {method:'POST', body: fd}); return r.json() }
export async function listQgisLayers(){ const r = await fetch(`${API}/qgis/layers`); return r.json() }

// Assets checklist
export async function getAssetsChecklist(){ const r = await fetch(`${API}/assets/checklist`); return r.json() }
