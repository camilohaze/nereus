import { onCLS, onFCP, onLCP } from 'web-vitals'
export function reportWebVitals(cb:(n:string, v:number)=>void){
  onCLS(m=>cb('CLS', m.value))
  onFCP(m=>cb('FCP', m.value))
  onLCP(m=>cb('LCP', m.value))
}
