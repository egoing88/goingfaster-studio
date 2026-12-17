import {existsSync,readFileSync,writeFileSync,copyFileSync,constants,mkdtempSync,rmSync} from 'node:fs';
import {resolve,dirname,join,relative,isAbsolute} from 'node:path';
import {connect} from './filmcraft-mcp.mjs';
import assert from 'node:assert/strict';

function readSrt(file,fps){
    const stamp=value=>{
        const m=/^(\d+):(\d{2}):(\d{2})[,.](\d{3})$/.exec(value);
        if(!m)throw Error('Invalid SRT timestamp: '+value);
        return Math.round((3600*Number(m[1])+60*Number(m[2])+Number(m[3])+Number(m[4])/1000)*fps);
    };
    return readFileSync(file,'utf8').replace(/^\uFEFF/,'').trim().split(/\r?\n\s*\r?\n/).map(block=>{
        const [number,times,...lines]=block.split(/\r?\n/);
        if(!/^\d+$/.test(number)||!lines.length)throw Error('Invalid SRT cue: '+number);
        const [start,end]=times.split(' --> ').map(stamp);
        return {at:start,frames:end-start,text:lines.join('\n')};
    });
}
function checkClips(clips,total){
    let end=0;
    for(const c of clips){
        assert(Number.isInteger(c.at)&&c.at>=end && Number.isInteger(c.frames)&&c.frames>0 && c.at+c.frames<=total,'Clip overlaps or exceeds episode duration');
        end=c.at+c.frames;
    }
}

export async function assemble(cli,manifest,filename){
    const dir=dirname(resolve(manifest));
    const target=resolve(dir,filename);
    if(dirname(target)!==dir || !target.endsWith('.fcproj') || existsSync(target))throw Error('Use a new .fcproj filename next to episode.json');
    const spec=JSON.parse(readFileSync(manifest,'utf8').replace(/^\uFEFF/,''));
    const fps=spec.fps.num/spec.fps.den;
    assert(Number.isFinite(fps)&&fps>0 && Number.isSafeInteger(spec.frames)&&spec.frames>0);
    const tracks=[...spec.tracks];
    if(spec.captions)tracks.push({type:'subtitles',name:'한국어 자막',clips:readSrt(resolve(dir,spec.captions),fps)});
    for(const track of tracks){
        assert(['video','audio','text','subtitles'].includes(track.type));
        checkClips(track.clips,spec.frames);
        for(const c of track.clips){
            if(c.file && !existsSync(resolve(dir,c.file)))throw Error('Missing media: '+c.file);
            if(c.sourceFrame!==undefined)assert(Number.isInteger(c.sourceFrame)&&c.sourceFrame>=0);
        }
    }
    const totalVideo=tracks.filter(t=>t.type!=='audio').length;
    const totalAudio=tracks.length-totalVideo;
    // Save next to the intended file, so FilmCraft computes portable relative paths.
    const temp=mkdtempSync(join(dir,'.assemble-'));
    const staged=join(temp,'draft.fcproj');
    try{
        const c=await connect(cli,['mcp']);
        try{
            await c.run('file.newSequence',{name:spec.title,width:spec.width,height:spec.height,fps,video:Math.max(1,totalVideo),audio:Math.max(1,totalAudio)});
            const items=new Map();
            let v=0,a=0;
            for(const track of tracks){
                const audio=track.type==='audio';
                const lane=audio?'A'+(++a):'V'+(++v);
                await c.run('timeline.setTrack',{track:lane,name:track.name});
                for(const clip of track.clips){
                    if(track.type==='text'||track.type==='subtitles'){
                        const sub=track.type==='subtitles';
                        const size=clip.size??Math.round(spec.height*.059);
                        const g=await c.run('graphics.newText',{text:clip.text,position:clip.position??[spec.width/2,spec.height*.947],font:'Malgun Gothic',fontStyle:'Bold',size,track:v-1,newClip:true,time:Math.round(clip.at*254016000000/fps),seconds:clip.frames/fps});
                        await c.run('graphics.set',{clip:g.clip,layer:g.layer,props:{align:sub?'center':'left',fill_color:'#ffffff',shadow:true,shadow_color:'#000000',shadow_distance:Math.round(size*.09),shadow_blur:Math.round(size*.07)}});
                    }else{
                        let item;
                        if(clip.color){
                            item=(await c.run('file.newColorMatte',{color:clip.color,seconds:clip.frames/fps})).item;
                        }else{
                            const path=resolve(dir,clip.file);
                            if(!items.has(path)){
                                const imported=await c.run('file.import',{paths:[path]});
                                assert.deepEqual(imported.errors,[]);
                                items.set(path,imported.items[0]);
                            }
                            item=items.get(path);
                        }
                        await c.run('timeline.place',{item,track:lane,frame:clip.at,duration:{frame:clip.frames},sourceIn:{frame:clip.sourceFrame??0},video:!audio,audio,insert:false});
                    }
                }
            }
            const seq=await c.call('sequence_inspect');
            assert.equal(seq.durationFrames,spec.frames);
            assert.equal(seq.settings.frame_rate.num/seq.settings.frame_rate.den,fps,'FilmCraft sequence rate differs from requested rate');
            await c.run('file.saveAs',{path:staged});
        }finally{c.close();}
        const doc=JSON.parse(readFileSync(staged,'utf8'));
        // Rebase the paths from the temporary folder. Remove workstation-specific fallback paths.
        for(const item of Object.values(doc.project.items)){
            const file=item.kind?.Media?.media?.File;
            if(file){const rel=relative(dir,resolve(temp,file.path));file.path=isAbsolute(rel)?rel:rel.replaceAll('\\','/');}
        }
        doc.project.saved_media_paths={};
        const ready=join(temp,'ready.fcproj');
        writeFileSync(ready,JSON.stringify(doc));
        copyFileSync(ready,target,constants.COPYFILE_EXCL);
        try{
            const reopened=await connect(cli,['mcp','--project',target]);
            try{
                const seq=await reopened.call('sequence_inspect');
                assert.equal(seq.durationFrames,spec.frames);
                for(const track of tracks){
                    const lanes=track.type==='audio'?seq.audio:seq.video;
                    const lane=lanes.find(t=>t.name===track.name);
                    assert(lane,'Missing track '+track.name);
                    assert.deepEqual(lane.items.map(c=>[c.startFrame,c.endFrame]),track.clips.map(c=>[c.at,c.at+c.frames]));
                }
            }finally{reopened.close();}
        }catch(error){rmSync(target);throw error;}
        console.log(target);
    }finally{rmSync(temp,{recursive:true,force:true});}
}

