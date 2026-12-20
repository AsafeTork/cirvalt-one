import { build } from 'esbuild';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';

const here = dirname(fileURLToPath(import.meta.url));
const project = resolve(here, '..');
const shell = await readFile(resolve(here, 'viewer-shell.html'), 'utf8');
const escapeInlineScript = (source) => source.replace(/<\/script/gi, '<\\/script');
const fallback = escapeInlineScript(await readFile(resolve(here, 'renderer-fallback.js'), 'utf8'));
const bundle = await build({
  entryPoints: [resolve(here, 'renderer-babylon.js')],
  bundle: true,
  minify: true,
  legalComments: 'none',
  format: 'iife',
  target: 'es2017',
  platform: 'browser',
  write: false,
});
let html = shell
  .replace('<script src="renderer-fallback.js"></script>', () => `<script>\n${fallback}\n</script>`)
  .replace('<script src="renderer.js"></script>', () => `<script>\n${escapeInlineScript(bundle.outputFiles[0].text)}\n</script>`);
const markup = html.replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi, '');
if (/<script\s+[^>]*\bsrc\s*=/i.test(markup) || /<(?:link|img|iframe)\s+[^>]*(?:href|src)\s*=/i.test(markup)) {
  throw new Error('O HTML final não pode depender de arquivos externos.');
}
await mkdir(resolve(project, 'dist'), { recursive: true });
await writeFile(resolve(project, 'dist/index.html'), html);
console.log(`Gerado: dist/index.html (${Buffer.byteLength(html)} bytes)`);
