/* Optional static production build; FastAPI and all API contracts stay the same. */
const fs = require('node:fs/promises');
const path = require('node:path');
const {createRequire} = require('node:module');
const {gzipSync} = require('node:zlib');
const tools = createRequire(path.join(__dirname, 'frontend/package.json'));
const {build} = tools('esbuild');
const root = path.resolve(__dirname, '../apps/web');
const out = path.join(root, 'dist');
async function main() {
  await fs.mkdir(out, {recursive:true});
  // Build known entrypoints only. Feature scripts remain separate and lazy.
  const result = await build({entryPoints:['client.js','boot.js','simulator.js','simulator-scenarios.js','style.css'].map(name => path.join(root,name)),
    outdir:out, bundle:true, minify:true, target:['es2022'], format:'iife', platform:'browser',
    external:['*.woff2','*.webp'], legalComments:'eof', metafile:true});
  let html = await fs.readFile(path.join(root, 'index.html'), 'utf8');
  // Default-language content is real HTML at first paint and remains available without JS.
  html = html.replace(/(<([\w-]+)\b[^>]*\bdata-vi="([^"]*)"[^>]*>)([^<]*)(<\/\2>)/g,
    (_, open, tag, vi, content, close) => open + vi + close);
  await fs.writeFile(path.join(out,'index.html'),html);
  await fs.cp(path.join(root,'media'),path.join(out,'media'),{recursive:true});
  const outputs = [];
  for (const name of ['client.js','boot.js','simulator.js','simulator-scenarios.js','style.css','index.html']) {
    const data = await fs.readFile(path.join(out,name));
    outputs.push({name,bytes:data.length,gzip_bytes:gzipSync(data).length});
  }
  await fs.mkdir(path.resolve(__dirname,'../local/design-system-review'),{recursive:true});
  await fs.writeFile(path.resolve(__dirname,'../local/design-system-review/build.json'),JSON.stringify({outputs,metafile:result.metafile},null,2));
  console.log(JSON.stringify({built:out,outputs}));
}
main().catch(error=>{console.error(error);process.exitCode=1;});
