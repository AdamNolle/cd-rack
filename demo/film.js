import * as T from 'three'
import { STLLoader } from 'three/addons/loaders/STLLoader.js'
import { stl, art } from './build/assets.json'

const shots = [
  ['ADAM NOLLE   /   V5.1', 'Modular', 'disc rack', 'CDs, DVDs, Blu-rays<br>and 4K SteelBooks.', 'ASSEMBLY GUIDE'],
  ['01   /   BASE', 'The', 'ring', 'Fit the underside pockets<br>over the raised keys.', '7 PIECES   /   Ø 400 MM'],
  ['OPTION   /   PROTOTYPE', 'A wider', 'ring', 'Keep the hub. Lower the four<br>bridges onto the keys.', '8 OUTER PIECES   /   Ø 540 MM'],
  ['02   /   TOWER', 'Stack the', 'sections', 'Follow the tilt of the socket.<br>Seat each joint flush.', '5 SECTIONS + 1 TOP'],
  ['03   /   SHELVES', 'Both tabs,', 'one row', 'Push the shelf in until the<br>shoulders meet the tower.', '6 MM BEHIND THE TOWER'],
  ['04   /   CASES', 'Spines', 'out', 'Slide each case against the<br>lip on its matching shelf.', '19 MM CLEARANCE'],
  ['05   /   SIX SECTIONS', 'The full', 'rack', 'Load the lowest rows first.<br>Both designs can tip.', '44 SHELVES   /   48 ROWS']
]
const $ = selector => document.querySelector(selector)
const clamp = x => Math.max(0, Math.min(1, x))
function ease(x) {
  const u = clamp(x)
  return u*u*(3-2*u)
}

const renderer = new T.WebGLRenderer({ canvas: $('canvas'), antialias: true, preserveDrawingBuffer: true })
const scene = new T.Scene()
scene.background = new T.Color(0xeef3fb)
const camera = new T.OrthographicCamera(-1, 1, 1, -1, 1, 6000)
camera.up.set(0, 0, 1)
function view(yaw, elevation, span, y, z) {
  const w = span * 1136 / 1080
  Object.assign(camera, {left:-w/2, right:w/2, top:span/2, bottom:-span/2})
  camera.position.set(2600*Math.sin(yaw), y + 2600*Math.cos(yaw), z + 2600*Math.tan(elevation))
  camera.lookAt(0, y, z)
  camera.updateProjectionMatrix()
}
const sky = new T.HemisphereLight(0xfafcff, 0xc2c9e1, 1.65)
sky.position.set(0,0,1)
scene.add(sky)
for (const [x,y,z,power] of [[500,350,800,2.15],[-400,-500,250,2.6]]) {
  const light = new T.DirectionalLight(0xffffff, power)
  light.position.set(x,y,z)
  scene.add(light)
}

const loader = new STLLoader()
const geometry = {}
for (const [id, bytes] of Object.entries(stl)) {
  geometry[id] = loader.parse(Uint8Array.from(atob(bytes), c => c.charCodeAt(0)).buffer)
}
function part(parent, id) {
  const obj = new T.Mesh(geometry[id], new T.MeshPhongMaterial({shininess:32, specular:0x303746}))
  parent.add(obj)
  return obj
}
const ink = new T.Color(0x242933), blue = new T.Color(0x1450d5)
const tint = (obj, amount) => obj.material.color.copy(ink).lerp(blue, amount)
const hub = part(scene, 'base_center_hub')
tint(hub, 0)
const ring = [-90,90,-30,30,150,210].map((angle,i) => {
  const piece = part(scene, i<2 ? 'base_side_junction' : 'base_hollow_arc')
  piece.rotation.z = angle*Math.PI/180
  piece.translateY(i<2 ? 152 : 173.5)
  return piece
})
// Reverse the bed rotation and centering used in wide_ring.py.
const wide = Array.from({length:8}, (_,i) => {
  const type = i%2 ? 'bridge' : i%4 ? 'keyed_arc' : 'side'
  const piece = part(scene,type)
  piece.rotation.z = (i-2)*Math.PI/4
  const innerX = type==='side' ? 104 : 230*Math.cos(Math.PI/8)
  piece.translateY((270+innerX)/2)
  return piece
})
const shadow = new T.Mesh(new T.PlaneGeometry(580,580), new T.ShaderMaterial({
  transparent:true, depthWrite:false,
  vertexShader:'varying vec2 v; void main(){v=uv-.5; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:'varying vec2 v; void main(){float r=length(v); gl_FragColor=vec4(.05,.12,.2,.19*exp(-pow(abs(r-.315)*15.,2.))+.18*exp(-dot(v,v)*40.));}'
}))
shadow.position.set(-10,-8,-1)
scene.add(shadow)
const rack = new T.Group()
rack.position.set(0,8,60)
rack.rotation.x = Math.PI/30
scene.add(rack)
// STLs are exported flat. Map the bed axes back to the tower's width, depth and height.
for (const key of ['tower_segment','tower_top']) {
  geometry[key].translate(-52,-52,-14).rotateZ(-Math.PI/2).rotateX(-Math.PI/2)
}
const sections = Array.from({length:6}, (_,i) => part(rack,i===5 ? 'tower_top':'tower_segment'))
const box = new T.BoxGeometry()
const material = color => new T.MeshPhongMaterial({color, shininess:50})
const jewel = material(0xa0aec0), dvd = material(0x171a21), bd = material(0x174fc0)
const jackets = Object.values(art).map(bytes => {
  const map = new T.TextureLoader().load('data:image/jpeg;base64,'+bytes)
  map.colorSpace = T.SRGBColorSpace
  map.anisotropy = 4
  return new T.MeshBasicMaterial({map})
})
function panel(parent, material, w,h, x,y,z, front=false) {
  const plane = new T.Mesh(new T.PlaneGeometry(w,h),material)
  plane.position.set(x,y,z)
  if (front) plane.rotation.set(-Math.PI/2, Math.PI, 0, 'YXZ')
  else plane.rotation.z = Math.PI
  parent.add(plane)
}
const shelves = []
for (let row=0; row<48; row++) {
  if ([12,23,34,45].includes(row)) continue
  const cd = row>12, bluray = row>=6 && row<12
  const shelf = part(rack, bluray ? (row%2 ? 'bd_L' : 'bd_R') :
    'u_shelf_'+(cd?'':'dvd_')+(row%2?'left':'right')+'_lip')
  shelf.position.z = 9.36 + row*23
  const [w,d,h] = cd ? [125,142,10.4] : row===11 ? [171.4,136,15] : bluray ? [171.5,135,12.5] : [190,135,14]
  const album = new T.Group()
  rack.add(album)
  album.position.x = (row%2 ? -1 : 1) * ((cd ? 62.8 : bluray ? 86 : 95.3) - w/2 - .05)
  album.position.z = shelf.position.z + 4 + h/2
  const shell = new T.Mesh(box,cd || row===11 ? jewel : bluray ? bd : dvd)
  shell.scale.set(w,d,h)
  album.add(shell)
  const index = (row*7+5)%16
  panel(album,jackets[2*index],w-5,d-4,0,0,h/2+.05)
  panel(album,jackets[2*index+1],w-3,h-1.2,0,d/2+.05,0,true)
  shelves.push({row,shelf,album,d})
}

