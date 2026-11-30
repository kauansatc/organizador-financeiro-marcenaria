# interface-registros Specification

## Purpose

Padronizar o comportamento observável das telas que listam e editam registros (lançamentos, débitos e clientes), para que fiquem legíveis em telas comuns de escritório e deem retorno claro sobre erros e ações destrutivas.

## Requirements

### Requirement: Edição em diálogo
A edição de um registro SHALL abrir um diálogo com os dados atuais preenchidos. Cancelar ou fechar o diálogo MUST NOT alterar o registro.

#### Scenario: Cancelar edição
- **WHEN** o usuário abre a edição, altera o valor e fecha o diálogo sem salvar
- **THEN** o registro permanece com o valor original

### Requirement: Validação lista todos os campos obrigatórios vazios
Ao salvar um formulário com mais de um campo obrigatório vazio, a interface SHALL informar todos eles de uma vez e MUST NOT enviar o pedido à API. As demais validações continuam vindo da API, com as mensagens dela.

#### Scenario: Categoria e valor vazios
- **WHEN** o usuário salva um novo lançamento sem categoria e sem valor
- **THEN** a interface informa numa única mensagem que categoria e valor são obrigatórios, e nada é gravado

#### Scenario: Valor negativo
- **WHEN** todos os campos obrigatórios estão preenchidos e o valor é negativo
- **THEN** a mensagem exibida é a da API ("O valor não pode ser negativo.")

### Requirement: Filtros alinhados
Os controles de filtro de uma página SHALL ter rótulos e campos alinhados na mesma linha horizontal.

#### Scenario: Filtros de débitos
- **WHEN** a página de débitos é exibida a 1366px
- **THEN** os rótulos "Mês da previsão", "Cliente" e "Situação" estão na mesma altura

### Requirement: Exclusão de cliente avisa a regra antes da confirmação
O diálogo de confirmação da exclusão de um cliente SHALL informar, antes da confirmação, que clientes com débitos cadastrados não podem ser excluídos.

#### Scenario: Diálogo de exclusão de cliente
- **WHEN** o usuário clica em excluir um cliente
- **THEN** o diálogo mostra o nome do cliente e a regra de que clientes com débitos não podem ser excluídos

### Requirement: Registros listados em tabela
Lançamentos, débitos e clientes SHALL ser listados numa tabela com uma linha por registro e colunas com cabeçalho. Valores SHALL aparecer em reais, alinhados à direita. Datas SHALL aparecer em DD/MM/AAAA. A situação do débito SHALL aparecer como texto: Pendente, Recebido ou Atrasado.

#### Scenario: Tabela de débitos
- **WHEN** a lista de débitos de dezembro é exibida
- **THEN** cada débito ocupa uma linha com as colunas Descrição, Cliente, Previsão, Valor e Situação, e o valor aparece como "R$ 750,00", alinhado à direita

#### Scenario: Tela estreita
- **WHEN** a tabela é exibida numa janela de 390px de largura
- **THEN** a tabela rola na horizontal e as ações continuam visíveis acima dela

### Requirement: Ações sobre as linhas selecionadas
O usuário SHALL selecionar uma ou mais linhas da tabela para agir sobre elas. Uma barra acima da tabela SHALL oferecer Editar e Excluir e, nos débitos, Marcar recebido ou Marcar pendente, conforme a situação. Sem linha selecionada, as ações MUST ficar desabilitadas.

#### Scenario: Nada selecionado
- **WHEN** a tabela de lançamentos é exibida sem linha selecionada
- **THEN** os botões Editar e Excluir aparecem desabilitados

#### Scenario: Débito pendente selecionado
- **WHEN** o usuário seleciona um débito pendente
- **THEN** a barra oferece Editar, Excluir e Marcar recebido, e não oferece Marcar pendente

#### Scenario: Excluir passa pela confirmação
- **WHEN** o usuário seleciona um lançamento e clica em Excluir
- **THEN** abre o diálogo de confirmação, e nada é excluído até ele confirmar

### Requirement: Ações em lote
Com várias linhas selecionadas, Editar MUST ficar desabilitado. Excluir SHALL valer para todas, com uma única confirmação que nomeia os registros. Marcar recebido SHALL valer só quando todas estiverem pendentes, e Marcar pendente só quando todas estiverem recebidas. Se parte de uma exclusão for recusada, a interface SHALL informar quais registros não foram excluídos e por quê.

#### Scenario: Várias linhas selecionadas
- **WHEN** o usuário seleciona dois lançamentos
- **THEN** Editar fica desabilitado, e Excluir abre uma confirmação que nomeia os dois; Cancelar não exclui nenhum

#### Scenario: Receber vários débitos
- **WHEN** o usuário seleciona dois débitos pendentes e clica em Marcar recebido
- **THEN** os dois passam a recebidos

#### Scenario: Seleção com situações diferentes
- **WHEN** o usuário seleciona um débito pendente e um recebido
- **THEN** Marcar recebido aparece desabilitado

#### Scenario: Exclusão em lote com recusa parcial
- **WHEN** o usuário exclui dois clientes e um deles tem débitos
- **THEN** o cliente sem débitos é excluído, e a interface informa que o outro não foi excluído e o motivo

### Requirement: Atalho para o mês atual
As telas de Lançamentos, Débitos e Resumo SHALL ter um botão "Mês atual" junto ao seletor de mês, que seleciona o mês corrente. O botão MUST ficar desabilitado quando o mês corrente já estiver selecionado. Na tela de Débitos, o botão também SHALL retirar o filtro de situação Atrasado.

#### Scenario: Voltar ao mês atual
- **WHEN** Lançamentos mostra outubro e o usuário clica em "Mês atual"
- **THEN** a lista passa a mostrar os lançamentos do mês corrente

#### Scenario: Já no mês atual
- **WHEN** o mês corrente está selecionado
- **THEN** o botão "Mês atual" aparece desabilitado

#### Scenario: Débitos com filtro Atrasado
- **WHEN** Débitos está com o filtro Atrasado e o usuário clica em "Mês atual"
- **THEN** o filtro Atrasado sai e a lista mostra os débitos do mês corrente
