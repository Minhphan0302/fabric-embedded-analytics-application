import ReportIcon from './ReportIcon';
import fabricLogo from './assets/fabric-logo.png';
import {useEffect,useRef,useState} from 'react';
import {services} from './services/bootstrap';
import type {User,Report} from './services/types';
import type {ReportSession} from './services/security';
import Overview from './Overview';
import WorkOrders from './WorkOrders';
import Assets from './Assets';
import Maintenance from './Maintenance';
import Finance from './Finance';
import Energy from './Energy';
import Suppliers from './Suppliers';
import Experience from './Experience';
import Operations from './Operations';
export default function App(){
 const [accounts,setAccounts]=useState<readonly User[]>([]),[user,setUser]=useState<User|null>(null),[reports,setReports]=useState<readonly Report[]>([]),[session,setSession]=useState<ReportSession|null>(null),[error,setError]=useState(''),[busy,setBusy]=useState(false),[admin,setAdmin]=useState(false);
 const [collapsed,setCollapsed]=useState(false);
 const syncDialog=useRef<HTMLDialogElement>(null);
 const picker=useRef<HTMLDialogElement>(null);
 useEffect(()=>{services.security.accounts().then(setAccounts).catch(e=>setError(String(e)));},[]);
 async function login(id:string){picker.current?.close();setBusy(true);setError('');try{const u=await services.security.signIn(id);const [r,a]=await Promise.all([services.security.reports(),services.security.canSync()]);const first=r[0]?await services.security.open(r[0].report_id):null;setReports(r);setAdmin(a);setSession(first);setUser(u);}catch(e){services.security.signOut();setError(String(e));}finally{setBusy(false);}}
 async function select(id:string){setBusy(true);setError('');setSession(null);try{setSession(await services.security.open(id));}catch(e){setError(String(e));}finally{setBusy(false);}}
 function logout(){services.security.signOut();setUser(null);setSession(null);setReports([]);setAdmin(false);setError('');}

 useEffect(() => {
   if (!session) return;

   let active = true;

   const handleFailure = async (e: unknown) => {
     if (!active) return;

     setSession(null);
     setError(String(e));

     try {
       const [allowed, canSync] = await Promise.all([
         services.security.reports(),
         services.security.canSync()
       ]);

       if (active) {
         setReports(allowed);
         setAdmin(canSync);
       }
     } catch {
       if (active) {
         setReports([]);
         setAdmin(false);
       }
     }
   };

   const renewalTimer = window.setTimeout(() => {
     services.security.renew(session)
       .then(next => {
         if (active) setSession(next);
       })
       .catch(handleFailure);
   }, Math.max(0, session.expiresAt - Date.now() - 30000));

   const expiryTimer = window.setTimeout(() => {
     if (active) {
       setSession(null);
       setError('Report session expired. Please select a report again.');
     }
   }, Math.max(0, session.expiresAt - Date.now()));

   return () => {
     active = false;
     window.clearTimeout(renewalTimer);
     window.clearTimeout(expiryTimer);
   };
 }, [session]);

 if(!user)return <main className="login welcome"><div className="intro"><img className="brandmark fabric-logo" src={fabricLogo} alt="Microsoft Fabric" /><p className="eyebrow">INDEPENDENT ENGINEERING PORTFOLIO</p><h1>Fabric Embedded Business Reports Analytics</h1><p>Property &amp; Facility Intelligence</p><p className="muted">Explore business reports and simulated access control in one analytics workspace.</p><button className="signin" disabled={busy||!accounts.length} onClick={()=>{setError('');picker.current?.showModal();}}>{busy?'Signing in…':'Sign in'}</button>{error&&<p role="alert" className="error">{error}</p>}<p className="demo-disclaimer">Demo only · Synthetic accounts · Not a Microsoft sign-in service</p></div><dialog ref={picker} className="account-picker" aria-labelledby="picker-title"><div className="picker-header"><img className="brandmark fabric-logo" src={fabricLogo} alt="Microsoft Fabric" /><button aria-label="Close account picker" onClick={()=>picker.current?.close()}>×</button></div><h2 id="picker-title">Pick a demo account</h2><p className="muted">Choose an identity to explore the portfolio. No credentials required.</p><div className="accounts">{accounts.map(a=><button disabled={busy} key={a.user_id} onClick={()=>void login(a.user_id)}><span className="avatar">{a.role.slice(0,1)}</span><span><strong>{a.role}</strong><small>{a.email}</small></span><span className="arrow">→</span></button>)}</div><p className="demo-disclaimer">Simulated authentication · No connection to Microsoft Entra ID</p><button onClick={()=>picker.current?.close()}>Cancel</button></dialog></main>;
 return <div className={`portal${collapsed?' collapsed':''}`}><header><img className="brandmark fabric-logo" src={fabricLogo} alt="Microsoft Fabric" /><strong>Fabric Embedded Business Reports Analytics</strong><div className="identity">{admin&&<button className="sync-header-button" onClick={()=>syncDialog.current?.showModal()}>↻ Sync User Access</button>}<span>{user.display_name}<small>{user.role}</small></span><button disabled={busy} onClick={logout}>Sign out</button></div></header><aside><div className="sidebar-heading">{!collapsed&&<p className="nav-label">Reports</p>}<button aria-label={collapsed?'Expand reports sidebar':'Collapse reports sidebar'} aria-expanded={!collapsed} onClick={()=>setCollapsed(v=>!v)}>{collapsed?'›':'‹'}</button></div><nav aria-label="Reports">{reports.map(r=><button disabled={busy} aria-current={session?.report.report_id===r.report_id?'page':undefined} title={r.report_name} aria-label={r.report_name} key={r.report_id} onClick={()=>void select(r.report_id)}><ReportIcon reportId={r.report_id}/>
{!collapsed && <span className="report-nav-text">{r.report_name}</span>}</button>)}</nav></aside><main className="workspace">{error&&<p role="alert" className="error">{error}</p>}{busy?<p role="status">Loading report…</p>:session?<><div className="page-heading"><div><h1>{session.report.report_name}</h1><p className="muted">{session.report.description}</p></div><span className="session">Demo session active</span></div>{session.report.report_id==='RPT001'?<Overview/>:session.report.report_id==='RPT002'?<WorkOrders/>:session.report.report_id==='RPT003'?<Assets/>:session.report.report_id==='RPT004'?<Maintenance/>:session.report.report_id==='RPT005'?<Finance/>:session.report.report_id==='RPT006'?<Energy/>:session.report.report_id==='RPT007'?<Suppliers/>:session.report.report_id==='RPT008'?<Experience/>:<section><h2>Report workspace</h2><p>This report is authorized. Interactive visuals will be implemented in Step 6.</p></section>}</>:<section className="business-chart">
   <h2>{reports.length ? 'Select a report' : 'Access denied'}</h2>
   <p className="muted">
     {reports.length
       ? 'Select an available report from the sidebar to continue.'
       : 'Your account does not have permission to access any reports.'}
   </p>
 </section>}<footer>Independent portfolio demo · Synthetic data · Client-side simulation, not production security.</footer></main>{admin&&<dialog ref={syncDialog} className="sync-dialog" aria-labelledby="sync-title"><Operations onClose={()=>syncDialog.current?.close()}/></dialog>}</div>;
}
