import http from 'node:http';
import {spawn} from 'node:child_process';
import {readFile} from 'node:fs/promises';
import {resolve,sep} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
const root=fileURLToPath(new URL('../',import.meta.url));
const three=resolve(root,'node_modules/three');
export async function serve(model,port=0){
    const routes=new Map([['/',resolve(root,'web/index.html')],['/viewer.js',resolve(root,'web/viewer.js')],['/model.glb',resolve(model)]]);
    const server=http.createServer(async(req,res)=>{
        try{
            const url=new URL(req.url,'http://localhost');
            let path=routes.get(url.pathname);
            if(!path && url.pathname.startsWith('/three/') && url.pathname.endsWith('.js')){
                path=resolve(three,decodeURIComponent(url.pathname.slice(7)));
                if(!path.startsWith(three+sep)) throw Error();
            }
            if(!path) throw Error();
            const bytes=await readFile(path);
            res.setHeader('Content-Type',path.endsWith('.html')?'text/html; charset=utf-8':path.endsWith('.js')?'text/javascript':'model/gltf-binary');
            res.end(bytes);
        }catch{res.writeHead(404);res.end();}
    });
    await new Promise((ok,fail)=>{server.once('error',fail);server.listen(port,'127.0.0.1',ok)});
    return {server,url:'http://127.0.0.1:'+server.address().port};
}
if(process.argv[1] && pathToFileURL(resolve(process.argv[1])).href===import.meta.url){
    const model=process.argv.slice(2).find(arg=>arg!=='--open')??resolve(root,'examples/heel-toe/blender/pedals.glb');
    const {url}=await serve(model);
    console.log(url+'  (Ctrl+C to stop)');
    if(process.argv.includes('--open') && process.platform==='win32')spawn('explorer.exe',[url],{windowsHide:true});
}
