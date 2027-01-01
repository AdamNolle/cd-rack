import { build } from 'esbuild'
import { mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs'

const stl = {}
for (const dir of ['../stl', '../prototype/ring540', '../prototype/bluray', '../mk3s/stl', '../mk3s/labeled/stl']) {
  const prefix = dir === '../mk3s/stl' ? 'light_' : dir === '../mk3s/labeled/stl' ? 'labeled_' : ''
  for (const name of readdirSync(dir).sort()) {
    if (!name.endsWith('.stl') || name.includes('coupon')) continue
    stl[prefix + name.slice(0,-4)] = readFileSync(dir + '/' + name, 'base64')
  }
}
mkdirSync('build', { recursive:true })
writeFileSync('build/viewer-assets.json', JSON.stringify({stl}))
const result = await build({entryPoints:['viewer.js'], bundle:true, minify:true, write:false})
const code = result.outputFiles[0].text
const font = readFileSync('fonts/instrument-serif.woff2', 'base64')
const licenses = ['node_modules/three/LICENSE','fonts/OFL-InstrumentSerif.txt']
  .map(file => readFileSync(file,'utf8').trimEnd()).join('\n\n')
const html=`<!doctype html><html lang="en"><meta charset=utf-8><meta name="viewport" content="width=device-width,initial-scale=1"><title>Empty disc rack · 3D</title>
<style>@font-face{font-family:Instrument;src:url(data:font/woff2;base64,${font})}*{box-sizing:border-box}body{margin:0;color:#0e2960;background:#eef3fb;font:15px -apple-system,Arial,sans-serif}main{height:100dvh}canvas{display:block;cursor:grab}canvas:active{cursor:grabbing}header,aside,footer{position:fixed}header{top:4%;left:4%;pointer-events:none}h1{font:normal clamp(38px,4vw,76px)/1 Instrument;margin:0 0 12px}aside{right:4%;top:5%;display:flex;gap:14px;align-items:center}select,button{max-width:43vw;font:inherit;color:inherit;padding:10px 13px;border-radius:8px;border:1px solid #adbedb;background:#f7faff;cursor:pointer}footer{left:4%;bottom:4%;font-size:14px;pointer-events:none} @media(max-width:1050px){main{height:calc(100dvh - 148px);margin-top:70px}aside{top:auto;bottom:20px;right:0;width:100%;justify-content:center;gap:6px;font-size:13px;flex-wrap:wrap}header{top:14px;width:92%;display:flex;justify-content:space-between;align-items:center;font-size:12px}h1{margin:0;font-size:32px}footer{display:none}}</style>
<main><canvas aria-label="Empty modular disc rack"></canvas></main>
<header><h1>Disc rack</h1>6 sections &nbsp; / &nbsp; 48 rows</header>
<aside><select id="base" aria-label="Base diameter"><option value="400">400 mm base</option><option value="540">540 mm prototype</option></select><select id="style" aria-label="Shelves"><option value="labeled">Engraved shelves</option><option value="original">Original shelves</option><option value="light">Lighter shelves</option><option value="none">No shelves</option></select><button>Reset view</button></aside>
<footer>Drag to rotate &nbsp; · &nbsp; Scroll to zoom &nbsp; · &nbsp; Shift-drag to pan</footer>
<!--
${licenses}
-->
<script>${code.replaceAll('</script','<\\/script')}</script></html>`
writeFileSync('../renders/empty-rack.html', html+'\n')
