# CIRVALT ONE · visualizador

O arquivo `../dist/index.html` é um build autônomo (idêntico ao HTML offline original): o motor Babylon.js está incorporado, sem CDN, servidor, bibliotecas externas ou arquivos auxiliares durante a execução.

## Gerar novamente

```sh
npm ci
npm run build
```

O build usa `renderer-babylon.js` (Babylon.js 9.40.0), agrupa peças repetidas com thin instances e inclui `renderer-fallback.js`. Em navegadores com WebGL, tenta WebGL 2 e depois WebGL 1; quando não há WebGL ou instancing, usa o renderizador Canvas 2D de compatibilidade. Isso amplia a cobertura, mas não promete suporte se JavaScript e Canvas também estiverem desativados.

No Android, baixe `../dist/index.html` e abra o arquivo no Chrome ou Firefox, em vez de usar a prévia de anexos do app.
