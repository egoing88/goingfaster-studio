import {spawn} from 'node:child_process';
import {createInterface} from 'node:readline';

export async function connect(cli,args) {
    const child=spawn(cli,args,{windowsHide:true,stdio:['pipe','pipe','inherit']});
    const pending=new Map();
    let lastId=0;
    const lines=createInterface({input:child.stdout});
    const stop=error=>{
        for(const task of pending.values()) task.reject(error);
        pending.clear();
    };
    child.on('error',stop);
    child.on('exit',code=>stop(new Error('FilmCraft MCP exited '+code)));
    child.stdin.on('error',stop);
    lines.on('line',line=>{
        const response=JSON.parse(line);
        if(!pending.has(response.id)) return;
        const task=pending.get(response.id);
        pending.delete(response.id);
        if(response.error) task.reject(new Error(JSON.stringify(response.error)));
        else task.resolve(response.result);
    });
    const send=msg=>child.stdin.write(JSON.stringify({jsonrpc:'2.0',...msg})+'\n');
    const request=(method,params,timeout=45000)=>new Promise((resolve,reject)=>{
        const id=++lastId;
        const timer=setTimeout(()=>{pending.delete(id);reject(new Error(method+' timed out'));},timeout);
        pending.set(id,{resolve:value=>{clearTimeout(timer);resolve(value);},reject:error=>{clearTimeout(timer);reject(error);}});
        send({id,method,params});
    });
    await request('initialize',{protocolVersion:'2025-03-26',capabilities:{},clientInfo:{name:'goingfaster-subtitle',version:'1'}});
    send({method:'notifications/initialized'});
    async function call(name,args={},timeout) {
        const result=await request('tools/call',{name,arguments:args},timeout);
        if(result.isError) throw new Error(name+': '+JSON.stringify(result.content));
        if(result.structuredContent!==undefined) return result.structuredContent;
        if(result.content[0]?.type==='text') {
            try {return JSON.parse(result.content[0].text);} catch {}
        }
        return result.content;
    }
    return {call,run:(id,params={})=>call('command_run',{id,params}),close:()=>child.stdin.end()};
}
