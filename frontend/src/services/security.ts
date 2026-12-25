import type { IDataService,IEnvironmentService } from './contracts';
import type { User,Report,Environment } from './types';
export interface ReportSession { report:Report; userId:string; environment:Environment; expiresAt:number }
export class DemoSecurity {
 private user:User|null=null;
 private cache=new Map<string,{expires:number;reports:readonly Report[]}>();
 constructor(private data:IDataService,private env:IEnvironmentService){}
 getCurrentUser(): Readonly<User> | null {
   return this.user;
 }
 accounts(){return this.data.load('authorized_users');}
 async signIn(id:string){this.signOut();const user=(await this.accounts()).find(u=>u.user_id===id&&u.is_active&&u.is_authorized);if(!user)throw new Error('This demo account does not have application access.');this.user=user;return user;}
 signOut(){this.user=null;this.cache.clear();}
 invalidate(){this.cache.clear();}
 async reports(){const user=this.user;if(!user)throw new Error('Sign in required.');const environment=this.env.get();const key=`${user.user_id}:${environment}`;const cached=this.cache.get(key);if(cached&&cached.expires>Date.now())return cached.reports;const [reports,access]=await Promise.all([this.data.load('reports'),this.data.load('report_access')]);if(this.user!==user||this.env.get()!==environment)throw new Error('Session changed.');const ids=new Set(access.filter(a=>a.user_id===user.user_id&&a.environment===environment&&a.is_active&&a.permission==='View').map(a=>a.report_id));const allowed=reports.filter(r=>r.is_active&&ids.has(r.report_id)).sort((a,b)=>a.display_order-b.display_order);this.cache.set(key,{expires:Date.now()+60000,reports:allowed});return allowed;}
 async open(id:string):Promise<ReportSession>{const user=this.user;const environment=this.env.get();const report=(await this.reports()).find(r=>r.report_id===id);if(!user||this.user!==user||!report||this.env.get()!==environment)throw new Error('Report access denied.');return {report,userId:user.user_id,environment,expiresAt:Date.now()+300000};}
 async renew(session:ReportSession){if(this.user?.user_id!==session.userId||this.env.get()!==session.environment)throw new Error('Session changed.');this.invalidate();return this.open(session.report.report_id);}
 async canSync(){const user=this.user;const environment=this.env.get();if(!user)return false;const admins=await this.data.load('sync_admins');return this.user===user&&this.env.get()===environment&&admins.some(a=>a.user_id===user.user_id&&a.environment===environment&&a.is_active&&a.can_trigger_sync);}
}
