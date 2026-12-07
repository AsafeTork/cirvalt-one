# Acesso ao notebook CIRVALT P01

O notebook cirvalt-p01 foi instalado no USB do projeto e está acessível por
SSH na rede local usando uma chave Ed25519. O serviço SSH inicia no boot.

## Nome e rede

- Hostname: cirvalt-p01
- Nome mDNS: cirvalt-p01.local (quando a rede permite DNS-SD/mDNS)
- Usuário: cirvalt
- Serviço CORE: http://cirvalt-p01.local:8088/healthz

Não use um IP fixo: DHCP pode mudar o endereço quando o notebook troca de Wi-Fi.
O hostname mDNS continua sendo o identificador estável dentro da mesma rede.
O notebook inicia também sem Wi-Fi e mantém o CORE local; sem qualquer enlace,
outros dispositivos não conseguem alcançá-lo.

## Acesso remoto

A chave pública de desenvolvimento está em /home/cirvalt/.ssh/authorized_keys.
A chave privada não deve ser copiada para o repositório nem compartilhada em
mensagens. A conexão SSH é destinada à LAN ou VPN privada; não encaminhe a
porta 22 no roteador.

### Estado verificado em 2026-12-06

- `cirvalt-p01.local` resolveu para um endereço privado da LAN e as portas 22
  (Dropbear SSH) e 8088 (CORE) responderam.
- `GET /healthz` no CORE retornou HTTP 200.
- O P01 aceitou por SSH a identidade Ed25519 de manutenção. A chave privada
  fica em `/home/tork/.ssh/cirvalt-p01` (modo `0600`), fora do repositório; a
  pública fica no arquivo `.pub`, fingerprint
  `SHA256:fdE/ZMFiKqnhnOMXl7FCF0GsdvGOBrYeVbvwOAeabA4`.
- A versão servida em `/opt/cirvalt-core/web/station.html` foi atualizada. A
  identificação `· P01 · PROJETO ACADÊMICO` fica uma vez ao lado da marca no
  topo esquerdo; a etiqueta visível duplicada `ESTAÇÃO P01` foi removida.
  Firefox em modo kiosk foi recarregado.
- O SliTaz não tinha `xset`; foram instalados `xorg-xset 1.2.4` e `xdotool`
  pelo mirror configurado. No X display `:0`, `xset -q` confirmou timeout de
  protetor de tela `0` e DPMS desativado.
- A persistência está em
  `/home/cirvalt/.config/lxsession/LXDE/autostart`, com o comando
  `xset s off -dpms s noblank`, para reaplicar no início de cada sessão LXDE.
- Regressão R47 atualizada: 40 aprovados, 0 falhas e 11 pendências de validação
  física com `--browser --platform-integration`. G18/U18 passaram; M12 passou na
  integração PostgreSQL/Core, mas ensaios físicos continuam separados.
- Em 2026-12-06, integração PostgreSQL Platform ↔ Core encontrou e corrigiu a
  ordem da reserva da sessão: o código agora cria a sessão antes de gravar sua
  referência estrangeira no código consumido, dentro da mesma transação.
  Atualizado `/opt/cirvalt-core/server.py`, SHA-256
  `2006dd57ce54de04ea199b15de1a25cd7854ad2d68dabd6df460e378abd758fb`; backup
  anterior em `/opt/cirvalt-core/server.py.pre-20261206`. O serviço reiniciou e
  `/healthz` respondeu 200. Fluxo com código sintético não emitido retornou o
  estado esperado; nenhuma sessão física foi criada.

O IP retornado pelo mDNS é dinâmico e não deve ser registrado como endereço
permanente. A manutenção usa
`ssh -i /home/tork/.ssh/cirvalt-p01 cirvalt@cirvalt-p01.local`; valide a
identidade do servidor antes de operações futuras. A chave privada permanece
somente no computador operador, fora do Git.

O cadastro temporário da chave foi feito por HTTP na LAN. O auxiliar escutava
somente a interface privada, servia a chave pública e foi encerrado depois da
validação SSH. Ele não alterou senha nem transmitiu a chave privada.

Conta local cirvalt inicia sem senha e o doas está configurado para permitir
administração sem senha ao grupo wheel, conforme solicitação do proprietário.
O login direto da conta root está bloqueado. Essas decisões deixam o acesso
físico ao notebook sem barreira de senha; o USB deve permanecer sob controle
do proprietário.

Para revogar o acesso por chave, remova a chave correspondente de
/home/cirvalt/.ssh/authorized_keys. Para voltar a exigir senha, configure uma
senha para cirvalt e remova a regra nopass de /etc/doas.conf.