function renderAt(t) {
  const shot = Math.min(6,Math.floor(t/4)), s=t-shot*4, u=ease(s/4)
  const [label,title,emphasis,caption,note] = shots[shot]
  $('#label').textContent = label
  $('h1').innerHTML = title+'<br><i>'+emphasis+'</i>'
  $('p').innerHTML = caption
  $('#note').textContent = note
  $('b').style.transform = 'scaleX('+ease(s*1.8+.2)+')'
  $('article').style.transform = 'translateY('+(28*(1-ease(s*2.1)))+'px)'
  const base = shot===1 || shot===2, stack = shot===3, insert = shot===4, load = shot===5
  const prototype = shot===2
  shadow.scale.setScalar(prototype ? 1.35 : 1)
  for (const [i,piece] of wide.entries()) {
    piece.visible = prototype
    const raised = i%2 ? 1-ease((s-.45-((i-1)/2)*.37)/1.22) : 0
    piece.position.z = 112*raised
    tint(piece, i%2 ? 1-ease((s-2.9)/.95) : 0)
  }
  for (const [i, piece] of ring.entries()) {
    piece.visible = !prototype
    const raised = base ? 1-ease((s-.65)/1.55) : 0
    piece.position.z = raised*105
    tint(piece,base ? (i===0 || i===3 || i===4 ? 1 : .24)*(1-ease((s-2.2)/.85)) : 0)
  }
  sections.forEach((piece,i) => {
    const progress = stack ? ease((s-.25-i*.5)/.87) : 1
    piece.visible = !base && (!stack || i===0 || s>i*.5+.16)
    piece.position.z = 184*i + (1-progress)*95 + (stack && i>0 ? 1350*(1-ease((s-i*.5-.15)/.46)) : 0)
    tint(piece,stack ? 1-ease(progress) : 0)
  })
  for (const {row,shelf,album,d} of shelves) {
    const show = !base && !stack
    shelf.visible = show && (!insert || [10,11,13].includes(row))
    const displacement = insert ? 1-ease((s-.1-(row-10)*.61)/1.22) : 0
    shelf.position.y = 14 + 85*displacement
    tint(shelf,insert ? ease(displacement*3) : 0)
    album.visible = show && !insert && (!load || row<=14)
    album.position.y = 14+d/2 + (load && row>=10 ? 154*(1-ease((s-.12-(row-10)*.58)/1.2)) : 0)
  }
  switch(shot) {
    case 0: view(-.65+.48*u,.23-.18*u,271+22*u,73,330+85*u); break
    case 1: view(.38+.65*u,.89-.24*u,535-46*u,0,62-40*u); break
    case 2: view(.38+.65*u,.89-.24*u,715-40*u,0,61-40*u); break
    case 3: {
      const pull = ease((s-.12)/2.38)
      view(2.42+.49*u,.44-.27*u,485+955*pull,-42*pull,164+442*pull)
      break
    }
    case 4: view(1.02+1.37*u,.52-.26*u,378-70*u,56,315+23*u); break
    case 5: view(-.94+.68*u,.29-.22*u,406-132*u,129-75*u,334+18*u); break
    case 6: view(-.95+1.31*u,.15,1360,-23,566); break
  }
  renderer.render(scene,camera)
}
const clock = { t:0 }
const tl = gsap.timeline({paused:true})
tl.to(clock,{t:28, duration:28, ease:'none', onUpdate:()=>renderAt(clock.t)},0)
window.rackTimeline = tl
renderAt(0)
T.DefaultLoadingManager.onLoad = () => {renderAt(clock.t); window.ready = true}
