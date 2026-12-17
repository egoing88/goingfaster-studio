import {spawnSync} from 'node:child_process';
import {existsSync,readFileSync,mkdirSync,writeFileSync,cpSync} from 'node:fs';
import {resolve,join,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import {assemble} from './episode.mjs';
const root=fileURLToPath(new URL('../',import.meta.url));
const [command,...args]=process.argv.slice(2);
const local=process.env.LOCALAPPDATA??'';
const options=[process.env.FILMCRAFT_CLI,join(root,'.tools/filmcraft/filmcraft-cli.exe'),join(local,'Programs/ArtCraft/FilmCraft/filmcraft-cli.exe'),join(process.env.ProgramFiles??'','ArtCraft/FilmCraft/filmcraft-cli.exe'),'filmcraft-cli'];
const cli=options.filter(Boolean).find(p=>existsSync(p))??'filmcraft-cli';
function fresh(p){if(!p || existsSync(p))throw Error('Choose a new output directory');mkdirSync(dirname(resolve(p)),{recursive:true});mkdirSync(p);}
async function main(){
    if(command==='doctor'){
        for(const [exe,flag] of [['node','--version'],[cli,'--version'],['blender','--version'],['ffmpeg','-version'],['ffprobe','-version']]){
            const r=spawnSync(exe,[flag],{encoding:'utf8',windowsHide:true});
            console.log((r.status===0?r.stdout.split(/\r?\n/)[0]:'missing · '+exe));
        }
    }else if(command==='new'){
        const [folder,topic,format='원리 설명']=args;
        if(!topic)throw Error('new OUTPUT "주제" ["시승기|비교|원리 설명"]');
        const angles={'시승기':['기대와 첫인상','같은 조건에서 주행','현장음과 체감','누구에게 맞는가'],'비교':['비교 질문','조건 통일','두 관찰의 차이','선택 기준'],'원리 설명':['시청자 질문','두 부품의 관계','움직임과 체감','한 문장 정리']};
        const beats=Object.hasOwn(angles,format)?angles[format]:null;
        if(!beats)throw Error('Unknown episode format');
        fresh(folder);
        const rows=beats.map((beat,i)=>'| '+(i+1)+' | '+beat+' |  |  |  |').join('\n');
        writeFileSync(join(folder,'plan.md'),'# '+topic+'\n\n형식 · '+format+'\n\n대상 시청자와 한 가지 질문\n\n확인할 출처·실측 조건\n\n| 컷 | 역할 | 내레이션 | 촬영·현장음 또는 3D 화면 | 근거·사용 권리 |\n|---|---|---|---|---|\n'+rows+'\n');
        const manifest={title:topic,width:3840,height:2160,fps:{num:60,den:1},frames:1800,tracks:[{type:'video',name:'본편',clips:[{color:'#101820',at:0,frames:1800}]},{type:'text',name:'제목',clips:[{text:topic,at:0,frames:1800}]}]};
        writeFileSync(join(folder,'episode.json'),JSON.stringify(manifest,null,2));
        console.log(resolve(folder));
    }else if(command==='demo'||command==='gears'){
        const episode=command==='demo'?'heel-toe':'rev-match';
        const sample=join(root,'examples',episode);
        const folder=args[0]??join('work',episode);
        fresh(folder);
        cpSync(sample,folder,{recursive:true});
        if(command==='demo'){
            const copy=join(folder,'my-edit.fcproj');
            cpSync(join(folder,'starter.fcproj'),copy);
            console.log(resolve(copy));
        }else{
            await assemble(cli,join(folder,'episode.json'),'my-edit.fcproj');
        }
    }else if(command==='assemble'){
        if(!args[0])throw Error('assemble episode.json [new.fcproj]');
        await assemble(cli,args[0],args[1]??'edit.fcproj');
    }else if(command==='probe'){
        if(!args[0])throw Error('probe MEDIA');
        const r=spawnSync('ffprobe',['-v','error','-show_format','-show_streams','-of','json',resolve(args[0])],{stdio:'inherit'});
        if(r.status!==0)throw Error('FFprobe failed');
    }else{
        console.log('Commands: doctor | demo [NEW_DIR] | gears [NEW_DIR] | new NEW_DIR TOPIC [FORMAT] | assemble MANIFEST [NEW.fcproj] | probe MEDIA');
        if(command)process.exitCode=1;
    }
}
main().catch(e=>{console.error(e.message);process.exitCode=1;});

