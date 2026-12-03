# Apps Android CIRVALT ONE

O mesmo projeto Gradle entrega dois APKs de demonstração, com flavors separados:

- `mobileDebug`: preview CameraX, captura local e transmissão WebSocket para notebook configurado pela pessoa usuária. Pacote `org.cirvalt.one.mobile`.
- `adminDebug`: tela de aprovação demonstrativa, conexão MQTT de leitura e teste autenticado de `/api/state` do notebook. Pacote `org.cirvalt.one.admin`; remove permissão de câmera e mantém internet para as integrações.

## Compilar no GitHub Codespaces

Abra o repositório `AsafeTork/cirvalt-one` em um Codespace e rode:

```sh
./android/build-apks.sh
```

O script compila ambos os APKs debug e copia os artefatos para `apks/`. Não são assinados para distribuição Play Store. O artefato deve ser revisado antes de instalar.

## Limitações importantes

O Admin assina `cirvalt/v1/{station}/#` (QoS 1), limita mensagens a 4 KiB e não publica comandos. Credenciais e token são cifrados com chave do Android Keystore; endereço/ID ficam em preferências locais. TLS é o padrão; `tcp://` só deve ser usado na LAN controlada. O notebook CORE precisa assinar o mesmo broker; o envio de telemetria do notebook à internet ainda não está ligado. O Admin é voltado a monitoramento operacional, sem aprovação manual de usuários. O app mobile ONE mantém `unknown` sem modelo ONNX. Nenhum APK envia comando de servo.
