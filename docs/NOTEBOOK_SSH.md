# Acesso de desenvolvimento ao notebook P01

O ambiente desta sessão não tem alias SSH, chave autorizada, conexão local com o notebook nem Codespace ativo. Não é possível abrir uma sessão remota até que o notebook do projeto ofereça um acesso autorizado. Nunca publique a chave privada, senha, token do CORE ou porta de SSH na internet.

## Preparação no notebook Linux

1. Confirme que é o notebook dedicado ao projeto e que a conta Linux pode usar SSH.
2. Instale/ative `openssh-server` pelo gerenciador da distribuição e mantenha o firewall limitado à rede privada do projeto.
3. Crie um usuário Linux específico para trabalho remoto, sem acesso `sudo` por padrão, e cadastre somente uma chave pública autorizada.
4. Prefira autenticação por chave Ed25519, desative login SSH por senha somente depois de validar a chave, e mantenha o serviço acessível apenas via LAN confiável ou VPN administrada pelo proprietário. Não exponha a porta 22 no roteador.
5. Forneça ao operador do projeto o endereço privado/hostname, usuário e fingerprint da chave do servidor por canal privado. Credenciais devem ficar fora do Git.

Antes de executar qualquer comando remoto, confirmar hostname, distribuição, diretório do repositório P01 e estado Git. Não alterar, instalar ou reiniciar serviços do notebook sem instrução explícita associada à ação.

## Alternativa Codespaces

Um Codespace associado a `AsafeTork/cirvalt-one` também permite terminal remoto, mas não representa nem conecta o hardware físico. A consulta à conta GitHub nesta sessão não encontrou Codespaces ativos.
