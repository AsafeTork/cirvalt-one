# CORE · estação e operação local

**ID do domínio:** `CV-P01-CORE-949dd95b-607b-441d-9136-03a0e1c6cf36`

CORE roda no notebook local. É responsável por reserva de sessão, estado do ciclo, fila durável offline, recebimento dos sinais, política de segurança de operação e coordenação do ESP32. Não hospeda conta ou ranking.

## Organização

- `modules/station/runtime/`: aplicação HTTP local, armazenamento SQLite/WAL e fluxo de sessão/ciclo.
- `modules/camera/android/`: captura no cliente Android do produto. O firmware mantém a estrutura `CORE/firmware/esp32/` exigida pelo fluxo Arduino/Wokwi; ele é código de responsabilidade CORE e leva ID de módulo, mas a raiz do toolchain é mantida. Segredos reais ficam fora do Git.
- `modules/station/tests/`: contratos locais e recuperação.
- `CORE/legacy/core/`: lançadores de compatibilidade da instalação já documentada; encaminham à implementação CORE.

## Contrato

Código é temporário, de uso único e reserva uma sessão. Reinício/rede ausente não transforma estado desconhecido em pronto. O sistema não confirma coleta sem ACK/sensor e não aciona atuador sem limites/intertravamentos. App e ESP32 podem ficar indisponíveis sem perder evento local já confirmado.

## Modularização interna

Arquivos extensos são divididos por seções `CIRVALT-ID` estáveis: configuração, persistência, protocolo, ciclo, API/estado, e entrada de processo. Extraia para arquivo menor quando isso reduzir importação lateral ou facilitar teste; mantenha o identificador no módulo que possuir a regra.
