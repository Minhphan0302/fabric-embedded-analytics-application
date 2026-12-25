import type { IDataService } from './contracts';
import type { Report, DatasetMap, DatasetName } from './types';
const urls = import.meta.glob<string>('../../../data/synthetic/*.json', { eager:true, query:'?url&no-inline', import:'default' });
export class SyntheticDataService implements IDataService {
 private cache = new Map<DatasetName, Promise<readonly unknown[]>>();
 async load<K extends DatasetName>(name:K):Promise<readonly DatasetMap[K][]> {
  let pending = this.cache.get(name);
  if (!pending) {
   const url = urls[`../../../data/synthetic/${name}.json`];
   if (!url) throw new Error(`Missing dataset: ${name}`);
   pending = fetch(url).then(async response => {
    if (!response.ok) throw new Error(`${name}: HTTP ${response.status}`);
    const rows:unknown = await response.json();
    if (!Array.isArray(rows)) throw new Error(`Invalid dataset: ${name}`);
    if (name === 'reports') {
     const names: Record<string,string> = {RPT001:'Portfolio Overview',RPT002:'Work Order Intelligence',RPT003:'Asset Health & Reliability',RPT004:'Maintenance Planning',RPT005:'Financial & Cost Control',RPT006:'Energy & Carbon Insights',RPT007:'Supplier Performance',RPT008:'Service Experience'};
     return (rows as Report[]).map(report => ({...report,report_name:names[report.report_id] ?? report.report_name}));
    }
    return rows;
   });
   this.cache.set(name,pending);
   const request = pending;
   void request.catch(() => { if(this.cache.get(name)===request) this.cache.delete(name); });
  }
  return pending as Promise<readonly DatasetMap[K][]>;
 }
 clear(){this.cache.clear();}
}
