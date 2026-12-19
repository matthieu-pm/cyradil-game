import {armory} from './weapons.js'

export const hair = ['733836','291f2c','f5c379','c64729','d9e3eb','384779']
const skin = ['ffdab3','eeb27c','be774e','885237','522e29']
const fiend = ['f59a81','d96a56','ba3d40','872735','532338']
const ash = ['c6bddf','978bc2','786498','584979','39334e']
export const tones = race => race === 3 ? fiend : race === 4 ? ash : skin
const meshes = new Map()

function mesh(name) {
  if (!meshes.has(name)) {
    meshes.set(name, fetch('models/' + name + '.vxm').then(async response => {
      if (!response.ok) throw new Error('Missing model ' + name)
      const buffer = await response.arrayBuffer()
      const bytes = new Uint8Array(buffer)
      if (String.fromCharCode(...bytes.slice(0,4)) !== 'VXM2' || (bytes.length-4)%40) throw new Error('Invalid model ' + name)
      return {points: new Float32Array(buffer, 4), colors: bytes.subarray(4)}
    }).catch(error => {
      meshes.delete(name)
      throw error
    }))
  }
  return meshes.get(name)
}

export async function dress(look) {
  const {Body, Race, Hair, Color, Tone, Head, Cape, Torso, Hands, Feet, Held} = look
  const flesh = tones(Race)[Tone]
  const parts = []
  function add(name, x=0, y=0, z=0, mirror=1, tint='ffffff', weapon=false) {
    const dye = tint.match(/../g).map(c => parseInt(c,16))
    parts.push(mesh(name).then(data => ({...data, x,y,z,mirror,dye,weapon, glow:name.endsWith('Glow')})))
  }
  add('Face',0,0,0,1,flesh)
  add('Eyes')
  add('Hair'+Hair+(Head !== 3 && Hair >= 4 ? 'Tucked' : ''),0,0,0,1,hair[Color])
  if (Race === 1 || Race === 4) add('Ears',0,0,0,1,flesh)
  if (Race === 2 && Body === 0) add('Beard',0,0,0,1,hair[Color])
  if (Race === 3) add('Horns')
  if (Head !== 3) add('Hood'+Head)
  if (Cape !== 3) {
    add('Cape'+Cape)
    add('Train'+Cape,14,0,113)
  }
  add('Tunic'+Torso+Body)
  if (Torso < 3) add('Belt'+Body)
  for (const sign of [-1,1]) {
    add('Panel'+Torso+(sign === -1 ? 0 : 1),-10,0,104)
    add('Thigh',0,sign*11,101,sign)
    add('Boot'+Feet,0,sign*11,53,sign)
    add('Foot'+Feet,0,sign*11,11,sign)
    add('Sleeve'+Torso,0,sign*(18-Body),140,sign)
    add('Glove'+Hands,-2,sign*(23-Body),111,sign)
  }
  add('Weapon'+Held,0,0,0,1,'ffffff',true)
  if (armory[Held].legendary) add('Weapon'+Held+'Glow',0,0,0,1,'ffffff',true)
  return Promise.all(parts)
}

// A low-resolution depth buffer keeps the same flat triangle colors as the game mesh.
function triangle(image, depth, a, b, c, colors, offset, part) {
  const {width, height, data} = image
  const dx = b[0]-a[0], dy = b[1]-a[1], dz = b[2]-a[2]
  const ex = c[0]-a[0], ey = c[1]-a[1], ez = c[2]-a[2]
  const area = dx*ey-dy*ex
  if (Math.abs(area) < 0.00001) return
  const left = Math.max(0, Math.ceil(Math.min(a[0], b[0], c[0])))
  const right = Math.min(width-1, Math.floor(Math.max(a[0], b[0], c[0])))
  const top = Math.max(0, Math.ceil(Math.min(a[1], b[1], c[1])))
  const bottom = Math.min(height-1, Math.floor(Math.max(a[1], b[1], c[1])))
  if (right < left || bottom < top) return
  const nx = dy*ez-dz*ey, ny = dz*ex-dx*ez
  const light = (.48*nx + .65*ny + .58*area) * Math.sign(area) / Math.hypot(nx,ny,area)
  const brightness = part.glow ? 1.65 : .68 + .62*Math.max(0,light)
  const channel = k => part.dye[k]*Math.pow(colors[offset+k]/255, .45)*brightness
  const red = channel(0), green = channel(1), blue = channel(2)
  for (let y=top; y<=bottom; y++) {
    for (let x=left; x<=right; x++) {
      const u = ((x-a[0])*ey-(y-a[1])*ex)/area
      const v = ((y-a[1])*dx-(x-a[0])*dy)/area
      if (u < -1e-6 || v < -1e-6 || u+v > 1.000001) continue
      const z = a[2]+u*dz+v*ez
      const i = y*width+x
      if (depth[i] <= z) continue
      depth[i] = z
      data[4*i] = red
      data[4*i+1] = green
      data[4*i+2] = blue
      data[4*i+3] = 255
    }
  }
}

