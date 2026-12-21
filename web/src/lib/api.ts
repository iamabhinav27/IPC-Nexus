export const connectionHelp="Cannot reach the IPC Nexus Python server. Keep run-web.bat open and use the localhost URL printed there (not index.html or Live Server).";
export async function api<T=any>(path:string,body?:object,signal?:AbortSignal):Promise<T>{
 let response:Response;
 try{response=await fetch("/api/"+path,{...(body===undefined?{cache:"no-store" as const}:{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)}),signal});}
 catch(e){if(signal?.aborted)throw e;throw new Error(connectionHelp);}
 let data:any;
 try{data=await response.json()}catch{throw new Error(connectionHelp);}
 if(!response.ok)throw new Error(typeof data.detail==="string"?data.detail:JSON.stringify(data.detail||data));
 return data as T;
}
