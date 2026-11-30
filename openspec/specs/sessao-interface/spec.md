# sessao-interface Specification

## Purpose

Definir como a interface web mantém a sessão do usuário no navegador: entrada, permanência ao recarregar ou abrir nova aba, saída e expiração, sem expor o token a scripts da página nem à URL.

## Requirements

### Requirement: Login pela página de entrada
A interface SHALL oferecer uma página de entrada com login e senha. Com credenciais válidas, ela MUST abrir a interface já autenticada. Com credenciais inválidas, MUST mostrar de novo a página com a mensagem genérica "Login ou senha inválidos.", sem dizer qual campo está errado.

#### Scenario: Entrada válida
- **WHEN** o usuário informa `financeiro` / `financeiro123` na página de entrada
- **THEN** o navegador é levado à interface, que mostra o menu do perfil Financeiro

#### Scenario: Entrada inválida
- **WHEN** o usuário informa uma senha incorreta
- **THEN** a página de entrada é exibida novamente com "Login ou senha inválidos." e o login digitado preservado

### Requirement: Interface exige sessão
Toda abertura da interface sem sessão válida SHALL levar à página de entrada antes de exibir qualquer dado financeiro.

#### Scenario: Acesso direto sem sessão
- **WHEN** um navegador sem sessão abre o endereço da interface
- **THEN** é redirecionado para a página de entrada

### Requirement: Sessão persiste ao recarregar
Enquanto a sessão estiver válida na API, recarregar a página ou abrir a interface em outra aba do mesmo navegador SHALL manter o usuário autenticado, sem pedir login de novo.

#### Scenario: Recarregar a página
- **WHEN** o usuário autenticado recarrega a página (F5)
- **THEN** continua autenticado, com o mesmo perfil e menu

#### Scenario: Nova aba
- **WHEN** o usuário autenticado abre o endereço da interface em outra aba
- **THEN** a nova aba abre autenticada

### Requirement: Token inacessível a scripts e fora da URL
O identificador da sessão no navegador MUST NOT ser legível por JavaScript da página e MUST NOT aparecer na URL nem no histórico do navegador.

#### Scenario: Leitura por script
- **WHEN** um script da página lê `document.cookie`
- **THEN** o identificador da sessão não está presente

#### Scenario: URL após o login
- **WHEN** o login é concluído
- **THEN** a URL exibida não contém o token

### Requirement: Saída encerra a sessão no navegador e na API
A ação "Sair" SHALL invalidar a sessão na API, remover a sessão do navegador e levar à página de entrada.

#### Scenario: Sair e recarregar
- **WHEN** o usuário clica em "Sair" e depois recarrega a página
- **THEN** vê a página de entrada, e o token antigo é rejeitado pela API

### Requirement: Sessão expirada volta à entrada
Quando a API recusar a sessão por expiração ou invalidação, a interface SHALL parar de exibir dados e oferecer o retorno à página de entrada, com uma mensagem em pt-BR.

#### Scenario: Sessão expirada durante o uso
- **WHEN** a API responde 401 a uma operação da interface
- **THEN** a interface informa que a sessão expirou e oferece "Entrar novamente", que leva à página de entrada
