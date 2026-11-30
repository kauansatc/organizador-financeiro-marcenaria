# autenticacao Specification

## Purpose

Restringir o acesso às informações financeiras da marcenaria a usuários autenticados e limitar cada operação ao perfil autorizado (Financeiro ou CEO), conforme RNF03 e B13.

## Requirements

### Requirement: Acesso exige autenticação
O sistema SHALL exigir login e senha válidos antes de exibir ou alterar qualquer informação financeira. Requisições sem sessão válida MUST ser rejeitadas sem revelar dados.

#### Scenario: Login com credenciais válidas
- **WHEN** um usuário cadastrado informa login e senha corretos
- **THEN** o sistema inicia uma sessão e identifica o perfil do usuário

#### Scenario: Login com credenciais inválidas
- **WHEN** o usuário informa login inexistente ou senha incorreta
- **THEN** o sistema recusa o acesso com mensagem genérica, sem indicar qual campo está errado

#### Scenario: Acesso sem sessão
- **WHEN** uma operação de consulta ou alteração é solicitada sem sessão válida
- **THEN** o sistema rejeita a operação e não retorna dados financeiros

### Requirement: Encerramento de sessão
O sistema SHALL permitir que o usuário encerre sua sessão; após o encerramento, novas operações MUST exigir novo login.

#### Scenario: Logout
- **WHEN** o usuário autenticado encerra a sessão
- **THEN** operações seguintes com a mesma sessão são rejeitadas

### Requirement: Senhas não são armazenadas em texto puro
O sistema MUST armazenar apenas um hash de senha resistente a força bruta; a senha original MUST NOT ser recuperável a partir dos dados persistidos.

#### Scenario: Senha persistida
- **WHEN** um usuário é criado com uma senha
- **THEN** o dado armazenado difere da senha informada e ainda permite validar o login correto

### Requirement: Permissões do perfil Financeiro
Usuários com perfil FINANCEIRO SHALL poder executar todas as operações do sistema: cadastrar, consultar, editar e excluir lançamentos, clientes e débitos, atualizar situação de débitos e consultar resumo mensal e lucro esperado.

#### Scenario: Financeiro cadastra lançamento
- **WHEN** um usuário FINANCEIRO autenticado cadastra um custo fixo válido
- **THEN** o cadastro é aceito

### Requirement: Permissões do perfil CEO
Usuários com perfil CEO SHALL poder consultar apenas o resumo mensal e o lucro esperado. Qualquer cadastro, edição, exclusão ou consulta detalhada de lançamentos, clientes ou débitos MUST ser negada a esse perfil.

#### Scenario: CEO consulta resumo
- **WHEN** um usuário CEO autenticado consulta o resumo de um mês
- **THEN** o sistema apresenta os totais e o lucro esperado do mês

#### Scenario: CEO tenta alterar dados
- **WHEN** um usuário CEO tenta cadastrar, editar ou excluir qualquer registro
- **THEN** o sistema nega a operação por falta de permissão e nada é alterado

#### Scenario: CEO tenta listar lançamentos detalhados
- **WHEN** um usuário CEO solicita a listagem de lançamentos, clientes ou débitos
- **THEN** o sistema nega a operação por falta de permissão

### Requirement: Usuários provisionados fora da interface
O sistema SHALL oferecer um mecanismo de provisionamento (fora da interface web) que crie usuários com nome, login único, senha e perfil FINANCEIRO ou CEO. A interface MUST NOT oferecer cadastro de usuários.

#### Scenario: Provisionamento inicial
- **WHEN** o mecanismo de provisionamento é executado em um banco vazio
- **THEN** passam a existir ao menos um usuário FINANCEIRO e um usuário CEO capazes de fazer login

#### Scenario: Login duplicado
- **WHEN** o provisionamento tenta criar um usuário com login já existente
- **THEN** o usuário não é duplicado
