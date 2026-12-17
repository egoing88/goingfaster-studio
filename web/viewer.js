import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
const capture=new URLSearchParams(location.search).has('capture');
document.body.classList.toggle('capture',capture);
const scene=new THREE.Scene();
const camera=new THREE.PerspectiveCamera(34,1,.1,100);
camera.position.set(3.4,5.4,5);
const renderer=new THREE.WebGLRenderer({canvas:document.querySelector('canvas'),antialias:true,alpha:true,preserveDrawingBuffer:capture});
const controls=new OrbitControls(camera,renderer.domElement);
controls.update();
controls.saveState();
const render=()=>renderer.render(scene,camera);
controls.addEventListener('change',render);
document.querySelector('#reset').onclick=()=>controls.reset();
scene.add(new THREE.HemisphereLight(0xffffff,0x93a5ae,2.4));
const light=new THREE.DirectionalLight(0xfff0dc,3.5);
light.position.set(2,5,4);
scene.add(light);
function resize(){
    renderer.setSize(innerWidth,innerHeight,false);
    camera.aspect=innerWidth/innerHeight;
    camera.updateProjectionMatrix();
    render();
}
addEventListener('resize',resize);
resize();
try{
    const gltf=await new GLTFLoader().loadAsync('/model.glb');
    scene.add(gltf.scene);
    render();
    document.querySelector('#status').textContent='';
    document.documentElement.dataset.ready='yes';
}catch(error){document.querySelector('#status').textContent=String(error);}

