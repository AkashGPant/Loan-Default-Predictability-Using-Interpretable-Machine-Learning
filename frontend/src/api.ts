export type Client=Record<string,number>;
export type Field={description:string;unit:string;min:number;max:number;kind:string;allowed?:number[];labels?:Record<string,string>};
export type Schema={fields:Record<string,Field>;features:string[];status_note:string};
export type Example={id:string;client:Client};
export type Provenance={model:string;model_version:string;threshold:number;horizon:string;dataset_sha256:string};
export type Prediction=Provenance & {probability:number;classification:string;warnings:string[];inputs:Client};
export type Contribution={feature:string;label:string;value:number};
export type Explanation=Provenance & {reference:number;probability:number;reconstruction_error:number;tolerance:number;background:string;configuration:string;runtime_s:number;contributions:Contribution[]};
export type Lime=Provenance & {conditions:[string,number][];model_probability:number;surrogate_probability:number;abs_difference:number;local_r2:number;seed:number;num_samples:number;kernel_width:number;runtime_s:number};
export type Models={default_model:string;version:string;research_note:string;models:(Provenance & {default:boolean})[]};
export type Metric={model:string;n:number;defaults:number;prevalence:number;average_precision:number;roc_auc:number;brier:number;at_selected_precision:number;at_selected_recall:number;at_selected_f1:number;at_selected_balanced_accuracy:number;at_selected_threshold:number;at_selected_confusion:{tn:number;fp:number;fn:number;tp:number}};
export type Curves={roc:{fpr:number[];tpr:number[]};pr:{recall:number[];precision:number[]};calibration:{mean_predicted:number[];observed:number[];bin_counts:number[]}};
export type Performance={selected_model:string;policy_val:Metric[];final_test:Metric[];dev_cv:{model:string;cv_ap_mean:number;cv_ap_sd:number;cv_auc_mean:number;cv_brier_mean:number;configs_tried:number}[];curves:Record<string,Record<string,Curves>>;calibration:{decision:string;uncalibrated_val_brier:number;platt_val_brier:number}};
export type Global={meta:{model:string;model_version:string;shap_sample:string;background:string;shap_reconstruction_max_abs_error:number;permutation:string;pdp_rows:string};importance:Contribution[];permutation:{feature:string;ap_drop_mean:number;ap_drop_sd:number}[];pdp:Record<string,{grid:number[];average:number[];ice:number[][]}>};
export type Stability={model:string;model_version:string;cohort:string;protocol:string;top5_jaccard:Record<string,{mean:number;ci95_over_clients:number[];clients:number}>;runtime_s:Record<string,{median:number}>;lime_fidelity:Record<string,{median_abs_model_minus_surrogate:number;median_local_r2:number}>};
export type Methodology={audit:{rows:number;target_counts:Record<string,number>;missing_values:number;duplicate_feature_rows:number;duplicate_feature_groups:number;duplicate_groups_with_conflicting_target:number;target_mapping:string;policy:string;source:{page:string;citation:string;license:string;xls_sha256:string;prepared_utc:string};splits:Record<string,{rows:number;defaults:number;prevalence:number}>};release:{research_note:string;exported_utc:string;selection_rule:string;version:string};documents:Record<string,string>};
export class ApiError extends Error {constructor(message:string,public fields:Record<string,string>={}){super(message)}}
export async function api<T>(path:string,body?:unknown):Promise<T>{
 let r:Response;try{r=await fetch('/api/'+path,{method:body?'POST':'GET',headers:body?{'Content-Type':'application/json'}:undefined,body:body?JSON.stringify(body):undefined})}catch{throw new ApiError('Cannot reach the backend. Start FastAPI on port 8000 and retry.')}
 if(!r.ok){const d=await r.json().catch(()=>({detail:'Backend unavailable. Start FastAPI on port 8000 and retry.'}));if(Array.isArray(d.detail)){const fields:Record<string,string>={};for(const e of d.detail)fields[e.loc?.at(-1)??'request']=e.msg;throw new ApiError('Check the highlighted inputs and analyze again.',fields)}throw new ApiError(typeof d.detail==='string'?d.detail:'Request failed. Please retry.')}return r.json();
}
export const pct=(n:number)=>(n*100).toFixed(1)+'%';
export const num=(n:number)=>n.toLocaleString(undefined,{maximumFractionDigits:3});
export const signed=(n:number)=>(n>=0?'+':'')+(n*100).toFixed(2);
export function download(data:string,name:string,type='application/json'){const url=URL.createObjectURL(new Blob([data],{type})),a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)}
