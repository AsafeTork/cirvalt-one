# Apps Android CIRVALT ONE

O mesmo projeto Gradle entrega dois APKs de demonstração, com flavors separados:

- `mobileDebug`: preview CameraX, captura local e transmissão WebSocket para notebook configurado pela pessoa usuária. Pacote `org.cirvalt.one.mobile`.
- `adminDebug`: tela de aprovação demonstrativa e formulário de conexão notebook/MQTT. Pacote `org.cirvalt.one.admin`; o manifesto do flavor remove as permissões de câmera e internet.

## Compilar no GitHub Codespaces

Abra o repositório `AsafeTork/cirvalt-one` em um Codespace e rode:

```sh
./android/build-apks.sh
```

O script compila ambos os APKs debug e copia os artefatos para `apks/`. Não são assinados para distribuição Play Store. O artefato deve ser revisado antes de instalar.

## Limitações importantes

O app mobile mantém `unknown` se o modelo ONNX não estiver em `app/src/main/assets/`. O repositório não inclui pesos/modelo nem dados pessoais. A aprovação do Admin só altera o estado local de demonstração e não chama API. Campos de notebook e broker ainda não salvam nem conectam. Nenhum APK envia comando de servo; não usar em máquina física sem integração e validação de segurança.
