/* CIRVALT ONE: retained primitive meshes, batched GPU rendering and smooth normals.
   Geometry/kinematics are owned by index.html; this file only draws them. */
(function (root) {
  'use strict';
  const TAU=2*Math.PI, clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
  const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
  const normalize=(v)=>{const n=Math.hypot(...v)||1;return v.map(x=>x/n)};
  const light=normalize([.4,.8,.6]);
  const meshCache=new Map();
  function mesh(shape) {
    const key=shape.key;
    if(meshCache.has(key))return meshCache.get(key);
    const verts=[],idx=[],polygons=[];
    const vertex=(p,n)=>{const i=verts.length/6;verts.push(...p,...n);return i};
    function face(points,normals) {
      const ids=points.map((p,i)=>vertex(p,Array.isArray(normals[0])?normals[i]:normals));
      for(let i=1;i<ids.length-1;i++)idx.push(ids[0],ids[i],ids[i+1]);
      polygons.push(ids);
    }
    if(shape.kind==='box'){
      const v=[[-.5,-.5,-.5],[.5,-.5,-.5],[.5,.5,-.5],[-.5,.5,-.5],[-.5,-.5,.5],[.5,-.5,.5],[.5,.5,.5],[-.5,.5,.5]];
      const fs=[[0,3,2,1],[4,5,6,7],[0,4,7,3],[1,2,6,5],[0,1,5,4],[3,7,6,2]],ns=[[0,0,-1],[0,0,1],[-1,0,0],[1,0,0],[0,-1,0],[0,1,0]];
      fs.forEach((f,i)=>face(f.map(j=>v[j]),ns[i]));
    }else if(shape.kind==='plane'){
      face([[-.5,-.5,0],[.5,-.5,0],[.5,.5,0],[-.5,.5,0]],[0,0,1]);
    }else{
      const n=shape.n,r=shape.kind==='tube'?shape.ratio:0;
      const dirs=Array.from({length:n},(_,i)=>[0,Math.cos(TAU*i/n),Math.sin(TAU*i/n)]);
      const ring=(x,rad,i)=>[x,dirs[i][1]*rad,dirs[i][2]*rad];
      const flat=n<=6;
      for(let i=0;i<n;i++){
        const j=(i+1)%n, ni=dirs[i],nj=dirs[j],mid=normalize([0,ni[1]+nj[1],ni[2]+nj[2]]);
        face([ring(-.5,1,i),ring(-.5,1,j),ring(.5,1,j),ring(.5,1,i)],flat?mid:[ni,nj,nj,ni]);
        if(r>0){
          face([ring(-.5,r,j),ring(-.5,r,i),ring(.5,r,i),ring(.5,r,j)],[nj.map(x=>-x),ni.map(x=>-x),ni.map(x=>-x),nj.map(x=>-x)]);
          face([ring(-.5,1,j),ring(-.5,1,i),ring(-.5,r,i),ring(-.5,r,j)],[-1,0,0]);
          face([ring(.5,1,i),ring(.5,1,j),ring(.5,r,j),ring(.5,r,i)],[1,0,0]);
        }
      }
      if(!r){face(dirs.map((_,i)=>ring(-.5,1,n-1-i)),[-1,0,0]);face(dirs.map((_,i)=>ring(.5,1,i)),[1,0,0]);}
    }
    const m={key,vertices:new Float32Array(verts),indices:new Uint16Array(idx),polygons};
    meshCache.set(key,m);return m;
  }
  function transform(o,p,n){
    const {origin,x,y,z}=o;
    const X=dot(x,x)||1,Y=dot(y,y)||1,Z=dot(z,z)||1;
    return [
      origin[0]+p[0]*x[0]+p[1]*y[0]+p[2]*z[0],origin[1]+p[0]*x[1]+p[1]*y[1]+p[2]*z[1],origin[2]+p[0]*x[2]+p[1]*y[2]+p[2]*z[2],
      n[0]*x[0]/X+n[1]*y[0]/Y+n[2]*z[0]/Z,n[0]*x[1]/X+n[1]*y[1]/Y+n[2]*z[1]/Z,n[0]*x[2]/X+n[1]*y[2]/Y+n[2]*z[2]/Z
    ];
  }
  function camera(w,h,az,el,zoom,focus,view){
    const eye=[Math.sin(az)*Math.cos(el),Math.sin(el),Math.cos(az)*Math.cos(el)];
    const right=normalize([eye[2],0,-eye[0]]);
    const up=[eye[1]*right[2]-eye[2]*right[1],eye[2]*right[0]-eye[0]*right[2],eye[0]*right[1]-eye[1]*right[0]];
    const reserved=view==='support'?195:145;
    const scale=Math.min(w/1170,Math.max(60,h-reserved)/990)*zoom;
    return {eye,right:right.map(x=>x*2*scale/w),up:up.map(x=>x*2*scale/h),focus};
  }
  function chooseDpr(w,h,active,isMobile){
    const goal=active?(isMobile?1:1.35):(isMobile?1.5:2);
    const cap=active?950000:2200000;
    return Math.max(.55,Math.min(root.devicePixelRatio||1,goal,Math.sqrt(cap/(Math.max(1,w*h)))));
  }
  function resize(canvas,active,isMobile,software=false){
    const w=canvas.clientWidth,h=canvas.clientHeight;
    if(!w||!h)return null;
    const dpr=software?Math.min(1,chooseDpr(w,h,active,isMobile)):chooseDpr(w,h,active,isMobile);
    const width=Math.max(1,Math.round(w*dpr)),height=Math.max(1,Math.round(h*dpr));
    if(canvas.width!==width||canvas.height!==height){canvas.width=width;canvas.height=height}
    return {w,h,dpr,width,height};
  }
  const VERT=`
    attribute vec3 aPos; attribute vec3 aNormal;
    attribute vec3 iOrigin; attribute vec3 iX; attribute vec3 iY; attribute vec3 iZ; attribute vec3 iColor;
    uniform vec3 uRight,uUp,uEye,uFocus;
    varying vec3 vNormal,vColor;
    void main(){
      vec3 world=iOrigin+iX*aPos.x+iY*aPos.y+iZ*aPos.z;
      vec3 delta=world-uFocus;
      gl_Position=vec4(dot(delta,uRight),dot(delta,uUp)+.10,-dot(delta,uEye)/4000.0,1.0);
      vNormal=normalize(iX*aNormal.x/max(dot(iX,iX),.00001)+iY*aNormal.y/max(dot(iY,iY),.00001)+iZ*aNormal.z/max(dot(iZ,iZ),.00001));
      vColor=iColor;
    }`;
  const FRAG=`
    precision mediump float;
    varying vec3 vNormal,vColor;
    uniform vec3 uEye; uniform float uUnlit;
    void main(){
      vec3 n=normalize(vNormal);
      vec3 l=normalize(vec3(.4,.8,.6));
      vec3 h=normalize(l+uEye);
      float diffuse=max(0.0,dot(n,l));
      float spec=pow(max(0.0,dot(n,h)),20.0)*.10;
      vec3 color=vColor*(.56+.44*diffuse)+vec3(spec);
      gl_FragColor=vec4(mix(color,vColor,uUnlit),1.0);
    }`;
  function makeProgram(gl){
    function compile(type,source){const s=gl.createShader(type);gl.shaderSource(s,source);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s}
    const p=gl.createProgram(),vs=compile(gl.VERTEX_SHADER,VERT),fs=compile(gl.FRAGMENT_SHADER,FRAG);
    gl.attachShader(p,vs);gl.attachShader(p,fs);gl.linkProgram(p);gl.deleteShader(vs);gl.deleteShader(fs);
    if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));return p;
  }
  function makeGPU(canvas,gl,isMobile){
    const ext=gl.getExtension('ANGLE_instanced_arrays'), mode=ext?'instanced':'batched';
    const program=makeProgram(gl);gl.useProgram(program);
    const loc=Object.fromEntries(['aPos','aNormal','iOrigin','iX','iY','iZ','iColor'].map(n=>[n,gl.getAttribLocation(program,n)]));
    const uni=Object.fromEntries(['uRight','uUp','uEye','uFocus','uUnlit'].map(n=>[n,gl.getUniformLocation(program,n)]));
    let gpuMeshes=new Map(),groups=[],expanded=gl.createBuffer(),expandedCount=0,expandedCapacity=0,grid=gl.createBuffer(),gridCount=0;
    let builds=0,draws=0,instances=0,triangles=0,lastBuildMs=0,lastDrawMs=0;
    gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.clearColor(0,0,0,0);
    function staticMesh(s){
      if(gpuMeshes.has(s.key))return gpuMeshes.get(s.key);
      const m=mesh(s),vb=gl.createBuffer(),ib=gl.createBuffer(),ibuf=gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,m.vertices,gl.STATIC_DRAW);
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,m.indices,gl.STATIC_DRAW);
      const g={m,vb,ib,ibuf,capacity:0,count:0};gpuMeshes.set(s.key,g);return g;
    }
    function setScene(objects,lines){
      const start=performance.now();builds++;instances=objects.length;triangles=0;
      if(ext){
        const grouped=new Map();
        for(const o of objects){let g=grouped.get(o.shape.key);if(!g){g={gpu:staticMesh(o.shape),items:[]};grouped.set(o.shape.key,g)}g.items.push(o);triangles+=g.gpu.m.indices.length/3}
        groups=[];
        for(const {gpu,items} of grouped.values()){
          const count=items.length,needed=count*15;
          if(!gpu.data||gpu.data.length<needed)gpu.data=new Float32Array(Math.max(needed,Math.ceil(needed*1.25)));
          let i=0;
          for(const o of items){for(const a of [o.origin,o.x,o.y,o.z,o.color])for(let j=0;j<3;j++)gpu.data[i++]=a[j]}
          gl.bindBuffer(gl.ARRAY_BUFFER,gpu.ibuf);
          if(gpu.capacity<needed){gl.bufferData(gl.ARRAY_BUFFER,gpu.data.byteLength,gl.DYNAMIC_DRAW);gpu.capacity=gpu.data.length}
          gl.bufferSubData(gl.ARRAY_BUFFER,0,gpu.data.subarray(0,needed));gpu.count=count;groups.push(gpu);
        }
      }else{
        const list=objects.map(o=>({o,m:mesh(o.shape)}));
        expandedCount=list.reduce((s,{m})=>s+m.indices.length,0);triangles=expandedCount/3;
        const need=expandedCount*9;
        if(!setScene.data||setScene.data.length<need)setScene.data=new Float32Array(Math.ceil(need*1.1));
        const a=setScene.data;let j=0;
        for(const {o,m} of list){
          const v=m.vertices;
          // Transform each unique local vertex once, then expand indices into one draw.
          const world=new Float32Array(v.length);
          for(let k=0;k<v.length;k+=6){const q=transform(o,[v[k],v[k+1],v[k+2]],[v[k+3],v[k+4],v[k+5]]);world.set(q,k)}
          for(const id of m.indices){const k=id*6;for(let q=0;q<6;q++)a[j++]=world[k+q];a[j++]=o.color[0];a[j++]=o.color[1];a[j++]=o.color[2]}
        }
        gl.bindBuffer(gl.ARRAY_BUFFER,expanded);
        if(expandedCapacity<need){gl.bufferData(gl.ARRAY_BUFFER,a.byteLength,gl.DYNAMIC_DRAW);expandedCapacity=a.length}
        gl.bufferSubData(gl.ARRAY_BUFFER,0,a.subarray(0,need));
      }
      // Grid is constant in the current model. Upload only once.
      if(!gridCount&&lines.length){const a=new Float32Array(lines.length*6);let i=0;for(const [p,q] of lines){a.set(p,i);a.set(q,i+3);i+=6}gl.bindBuffer(gl.ARRAY_BUFFER,grid);gl.bufferData(gl.ARRAY_BUFFER,a,gl.STATIC_DRAW);gridCount=lines.length*2}
      lastBuildMs=performance.now()-start;
    }
    function attr(name,size,stride,offset,div=0){const l=loc[name];gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,size,gl.FLOAT,false,stride,offset);if(ext)ext.vertexAttribDivisorANGLE(l,div)}
    function constant(name,v){const l=loc[name];gl.disableVertexAttribArray(l);if(ext)ext.vertexAttribDivisorANGLE(l,0);gl.vertexAttrib3f(l,v[0],v[1],v[2])}
    function identity(){constant('iOrigin',[0,0,0]);constant('iX',[1,0,0]);constant('iY',[0,1,0]);constant('iZ',[0,0,1])}
    function draw(params){
      const start=performance.now(),sz=resize(canvas,params.active,isMobile);if(!sz)return;
      const cam=camera(sz.w,sz.h,params.az,params.el,params.zoom,params.focus,params.view);
      gl.viewport(0,0,sz.width,sz.height);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.useProgram(program);
      gl.uniform3fv(uni.uRight,cam.right);gl.uniform3fv(uni.uUp,cam.up);gl.uniform3fv(uni.uEye,cam.eye);gl.uniform3fv(uni.uFocus,cam.focus);gl.uniform1f(uni.uUnlit,0);
      if(ext){
        for(const g of groups){
          gl.bindBuffer(gl.ARRAY_BUFFER,g.vb);attr('aPos',3,24,0);attr('aNormal',3,24,12);
          gl.bindBuffer(gl.ARRAY_BUFFER,g.ibuf);for(const [i,name] of ['iOrigin','iX','iY','iZ','iColor'].entries())attr(name,3,60,i*12,1);
          gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,g.ib);ext.drawElementsInstancedANGLE(gl.TRIANGLES,g.m.indices.length,gl.UNSIGNED_SHORT,0,g.count);
        }
      }else{
        gl.bindBuffer(gl.ARRAY_BUFFER,expanded);identity();attr('aPos',3,36,0);attr('aNormal',3,36,12);attr('iColor',3,36,24);gl.drawArrays(gl.TRIANGLES,0,expandedCount);
      }
      if(params.view==='full'&&gridCount){
        gl.uniform1f(uni.uUnlit,1);identity();constant('iColor',[.204,.259,.322]);constant('aNormal',[0,1,0]);gl.bindBuffer(gl.ARRAY_BUFFER,grid);attr('aPos',3,12,0);gl.drawArrays(gl.LINES,0,gridCount);
      }
      draws++;lastDrawMs=performance.now()-start;
    }
    return {mode,setScene,draw,stats:()=>({mode,builds,draws,instances,triangles,batches:ext?groups.length:1,lastBuildMs,lastDrawMs,width:canvas.width,height:canvas.height})};
  }
  function makeSoftware(canvas,ctx,isMobile){
    if(!ctx)throw Error('Canvas indisponível');
    let cached=[],objectCache=[],grid=[],builds=0,draws=0,instances=0,triangles=0,lastBuildMs=0,lastDrawMs=0,reused=0;
    const visible=[];
    function setScene(objects,lines){
      const start=performance.now();cached.length=0;grid=lines;instances=objects.length;triangles=0;builds++;reused=0;
      for(let objectIndex=0;objectIndex<objects.length;objectIndex++){
        const o=objects[objectIndex],old=objectCache[objectIndex];
        const same=old&&old.o.shape.key===o.shape.key&&['origin','x','y','z','color'].every(key=>o[key].every((v,i)=>v===old.o[key][i]));
        if(same){for(const f of old.faces)cached.push(f);triangles+=old.triangles;reused++;continue}
        const objectFaces=[];let objectTriangles=0;
        const m=mesh(o.shape),v=m.vertices,verts=[],normals=[],shades=[];
        const shade=n=>.56+.44*Math.max(0,dot(n,light));
        const css=f=>'rgb('+o.color.map(c=>Math.round(clamp(c*f,0,1)*255)).join(',')+')';
        for(let k=0;k<v.length;k+=6){
          const q=transform(o,[v[k],v[k+1],v[k+2]],[v[k+3],v[k+4],v[k+5]]),n=normalize(q.slice(3));
          verts.push(q);normals.push(n);shades.push(shade(n));
        }
        for(const ids of m.polygons){
          const p=ids.map(i=>verts[i]),normal=normalize(ids.reduce((a,i)=>[a[0]+normals[i][0],a[1]+normals[i][1],a[2]+normals[i][2]],[0,0,0]));
          const center=[0,0,0];for(const q of p)for(let j=0;j<3;j++)center[j]+=q[j]/p.length;
          const s0=shades[ids[0]],s1=shades[ids[1]];
          // A cylindrical wall has matching axial edge normals; blend light across its curved span.
          const smooth=ids.length===4&&(o.shape.kind==='cyl'||o.shape.kind==='tube')&&o.shape.n>6&&Math.abs(s0-s1)>.004&&dot(normals[ids[0]],normals[ids[3]])>.999&&dot(normals[ids[1]],normals[ids[2]])>.999;
          const f={p,normal,center,color:css(shade(normal)),gradient:smooth?[css(s0),css(s1)]:null,depth:0};objectFaces.push(f);cached.push(f);objectTriangles+=ids.length-2;
        }
        objectCache[objectIndex]={o,faces:objectFaces,triangles:objectTriangles};triangles+=objectTriangles;
      }
      objectCache.length=objects.length;lastBuildMs=performance.now()-start;
    }
    function draw(params){
      const start=performance.now(),sz=resize(canvas,params.active,isMobile,true);if(!sz)return;
      const cam=camera(sz.w,sz.h,params.az,params.el,params.zoom,params.focus,params.view),cw=sz.width,ch=sz.height;
      const project=p=>{const x=p[0]-cam.focus[0],y=p[1]-cam.focus[1],z=p[2]-cam.focus[2];return [(1+x*cam.right[0]+y*cam.right[1]+z*cam.right[2])*cw/2,(.90-x*cam.up[0]-y*cam.up[1]-z*cam.up[2])*ch/2]};
      ctx.clearRect(0,0,cw,ch);
      if(params.view==='full'){ctx.strokeStyle='#344252';ctx.lineWidth=.7;ctx.beginPath();for(const [a,b] of grid){const x=project(a),y=project(b);ctx.moveTo(...x);ctx.lineTo(...y)}ctx.stroke()}
      visible.length=0;for(const f of cached)if(dot(f.normal,cam.eye)>.00001){f.depth=dot(f.center,cam.eye);visible.push(f)}
      visible.sort((a,b)=>a.depth-b.depth);
      for(const f of visible){
        const p=f.p.map(project);
        if(p.every(q=>q[0]<0)||p.every(q=>q[0]>cw)||p.every(q=>q[1]<0)||p.every(q=>q[1]>ch))continue;
        let paint=f.color;
        if(f.gradient){
          const ax=(p[0][0]+p[3][0])/2,ay=(p[0][1]+p[3][1])/2,bx=(p[1][0]+p[2][0])/2,by=(p[1][1]+p[2][1])/2;
          const dx=p[3][0]-p[0][0],dy=p[3][1]-p[0][1],len=Math.hypot(dx,dy);
          // Gradient axis is perpendicular to the projected cylinder axis.
          const nx=len?dy/len:1,ny=len?-dx/len:0,span=(bx-ax)*nx+(by-ay)*ny;
          if(Math.abs(span)>(params.active&&params.view!=='support'?2.2:.65)){
            const g=ctx.createLinearGradient(ax,ay,ax+nx*span,ay+ny*span);g.addColorStop(0,f.gradient[0]);g.addColorStop(1,f.gradient[1]);paint=g;
          }
        }
        ctx.beginPath();ctx.moveTo(...p[0]);for(let i=1;i<p.length;i++)ctx.lineTo(...p[i]);ctx.closePath();ctx.fillStyle=paint;ctx.strokeStyle=paint;ctx.lineWidth=.42;ctx.fill();ctx.stroke();
      }
      draws++;lastDrawMs=performance.now()-start;
    }
    return {mode:'canvas',setScene,draw,stats:()=>({mode:'canvas',builds,draws,instances,triangles,reused,batches:0,lastBuildMs,lastDrawMs,width:canvas.width,height:canvas.height})};
  }
  function create(canvas,options){
    const mobile=typeof root.matchMedia==='function'&&root.matchMedia('(pointer:coarse)').matches;
    if(options&&options.canvasOnly)return makeSoftware(canvas,canvas.getContext('2d',{alpha:true}),mobile);
    // Native multisampling is retained; the pixel budget is reduced while the user moves the camera.
    const gl=canvas.getContext('webgl',{antialias:true,alpha:true,powerPreference:'default',preserveDrawingBuffer:false});
    return gl?makeGPU(canvas,gl,mobile):makeSoftware(canvas,canvas.getContext('2d',{alpha:true}),mobile);
  }
  root.CirvaltFallbackRenderer={create,mesh,camera,chooseDpr};
})(typeof window!=='undefined'?window:globalThis);
