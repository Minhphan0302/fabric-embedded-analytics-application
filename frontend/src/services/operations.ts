import type {IDataService,IEnvironmentService} from './contracts';
import type {DemoSecurity} from './security';
import type {SyncRun,Diagnostic,ReportAccess} from './types';
export function comparePermissions(before:readonly ReportAccess[],after:readonly ReportAccess[]){
 const key=(r:ReportAccess)=>`${r.environment}:${r.user_id}:${r.report_id}`;
 const a=new Map(before.map(r=>[key(r),r])),b=new Map(after.map(r=>[key(r),r]));
 let added=0,removed=0,modified=0,unchanged=0;
 for(const [k,r] of b){const old=a.get(k);if(!old)added++;else if(old.permission!==r.permission||old.is_active!==r.is_active)modified++;else unchanged++;}
 for(const k of a.keys())if(!b.has(k))removed++;
 return {added,removed,modified,unchanged};
}
export class OperationsService {
 private running=false; private runs:SyncRun[]=[];private logs:Diagnostic[]=[];
 constructor(private data:IDataService,private env:IEnvironmentService,private security:DemoSecurity){}
 private async authorize(){if(!await this.security.canSync())throw new Error('Administrator access required.');}
 async history(){await this.authorize();return [...this.runs,...await this.data.load('sync_history')].filter(r=>r.environment===this.env.get()).sort((a,b)=>b.started_at.localeCompare(a.started_at));}
 async diagnostics(){await this.authorize();return [...this.logs,...await this.data.load('function_diagnostics')].filter(r=>r.environment===this.env.get()).sort((a,b)=>b.timestamp.localeCompare(a.timestamp));}
 async run(outcome:'Succeeded'|'Failed'|'Timed Out',progress:(s:string)=>void){
 await this.authorize();if(this.running)throw new Error('Synchronization already running.');this.running=true;
 const environment=this.env.get(),id=`DEMO-${crypto.randomUUID()}`,start=new Date();
 try{
 const snapshot=async()=> (await this.data.load('report_access')).filter(r=>r.environment===environment&&r.is_active).map(r=>({...r}));
 progress('Capturing permission snapshot');const before=await snapshot();progress('Running simulated pipeline');await new Promise<void>(resolve=>setTimeout(resolve,1800));await this.authorize();
 const success=outcome==='Succeeded';progress('Reconciling permissions');const after=success?await snapshot():[];const diff=comparePermissions(before,after);const end=new Date();
 const message=success?null:outcome==='Timed Out'?'Simulated monitoring timeout; review required.':'Simulated pipeline failure.';
 const run:SyncRun={sync_id:id,pipeline_run_id:id,environment,triggered_by:'USR001',started_at:start.toISOString(),ended_at:end.toISOString(),duration_seconds:(end.getTime()-start.getTime())/1000,status:outcome,permissions_before:before.length,permissions_after:success?after.length:null,added_count:success?diff.added:0,removed_count:success?diff.removed:0,modified_count:success?diff.modified:0,unchanged_count:success?diff.unchanged:null,error_message:message,requires_review:!success};
 this.runs.unshift(run);this.logs.unshift({diagnostic_id:id,correlation_id:id,sync_id:id,timestamp:end.toISOString(),environment,function_name:'executeSynchronization',user_id:'USR001',level:success?'INFO':'ERROR',status_code:success?200:outcome==='Timed Out'?504:500,duration_ms:end.getTime()-start.getTime(),message:message??'Simulated synchronization completed.'});this.security.invalidate();return run;
 }finally{this.running=false;}
 }
}
