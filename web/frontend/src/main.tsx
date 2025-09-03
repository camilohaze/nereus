import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './ui/App'
const root = document.getElementById('root')!
ReactDOM.createRoot(root).render(<React.StrictMode><App/></React.StrictMode>)
if('serviceWorker' in navigator){ const wb = new Workbox('/src/sw.ts'); wb.register() }
