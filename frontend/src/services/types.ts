export type Environment = 'DEV' | 'UAT' | 'PROD';
export const environments: readonly Environment[] = ['DEV','UAT','PROD'];
export interface Property { property_id:string; property_name:string; region_id:string; property_type:string; floor_area_sqm:number }
export interface WorkOrder { work_order_id:string; property_id:string; asset_id:string; category_id:string; vendor_id:string; date_key:number; created_at:string; completed_at:string|null; priority:string; status:'Completed'|'Open'|'In Progress'|'Cancelled'; sla_target_hours:number; lead_time_hours:number|null; within_sla:boolean|null; actual_cost:number }
export interface Report { report_id:string; report_name:string; slug:string; category:string; description:string; display_order:number; is_active:boolean; provider:string }
export interface User { user_id:string; display_name:string; email:string; role:string; is_authorized:boolean; is_active:boolean }
export interface ReportAccess { access_id:string; user_id:string; report_id:string; environment:Environment; permission:string; is_active:boolean }
export interface SyncAdmin { sync_admin_id:string; user_id:string; environment:Environment; can_trigger_sync:boolean; can_view_history:boolean; is_active:boolean }
export interface SyncRun { sync_id:string; pipeline_run_id:string; environment:Environment; triggered_by:string; started_at:string; ended_at:string; duration_seconds:number; status:string; permissions_before:number; permissions_after:number|null; added_count:number; removed_count:number; modified_count:number; unchanged_count:number|null; error_message:string|null; requires_review:boolean }
export interface Diagnostic { diagnostic_id:string; correlation_id:string; sync_id:string|null; timestamp:string; environment:Environment; function_name:string; user_id:string; level:'INFO'|'WARN'|'ERROR'; status_code:number; duration_ms:number; message:string }
export interface DatasetMap {
 dim_region:{region_id:string;region_name:string}; dim_property:Property;
 dim_asset:{asset_id:string;asset_name:string;property_id:string;asset_type:string;installation_year:number;condition:string};
 dim_category:{category_id:string;category_name:string}; dim_vendor:{vendor_id:string;vendor_name:string;specialization:string;contract_status:string};
 dim_date:{date_key:number;date:string;year:number;month:number;month_name:string;year_month:string;quarter:number;day_of_week:string;is_weekend:boolean};
 fact_work_order:WorkOrder;
 fact_maintenance:{maintenance_id:string;asset_id:string;property_id:string;date_key:number;scheduled_date:string;completed_date:string|null;maintenance_type:string;status:string;on_time:boolean|null;estimated_cost:number;actual_cost:number};
 fact_finance:{finance_id:string;property_id:string;date_key:number;year_month:string;budget:number;actual_cost:number;work_order_cost:number;maintenance_cost:number;utilities_cost:number;staffing_cost:number;other_cost:number;budget_variance:number;currency:string};
 fact_energy:{energy_id:string;property_id:string;date_key:number;electricity_kwh:number;water_m3:number;electricity_cost:number;water_cost:number;emission_factor_kg_per_kwh:number;carbon_emissions_kg:number;energy_intensity_kwh_sqm:number};
 fact_service_quality:{feedback_id:string;work_order_id:string;property_id:string;vendor_id:string;date_key:number;rating:number;satisfied:boolean;complaint:boolean;feedback_category:string};
 authorized_users:User; reports:Report; report_access:ReportAccess; sync_admins:SyncAdmin; sync_history:SyncRun; function_diagnostics:Diagnostic;
}
export type DatasetName = keyof DatasetMap;
