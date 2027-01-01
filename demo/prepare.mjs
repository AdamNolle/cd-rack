import { build } from 'esbuild'
import { copyFileSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs'

mkdirSync('build', {recursive: true})
copyFileSync('node_modules/hyperframes/dist/vendor/npm/gsap@3.15.0/dist/gsap.min.js', 'build/gsap.js')
const files = (dir, ext) => Object.fromEntries(
  readdirSync(dir).filter(f => f.endsWith(ext)).sort().map(f =>
    [f.slice(0, -ext.length), readFileSync(dir + '/' + f, 'base64')]))
const stl = {...files('../stl', '.stl'), ...files('../prototype/ring540', '.stl'), ...files('../prototype/bluray', '.stl')}
const art = files('../renders/cd_artwork', '.jpg')
if (Object.keys(art).length !== 32) throw Error('Run scripts/generate_cd_artwork.py first')
writeFileSync('build/assets.json', JSON.stringify({stl, art}))
await build({entryPoints: ['film.js'], bundle: true, minify: true, outfile: 'build/film.js'})
