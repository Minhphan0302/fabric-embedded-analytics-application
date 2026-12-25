import type { WorkOrder } from './types';
export function workOrderKPIs(rows:readonly WorkOrder[]) {
 const completed=rows.filter(r=>r.status==='Completed');
 const within=completed.filter(r=>r.within_sla===true).length;
 const ratio=(a:number,b:number)=>b?a/b:0;
 return { total:rows.length, completed:completed.length, open:rows.filter(r=>r.status==='Open'||r.status==='In Progress').length, completionRate:ratio(completed.length,rows.length), slaRate:ratio(within,completed.length), averageLeadTime:ratio(completed.reduce((s,r)=>s+(r.lead_time_hours??0),0),completed.length), cost:rows.reduce((s,r)=>s+r.actual_cost,0) };
}
