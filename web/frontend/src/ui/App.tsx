import React from 'react'
import MapView from './MapView'
import PMTilesManager, { PrefetchList } from './PMTilesManager'
import GeofenceEditor from './GeofenceEditor'
import EnergyPanel from './EnergyPanel'
import NavPanel from './NavPanel'
import CommsPanel from './CommsPanel'
import MissionEditor from './MissionEditor'
import CacheManager from './CacheManager'

export default function App(){
  const [tab,setTab] = React.useState<'map'|'pmtiles'|'prefetch'|'geofence'|'energy'|'nav'|'comms'|'mission'|'cache'>('map')
  return <div style={{display:'flex', height:'100vh'}}>
    <div style={{width:240,padding:10,borderRight:'1px solid #444'}}>
      <h3>Nereus UI</h3>
      <button onClick={()=>setTab('map')}>Mapa</button><br/>
      <button onClick={()=>setTab('pmtiles')}>Capas Offline</button><br/>
      <button onClick={()=>setTab('prefetch')}>Prefetch</button><br/>
      <button onClick={()=>setTab('geofence')}>Geocercas</button><br/>
      <button onClick={()=>setTab('energy')}>Energía</button><br/>
      <button onClick={()=>setTab('nav')}>Navegación</button><br/>
      <button onClick={()=>setTab('comms')}>Comunicaciones</button><br/>
      <button onClick={()=>setTab('mission')}>Misiones (offline)</button><br/>
      <button onClick={()=>setTab('cache')}>Cache</button><br/>
    </div>
    <div style={{flex:1}}>
      {tab==='map' && <MapView/>}
      {tab==='pmtiles' && <PMTilesManager/>}
      {tab==='prefetch' && <PrefetchList/>}
      {tab==='geofence' && <GeofenceEditor/>}
      {tab==='energy' && <EnergyPanel/>}
      {tab==='nav' && <NavPanel/>}
      {tab==='comms' && <CommsPanel/>}
      {tab==='mission' && <MissionEditor/>}
      {tab==='cache' && <CacheManager/>}
    </div>
  </div>
}
