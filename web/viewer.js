import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';

const get = selector => document.querySelector(selector);
const capture = new URLSearchParams(location.search).has('capture');
document.body.classList.toggle('capture',capture);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(34,1,.025,100);
const renderer = new THREE.WebGLRenderer({canvas:get('canvas'),antialias:true,alpha:true,preserveDrawingBuffer:capture});
const render = () => renderer.render(scene,camera);
scene.add(new THREE.HemisphereLight(0xffffff,0x93a5ae,2.4));
const light = new THREE.DirectionalLight(0xfff0dc,3.5);
light.position.set(2,5,4);
scene.add(light);

function timeline(poses){
    const length = poses[0].frames.length;
    if(!length || poses.some(p=>p.frames.length!==length)) throw Error('프레임 수를 확인하세요.');
    const slider=get('input'), play=get('#play');
    get('section').hidden=false;
    slider.max=length-1;
    function show(index){
        for(const {obj,frames} of poses){
            obj.matrix.set(...frames[index]);
            obj.matrixWorldNeedsUpdate=true;
        }
        slider.value=index;
        get('output').value=String(index+1).padStart(3,'0')+' / '+length;
        render();
    }
    let request=null;
    function stop(){
        cancelAnimationFrame(request);
        request=null;
        play.textContent='재생';
    }
    slider.oninput=()=>{stop();show(slider.valueAsNumber);};
    play.onclick=()=>{
        if(request!==null){stop();return;}
        const first=slider.valueAsNumber===length-1?0:slider.valueAsNumber;
        const start=performance.now();
        play.textContent='멈춤';
        function step(now){
            const current=first+Math.floor(Math.max(0,now-start)*60/1000);
            show(Math.min(length-1,current));
            if(current>=length-1)stop();
            else request=requestAnimationFrame(step);
        }
        request=requestAnimationFrame(step);
    };
    show(Math.min(134,length-1));
}
try{
    const gltf=await new GLTFLoader().loadAsync('/model.glb');
    scene.add(gltf.scene);
    const poses=[];
    gltf.scene.traverse(obj=>{
        if(!obj.userData.studioFrames)return;
        obj.matrixAutoUpdate=false;
        obj.traverse(child=>{
            if(child.isMesh && child.material?.name.includes('Lettering'))
                child.material=new THREE.MeshBasicMaterial({map:child.material.map,alphaTest:.5});
        });
        poses.push({obj,frames:JSON.parse(obj.userData.studioFrames)});
    });
    const pedals=poses.length>0;
    const title=pedals?'힐앤토 · 오른발 동작':'변속기 기어 쌍';
    document.title=title+' | Going Faster Studio';
    get('#title').textContent=title;
    get('canvas').setAttribute('aria-label',title+' 3D 설명 모형');
    if(pedals){
        camera.position.set(.72,2.38,.83);
        camera.up.set(0,0,-1);
    }else camera.position.set(3.4,5.4,5);
    const controls=new OrbitControls(camera,renderer.domElement);
    if(pedals)controls.target.set(.055,.04,-.33);
    controls.update();
    controls.saveState();
    controls.addEventListener('change',render);
    get('#reset').onclick=()=>controls.reset();
    function resize(){
        renderer.setSize(innerWidth,innerHeight,false);
        camera.aspect=innerWidth/innerHeight;
        camera.fov=pedals?2*Math.atan(Math.tan(Math.PI/180*20)*Math.max(1,1.23/camera.aspect))*180/Math.PI:34;
        camera.updateProjectionMatrix();
        if(!capture)camera.setViewOffset(innerWidth,innerHeight,0,get('aside').offsetHeight/2,innerWidth,innerHeight);
        render();
    }
    if(pedals)timeline(poses);
    get('#status').textContent='';
    addEventListener('resize',resize);
    resize();
    document.documentElement.dataset.ready='yes';
}catch(error){get('#status').textContent=String(error);}