export function paint(canvas, parts, look, portrait, facing) {
  const {width, height} = canvas
  const ctx = canvas.getContext('2d')
  const image = ctx.createImageData(width,height)
  const depth = new Float32Array(width*height).fill(Infinity)
  const yaw = facing ?? (portrait ? .23 : -2.30)
  const pitch = portrait ? .045 : facing != null ? .08 : .75
  const cos = Math.cos(yaw), sin = Math.sin(yaw)
  const up = Math.cos(pitch), tilt = Math.sin(pitch)
  const held = armory[look.Held].kind
  const bow = held === 4
  const pole = held === 0 || held === 2
  let crown = 190
  if (portrait) {
    for (const {points, weapon} of parts) {
      if (weapon) continue
      for (let i=0; i<points.length; i+=10) crown = Math.max(crown,points[i+2],points[i+5],points[i+8])
    }
  }
  const scale = portrait ? height/(crown-113) : height/238
  const center = portrait ? (crown+123)/2 : 0
  for (const part of parts) {
    const {points,colors} = part
    function project(i) {
      let x = points[i]+part.x, y = points[i+1]*part.mirror+part.y, z = points[i+2]+part.z
      if (part.weapon) {
        const lateral = bow ? x : y
        const base = portrait ? (pole ? 61 : bow ? 123 : held === 3 ? 129 : 92) : 90
        const slope = bow ? .24 : portrait ? .15 : .08
        x = (bow ? y : x) + (portrait ? 8 : bow ? -18 : -9)
        y = lateral + (portrait ? (bow ? 31 : 19) : 25) + z*slope
        z += base
      } else if (look.Race === 2) {
        x *= 1.09
        y *= 1.14
      }
      const d = cos*x + sin*y
      return [width/2+(cos*y-sin*x)*scale,
        (portrait ? height/2 : height*(facing != null ? .96 : .84)) - (up*(z-center)+tilt*d)*scale,
        (up*d-tilt*z)*scale]
    }
    for (let i=0; i<points.length; i+=10) {
      triangle(image,depth,project(i),project(i+3),project(i+6),colors,4*i+36,part)
    }
  }
  ctx.putImageData(image,0,0)
}

export async function paintGear(canvas, slot, id, body) {
  const pieces = {
    Head: [['Hood'+id]],
    Cape: [['Cape'+id], ['Train'+id,14,0,113]],
    Hands: [['Glove'+id]],
    Feet: [['Boot'+id], ['Foot'+id,0,0,-42]],
    Torso: [['Tunic'+id+body], ['Sleeve'+id,0,18-body,140], ['Sleeve'+id,0,body-18,140,-1]]
  }
  const yaw = {Head:.48, Cape:2.6, Hands:1.04, Feet:1.06, Torso:.32}[slot]
  const cos = Math.cos(yaw), sin = Math.sin(yaw)
  const {width, height} = canvas
  const ctx = canvas.getContext('2d')
  const image = ctx.createImageData(width,height)
  const depth = new Float32Array(width*height).fill(Infinity)
  let left = Infinity, top = Infinity, right = -Infinity, bottom = -Infinity
  const parts = await Promise.all(pieces[slot].map(async ([name,x=0,y=0,z=0,mirror=1]) => {
    const {points,colors} = await mesh(name)
    const coords = new Float32Array(points.length)
    for (let i=0; i<points.length; i+=10) {
      for (let j=i; j<i+9; j+=3) {
        const a = points[j]+x, b = points[j+1]*mirror+y, c = points[j+2]+z
        const d = cos*a+sin*b
        const u = coords[j] = cos*b-sin*a
        const v = coords[j+1] = -.94*c-.34*d
        coords[j+2] = .94*d-.34*c
        left = Math.min(left,u)
        right = Math.max(right,u)
        top = Math.min(top,v)
        bottom = Math.max(bottom,v)
      }
    }
    return {coords, colors, dye:[255,255,255]}
  }))
  const scale = Math.min((width-2)/(right-left),(height-2)/(bottom-top))
  for (const part of parts) {
    const {coords, colors} = part
    const point = i => [(width-1)/2+(coords[i]-(left+right)/2)*scale,
      (height-1)/2+(coords[i+1]-(top+bottom)/2)*scale,coords[i+2]*scale]
    for (let i=0; i<coords.length; i+=10)
      triangle(image,depth,point(i),point(i+3),point(i+6),colors,4*i+36,part)
  }
  ctx.putImageData(image,0,0)
}
