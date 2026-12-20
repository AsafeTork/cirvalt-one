import { Engine } from '@babylonjs/core/Engines/engine.js';
import { Scene } from '@babylonjs/core/scene.js';
import { Camera } from '@babylonjs/core/Cameras/camera.js';
import { FreeCamera } from '@babylonjs/core/Cameras/freeCamera.js';
import { Vector3, Matrix } from '@babylonjs/core/Maths/math.vector.js';
import { Color3, Color4 } from '@babylonjs/core/Maths/math.color.js';
import { HemisphericLight } from '@babylonjs/core/Lights/hemisphericLight.js';
import { DirectionalLight } from '@babylonjs/core/Lights/directionalLight.js';
import { Mesh } from '@babylonjs/core/Meshes/mesh.js';
// Babylon's tree-shaken build requires this side effect import for thin-instance methods.
import '@babylonjs/core/Meshes/thinInstanceMesh.js';
import { VertexData } from '@babylonjs/core/Meshes/mesh.vertexData.js';
import { MeshBuilder } from '@babylonjs/core/Meshes/meshBuilder.js';
import { StandardMaterial } from '@babylonjs/core/Materials/standardMaterial.js';

const root=window;
const norm=v=>{const n=Math.hypot(...v)||1;return v.map(x=>x/n)};
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
function makeBabylon(canvas,engine,mobile){
  const scene=new Scene(engine);scene.clearColor=new Color4(0,0,0,0);scene.autoClear=true;
  const image=scene.imageProcessingConfiguration;image.toneMappingEnabled=false;image.exposure=1;image.contrast=1;image.colorCurvesEnabled=false;image.colorGradingEnabled=false;
  const hemi=new HemisphericLight('soft-fill',new Vector3(0,1,0),scene);hemi.intensity=.78;hemi.groundColor=new Color3(.18,.21,.25);
  const keyLight=new DirectionalLight('key-light',new Vector3(-.4,-.8,-.6),scene);keyLight.intensity=.38;
  const camera=new FreeCamera('mechanism-camera',new Vector3(0,0,-4000),scene);camera.mode=Camera.ORTHOGRAPHIC_CAMERA;camera.minZ=.1;camera.maxZ=10000;camera.upVector.set(0,1,0);scene.activeCamera=camera;
  let batches=new Map(),builds=0,draws=0,instances=0,triangles=0,lastBuildMs=0,lastDrawMs=0,grid=null;
  function makeBatch(key,shape,color){
    const source=root.CirvaltFallbackRenderer.mesh(shape),verts=source.vertices;
    const positions=new Float32Array(verts.length/2),normals=new Float32Array(verts.length/2);
    for(let i=0,j=0;i<verts.length;i+=6,j+=3){positions.set(verts.subarray(i,i+3),j);normals.set(verts.subarray(i+3,i+6),j)}
    const mesh=new Mesh('part-'+batches.size,scene),data=new VertexData();data.positions=positions;data.normals=normals;data.indices=source.indices;data.applyToMesh(mesh,false);
    const mat=new StandardMaterial('mat-'+batches.size,scene);
    // The model palette comes from hex/CSS values (sRGB); Babylon shades linear colors.
    mat.diffuseColor=new Color3(color[0],color[1],color[2]).toLinearSpace(true);
    mat.specularColor=new Color3(.08,.09,.10);mat.specularPower=48;
    // Two-sided shading prevents thin plates and flipped transforms exposing the inside.
    mat.backFaceCulling=false;mat.twoSidedLighting=true;
    mesh.material=mat;mesh.isPickable=false;mesh.alwaysSelectAsActiveMesh=true;mesh.doNotSyncBoundingInfo=true;
    const batch={key,shape,mesh,capacity:0,data:null,count:0};batches.set(key,batch);return batch;
  }
  function setScene(objects,lines){
    const start=performance.now(),groups=new Map();instances=objects.length;triangles=0;
    for(const o of objects){const ck=o.color.map(x=>Math.round(x*255)).join(','),key=o.shape.key+'|'+ck;let g=groups.get(key);if(!g){g={shape:o.shape,color:o.color,objects:[]};groups.set(key,g)}g.objects.push(o);triangles+=(root.CirvaltFallbackRenderer.mesh(o.shape).indices.length/3)}
    for(const batch of batches.values()){batch.count=0;batch.mesh.setEnabled(false)}
    for(const [key,g] of groups){let b=batches.get(key)||makeBatch(key,g.shape,g.color),n=g.objects.length,needed=n*16;
      if(b.capacity<n){b.capacity=Math.max(n,Math.ceil(n*1.35));b.data=new Float32Array(b.capacity*16);b.mesh.thinInstanceSetBuffer('matrix',b.data,16,false)}
      for(let i=0;i<n;i++){const o=g.objects[i],m=Matrix.FromValues(o.x[0],o.x[1],o.x[2],0,o.y[0],o.y[1],o.y[2],0,o.z[0],o.z[1],o.z[2],0,o.origin[0],o.origin[1],o.origin[2],1);m.copyToArray(b.data,i*16)}
      b.count=n;b.mesh.thinInstanceCount=n;b.mesh.thinInstanceBufferUpdated('matrix');
      // Thin instances share one source mesh. Refresh its aggregate bounds so
      // Babylon's frustum culling includes every transformed copy.
      b.mesh.thinInstanceRefreshBoundingInfo();b.mesh.setEnabled(true);
    }
    if(!grid&&lines.length){grid=MeshBuilder.CreateLineSystem('ground-grid',{lines:lines.map(l=>[new Vector3(...l[0]),new Vector3(...l[1])]),updatable:false},scene);grid.color=new Color3(.20,.26,.32);grid.alpha=.72;grid.isPickable=false;grid.alwaysSelectAsActiveMesh=true}
    lastBuildMs=performance.now()-start;builds++;
  }
  function draw(p){
    const start=performance.now(),w=canvas.clientWidth,h=canvas.clientHeight;if(!w||!h)return;
    const dpr=Math.min(root.devicePixelRatio||1,p.active?(mobile?1:1.3):(mobile?1.35:1.75));engine.setHardwareScalingLevel(1/dpr);engine.resize();
    const eye=norm([Math.sin(p.az)*Math.cos(p.el),Math.sin(p.el),Math.cos(p.az)*Math.cos(p.el)]),right=norm([eye[2],0,-eye[0]]),up=norm(cross(eye,right));
    const reserved=p.view==='support'?195:145,s=Math.min(w/1170,Math.max(60,h-reserved)/990)*p.zoom,offset=.1*h/(2*s);
    const target=[p.focus[0]-up[0]*offset,p.focus[1]-up[1]*offset,p.focus[2]-up[2]*offset];
    camera.position.set(target[0]+eye[0]*4000,target[1]+eye[1]*4000,target[2]+eye[2]*4000);camera.setTarget(new Vector3(...target));
    camera.orthoLeft=-w/(2*s);camera.orthoRight=w/(2*s);camera.orthoTop=h/(2*s);camera.orthoBottom=-h/(2*s);scene.render();draws++;lastDrawMs=performance.now()-start;
  }
  return {mode:'babylon-webgl',canvas,setScene,draw,dispose:()=>engine.dispose(),stats:()=>({mode:'babylon-webgl',builds,draws,instances,triangles,batches:[...batches.values()].filter(b=>b.count).length,lastBuildMs,lastDrawMs,width:canvas.width,height:canvas.height})};
}
function fallback(canvas,mobile,error){
  if(error)console.warn('Babylon WebGL indisponível; ativando Canvas 2D.',error);
  let ctx=null;try{ctx=canvas.getContext('2d',{alpha:true})}catch{}
  if(!ctx){const replacement=document.createElement('canvas');replacement.id=canvas.id;replacement.setAttribute('aria-label',canvas.getAttribute('aria-label')||'Modelo tridimensional');replacement.className=canvas.className;replacement.style.cssText=canvas.style.cssText;canvas.replaceWith(replacement);canvas=replacement;ctx=canvas.getContext('2d',{alpha:true})}
  if(!root.CirvaltFallbackRenderer||!ctx)throw error||new Error('Nenhum renderizador disponível neste navegador.');
  const r=root.CirvaltFallbackRenderer.create(canvas,{canvasOnly:true});r.mode='canvas2d-compat';r.canvas=canvas;return r;
}
function create(canvas){
  const mobile=typeof root.matchMedia==='function'&&root.matchMedia('(pointer:coarse)').matches;
  let engine;
  try{
    engine=new Engine(canvas,true,{preserveDrawingBuffer:false,stencil:false,powerPreference:'high-performance',failIfMajorPerformanceCaveat:false,adaptToDeviceRatio:false},false);
    const caps=engine.getCaps();if(!caps.instancedArrays)throw new Error('Instancing unavailable');
    return makeBabylon(canvas,engine,mobile);
  }catch(error){try{engine?.dispose()}catch{}return fallback(canvas,mobile,error)}
}
root.CirvaltRenderer={create};
