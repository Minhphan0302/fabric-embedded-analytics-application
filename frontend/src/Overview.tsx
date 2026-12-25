import { useEffect, useState } from 'react';
import { services } from './services/bootstrap';
import { workOrderKPIs } from './services/analytics';
import { type WorkOrder, type Property, type Report } from './services/types';
export default function Overview(){
 const [data,setData]=useState<{orders:readonly WorkOrder[];properties:readonly Property[];reports:readonly Report[]}|null>(null);
 const [error,setError]=useState(''); const [property,setProperty]=useState('');
 useEffect(()=>{let active=true; Promise.all([services.data.load('fact_work_order'),services.data.load('dim_property'),services.data.load('reports')]).then(([orders,properties,reports])=>{if(active)setData({orders,properties,reports});}).catch((e:unknown)=>{if(active)setError(String(e));});return()=>{active=false;};},[]);
 const k=data?workOrderKPIs(data.orders.filter(r=>!property||r.property_id===property)):null;
 const pct=(n:number)=>`${(n*100).toFixed(2)}%`;
 return <section className="overview"><h2>Work order summary</h2><p className="muted">Work order performance · Data integration preview</p>{error?<p role="alert">{error}</p>:!data||!k?<p>Loading synthetic data…</p>:<><p>Data loaded: {data.orders.length.toLocaleString()} work orders · {data.properties.length} properties · {data.reports.length} reports</p><label>Property <select value={property} onChange={e=>setProperty(e.target.value)}><option value="">All properties</option>{data.properties.map(p=><option key={p.property_id} value={p.property_id}>{p.property_name}</option>)}</select></label><dl>{Object.entries({'Total work orders':k.total.toLocaleString(),'Completed':k.completed.toLocaleString(),'Open / In progress':k.open.toLocaleString(),'Completion rate':pct(k.completionRate),'SLA compliance':pct(k.slaRate),'Average lead time':`${k.averageLeadTime.toFixed(2)} hours`,'Total cost':k.cost.toLocaleString('en-US',{style:'currency',currency:'USD'})}).map(([label,value])=><div key={label}><dt>{label}</dt><dd>{value}</dd></div>)}</dl></>}</section>;
}
