# Apps Android CIRVALT ONE P01

O projeto Gradle contém duas variantes de demonstração:

- `mobileDebug`: app de câmera com captura/preview e transmissão de quadros ao endereço local configurado. A integração com o CORE reconstruído será revista depois; este app ainda não deve ser tratado como cliente operacional completo.
- `adminDebug`: app separado para monitoramento e configuração experimental de conexões locais.

Os APKs são builds `debug`; não estão assinados para distribuição na Play Store. Compile por `./android/build-apks.sh` em ambiente de desenvolvimento com Android SDK configurado.

O script de build também pode ser executado em um Codespace do repositório. A execução não conecta o notebook nem a placa física.

## Limites confirmados

- Não existe fluxo implementado de criação de conta, ranking, pontos ou código de acesso no app atual.
- Não afirmar que a inferência roda no telefone. O modelo de classificação está sendo desenvolvido separadamente e a integração será avaliada depois.
- A variante Admin atual é uma base técnica, não cobre ainda todo o gerenciamento de usuários/dados/ranking nem o fluxo completo de status descrito em [`../specifications/P01_ESPECIFICACAO.md`](../specifications/P01_ESPECIFICACAO.md).
- O app mobile pode transmitir imagens para o notebook configurado; uso com dados reais depende de autenticação, proteção de transporte, consentimento/finalidade e retenção definidos.
- Nenhum APK atual confirma depósito ou concede pontos. Isso depende do ciclo físico confirmado e da política versionada.

Consulte [`../specifications/ARQUITETURA_CORE.md`](../specifications/ARQUITETURA_CORE.md) para os contratos que o app e Admin deverão adotar.
