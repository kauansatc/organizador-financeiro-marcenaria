# Spec Delta

## Purpose

Padronizar o comportamento observável das telas que listam e editam registros (lançamentos, débitos e clientes), para que fiquem legíveis em telas comuns de escritório e deem retorno claro sobre erros e ações destrutivas.

## ADDED Requirements

### Requirement: Linha de registro em uma única faixa
Em largura de 1366px, cada registro listado SHALL ocupar uma única faixa horizontal: informações à esquerda (descrição, dados secundários, valor e situação) e ações à direita, sem que nenhuma ação quebre para uma segunda linha.

#### Scenario: Débito a 1366px
- **WHEN** a lista de débitos é exibida numa janela de 1366×900
- **THEN** a descrição, o valor, a situação e todas as ações de cada débito aparecem na mesma faixa

#### Scenario: Tela estreita
- **WHEN** a lista é exibida numa janela de 390px de largura
- **THEN** os elementos podem empilhar, mas todas as ações continuam visíveis e utilizáveis

### Requirement: Ações secundárias agrupadas
Cada registro SHALL expor no máximo uma ação principal visível e reunir editar e excluir num menu "Mais ações". Nos débitos, a ação principal é marcar como recebido ou como pendente.

#### Scenario: Menu de um débito
- **WHEN** o usuário abre "Mais ações" de um débito
- **THEN** vê as opções "Editar" e "Excluir"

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
