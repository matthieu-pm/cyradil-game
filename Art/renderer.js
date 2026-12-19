const $=s=>document.querySelector(s)
const canvas=$('canvas'), gl=canvas.getContext('webgl2',{antialias:true,premultipliedAlpha:false})
if(!gl) $('#hint').textContent='Enable WebGL 2 to preview the models.'
const program=gl.createProgram()
function shader(type,source){
  const s=gl.createShader(type)
  gl.shaderSource(s,'#version 300 es\nprecision highp float;\n'+source)
  gl.compileShader(s)
  if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s))
  gl.attachShader(program,s)
}
shader(gl.VERTEX_SHADER,`
layout(location=0) in vec3 position;
layout(location=1) in vec3 pigment;
uniform mat3x4 transform;
uniform vec3 right, up, eye;
uniform vec2 scale;
uniform bool shadow, ground;
out vec3 world, color, uv;
void main(){
  world=ground?position:vec4(position,1.)*transform;
  color=pigment;
  vec3 p=world-vec3(0,0,/*CENTER*/);
  vec3 light=vec3((world.xy+world.z*vec2(-.34,.38))/235.,-p.z/170.);
  uv=light*.5+.5;
  gl_Position=shadow?vec4(light,1.):vec4(vec2(dot(p,right),dot(p,up))*scale,-dot(p,eye)/500.,1.);
}`)
shader(gl.FRAGMENT_SHADER,`
precision highp sampler2DShadow;
in vec3 world, color, uv;
uniform bool shadow, ground;
uniform sampler2DShadow depth;
uniform vec3 eye;
out vec4 frag;
void main(){
  if(shadow){frag=vec4(1);return;}
  vec3 n=normalize(cross(dFdx(world),dFdy(world)));
  vec3 key=normalize(vec3(.34,-.38,1));
  float k=dot(n,key);
  float lit=0.;
  float bias=ground?.001:.003+.004*(1.-abs(k));
  if(all(lessThan(abs(uv.xy-.5),vec2(.48)))){
    for(int i=0;i<16;i++){
      float f=float(i)+.5;
      vec2 offset=vec2(cos(f*2.4),sin(f*2.4))*sqrt(f)*(ground?.0038:.00085);
      lit+=texture(depth,vec3(uv.xy+offset,uv.z-bias))/16.;
    }
  }else lit=1.;
  if(ground){
    float contact=exp(-dot(world.xy/vec2(48,102),world.xy/vec2(48,102)));
    frag=vec4(.21,.17,.15,.22*(1.-lit)+.14*contact);
  }else{
    vec3 fill=vec3(.69,.72,.79)+n.z*.11;
    vec3 sun=vec3(.41,.37,.31)*max(0.,k)*(.23+.77*lit);
    float rim=pow(1.-max(0.,dot(n,eye)),3.)*max(0.,n.z+.3);
    frag=vec4(color*(fill+sun)+vec3(.105,.1,.09)*rim,1);
  }
}`)
gl.linkProgram(program)
if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program))
gl.useProgram(program)
const u=Object.fromEntries('transform right up eye scale shadow ground depth'.split(' ').map(k=>[k,gl.getUniformLocation(program,k)]))
const shadowMap=gl.createTexture(), buffer=gl.createFramebuffer()
gl.bindTexture(gl.TEXTURE_2D,shadowMap)
gl.texStorage2D(gl.TEXTURE_2D,1,gl.DEPTH_COMPONENT24,768,768)
gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE)
gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR)
gl.bindFramebuffer(gl.FRAMEBUFFER,buffer)
gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,shadowMap,0)
gl.drawBuffers([gl.NONE])
gl.readBuffer(gl.NONE)
gl.enable(gl.DEPTH_TEST)
function mesh(array){
  const vao=gl.createVertexArray()
  gl.bindVertexArray(vao)
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer())
  gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(array),gl.STATIC_DRAW)
  for(let i=0;i<2;i++){
    gl.enableVertexAttribArray(i)
    gl.vertexAttribPointer(i,3,gl.FLOAT,false,24,i*12)
  }
  return ()=>{gl.bindVertexArray(vao);gl.drawArrays(gl.TRIANGLES,0,array.length/6)}
}
const floor=mesh([[-500,-500],[500,-500],[500,500],[-500,-500],[500,500],[-500,500]].flatMap(([x,y])=>[x,y,-.1,0,0,0]))
const decode=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer
function unpack(string){
  const data=new DataView(decode(string)), values=[]
  for(let i=0;i<data.byteLength;i+=21){
    for(let j=0;j<18;j+=6){
      for(let k=0;k<6;k+=2)values.push(data.getInt16(i+j+k,true)/100)
      for(let k=18;k<21;k++)values.push(data.getUint8(i+k)/255)
    }
  }
  return mesh(values)
}
