import * as T from 'three'
import { STLLoader } from 'three/addons/loaders/STLLoader.js'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { stl } from './build/viewer-assets.json'

const $ = selector => document.querySelector(selector)
const renderer = new T.WebGLRenderer({ canvas: $('canvas'), antialias: true, preserveDrawingBuffer: true })
const scene = new T.Scene()
scene.background = new T.Color(0xeef3fb)
const camera = new T.OrthographicCamera(-1, 1, 1, -1, 1, 6000)
camera.up.set(0, 0, 1)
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
const shelves = []
for (let row=0; row<48; row++) {
  if ([12,23,34,45].includes(row)) continue
  const cd = row>12, bluray = row>=6 && row<12
  const shelf = part(rack, bluray ? (row%2 ? 'bd_L' : 'bd_R') :
    'u_shelf_'+(cd?'':'dvd_')+(row%2?'left':'right')+'_lip')
  shelf.position.z = 9.36 + row*23
  shelf.position.y = 14
  const kind = cd ? 'cd' : bluray ? 'bd' : 'dvd'
  const key = kind + (row%2 ? '_L' : '_R')
  const light = geometry['light_' + key]
  const labeled = geometry['labeled_' + key]
  if (!light || !labeled) throw Error('Missing shelf for row ' + row)
  shelves.push({shelf, designs: {original:shelf.geometry, light, labeled}})
  tint(shelf,0)
}
sections.forEach((s,i)=>s.position.z=184*i)
for (const o of [...ring,...wide,...sections]) tint(o,0)
const ctl = new OrbitControls(camera,renderer.domElement)
ctl.minZoom=.35
ctl.maxZoom=16
ctl.zoomToCursor=true
ctl.maxPolarAngle=Math.PI*.968
const draw=()=>renderer.render(scene,camera)
ctl.addEventListener('change',draw)
function home(){
  camera.position.set(-1800,2270,1210)
  camera.zoom=1
  ctl.target.set(0,-5,572)
  camera.updateProjectionMatrix()
  ctl.update()
  draw()
}
function resize(){
  const w=innerWidth,h=$('main').clientHeight
  renderer.setPixelRatio(Math.min(devicePixelRatio,2))
  renderer.setSize(w,h)
  const y=Math.max(675,320*h/w),x=y*w/h
  Object.assign(camera,{left:-x,right:x,top:y,bottom:-y})
  camera.updateProjectionMatrix()
  draw()
}
function change(){
  const big=$('#base').value==='540'
  for(const o of wide)o.visible=big
  for(const o of ring)o.visible=!big
  shadow.scale.setScalar(big ? 1.35 : 1)
  const style=$('#style').value
  for(const {shelf,designs} of shelves){
    shelf.visible=style!=='none'
    if (shelf.visible) shelf.geometry=designs[style]
  }
  draw()
}
window.onresize=resize
$('button').onclick=home
$('#base').onchange=change
$('#style').onchange=change
home();resize();change()
