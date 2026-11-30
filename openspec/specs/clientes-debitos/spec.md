# clientes-debitos Specification

## Purpose

Permitir ao Financeiro registrar clientes devedores e os valores que eles devem à marcenaria, com previsão de pagamento e situação, para prever entradas futuras de caixa e identificar recebimentos atrasados (RF04, RF05, RF07, RN-D04).

## Requirements

### Requirement: Cadastro de cliente
O sistema SHALL permitir cadastrar, listar e editar clientes informando o nome, que é obrigatório e não pode ser vazio. Clientes não têm acesso ao sistema.

#### Scenario: Cadastrar cliente
- **WHEN** o Financeiro cadastra o cliente "Móveis Silva"
- **THEN** o cliente é registrado com identificador único e fica disponível para vincular débitos

#### Scenario: Nome vazio
- **WHEN** o Financeiro tenta salvar um cliente sem nome
- **THEN** o sistema impede o salvamento

#### Scenario: Editar nome
- **WHEN** o Financeiro altera o nome de um cliente existente
- **THEN** o novo nome passa a aparecer em todos os débitos vinculados a ele

### Requirement: Exclusão de cliente protegida
O sistema SHALL excluir um cliente somente após confirmação e somente se ele não possuir débitos vinculados. A exclusão de cliente com débitos MUST ser recusada.

#### Scenario: Excluir cliente sem débitos
- **WHEN** o Financeiro confirma a exclusão de um cliente sem débitos
- **THEN** o cliente é removido

#### Scenario: Excluir cliente com débitos
- **WHEN** o Financeiro tenta excluir um cliente que possui ao menos um débito
- **THEN** o sistema recusa a exclusão, informa o motivo e o cliente e seus débitos permanecem

### Requirement: Cadastro de débito a receber
O sistema SHALL permitir cadastrar um débito informando cliente existente, descrição, valor maior que zero com até duas casas decimais e data prevista de pagamento. Todo débito MUST pertencer a exatamente um cliente e começa com situação PENDENTE.

#### Scenario: Cadastrar débito válido (CT-02)
- **WHEN** o Financeiro cadastra para o cliente "Móveis Silva" o débito "Armário planejado" de 4000,00 com previsão 2026-12-10
- **THEN** o débito é registrado como PENDENTE, vinculado ao cliente e associado ao mês 2026-12

#### Scenario: Cliente inexistente
- **WHEN** o Financeiro tenta cadastrar um débito para um cliente que não existe
- **THEN** o sistema rejeita o cadastro

#### Scenario: Campos inválidos
- **WHEN** o Financeiro tenta salvar um débito sem descrição, sem data prevista, com valor zero, negativo ou com mais de duas casas decimais
- **THEN** o sistema impede o salvamento e indica o campo inválido

### Requirement: Débito associado ao mês da previsão
Cada débito SHALL pertencer ao mês (AAAA-MM) de sua data prevista de pagamento para fins de consulta e consolidação.

#### Scenario: Mudança de previsão
- **WHEN** a previsão de um débito é alterada de 2026-12-10 para 2027-01-05
- **THEN** o débito deixa de constar em 2026-12 e passa a constar em 2027-01

### Requirement: Consulta de débitos
O sistema SHALL listar os débitos de um mês selecionado, exibindo cliente, descrição, valor, data prevista, situação e indicação de atraso, podendo filtrar por cliente ou situação.

#### Scenario: Consulta por mês
- **WHEN** o Financeiro consulta os débitos de 2026-12
- **THEN** são listados todos e somente os débitos com previsão de pagamento em 2026-12

#### Scenario: Filtrar por cliente
- **WHEN** o Financeiro filtra os débitos pelo cliente "Móveis Silva"
- **THEN** são listados apenas os débitos desse cliente

### Requirement: Atualização da situação do débito
O sistema SHALL permitir alterar a situação de um débito entre PENDENTE e RECEBIDO. Nenhuma outra situação é aceita nesta versão.

#### Scenario: Marcar como recebido (CT-03)
- **WHEN** o Financeiro altera um débito de PENDENTE para RECEBIDO
- **THEN** a situação é atualizada e passa a ser refletida imediatamente na consulta e no resumo mensal

#### Scenario: Desfazer recebimento
- **WHEN** o Financeiro altera um débito de RECEBIDO para PENDENTE
- **THEN** a situação volta a PENDENTE

#### Scenario: Situação inválida
- **WHEN** é solicitada a situação "PARCIAL" ou qualquer valor diferente de PENDENTE e RECEBIDO
- **THEN** o sistema rejeita a alteração

### Requirement: Edição e exclusão de débito
O sistema SHALL permitir editar cliente, descrição, valor e data prevista de um débito com as mesmas validações do cadastro, e excluí-lo somente após confirmação explícita.

#### Scenario: Editar valor do débito
- **WHEN** o Financeiro altera o valor de um débito e salva
- **THEN** o novo valor é refletido na consulta e no resumo do mês

#### Scenario: Excluir débito com confirmação
- **WHEN** o Financeiro solicita a exclusão de um débito e confirma
- **THEN** o débito é removido e deixa de compor o resumo

#### Scenario: Exclusão de débito cancelada (DEF-03)
- **WHEN** o Financeiro solicita a exclusão de um débito e cancela
- **THEN** o débito permanece inalterado

### Requirement: Sinalização de débito atrasado
O sistema SHALL considerar atrasado todo débito com situação PENDENTE cuja data prevista de pagamento seja anterior à data atual. A indicação é calculada e MUST NOT alterar a situação armazenada.

#### Scenario: Débito pendente vencido
- **WHEN** um débito PENDENTE tem previsão 2026-11-10 e a data atual é 2026-11-28
- **THEN** o débito é indicado como atrasado e sua situação continua PENDENTE

#### Scenario: Débito recebido vencido
- **WHEN** um débito RECEBIDO tem previsão anterior à data atual
- **THEN** o débito não é indicado como atrasado

#### Scenario: Vencimento hoje
- **WHEN** um débito PENDENTE tem previsão igual à data atual
- **THEN** o débito não é indicado como atrasado

### Requirement: Consulta de débitos atrasados de todos os meses
O sistema SHALL listar todos os débitos atrasados, isto é, com situação PENDENTE e previsão de pagamento anterior à data atual, de qualquer mês, ordenados pela previsão (mais antiga primeiro). O filtro por cliente MAY ser aplicado. A consulta é exclusiva do perfil FINANCEIRO.

#### Scenario: Atraso de mês anterior
- **WHEN** existe um débito PENDENTE com previsão em 10/10/2026, hoje é 28/11/2026, e a consulta de atrasados é feita
- **THEN** o débito aparece na lista, mesmo sem nenhum mês selecionado

#### Scenario: Recebido não aparece
- **WHEN** um débito com previsão vencida está com situação RECEBIDO
- **THEN** ele não aparece na consulta de atrasados

#### Scenario: CEO não consulta
- **WHEN** um usuário CEO solicita a consulta de atrasados
- **THEN** o sistema recusa com acesso negado

### Requirement: Aviso geral de atraso na tela de débitos
A tela de débitos SHALL exibir, independentemente do mês selecionado, a quantidade e o valor total de todos os débitos atrasados. Junto ao aviso SHALL haver o botão "Ver atrasados", que aplica o filtro de situação "Atrasado"; esse filtro ignora o mês selecionado. Com o filtro já aplicado, o botão MUST NOT aparecer.

#### Scenario: Aviso com outro mês selecionado
- **WHEN** há um débito atrasado de outubro e a tela mostra dezembro
- **THEN** o aviso informa 1 débito em atraso e o valor total dele

#### Scenario: Filtro Atrasado
- **WHEN** o usuário escolhe a situação "Atrasado"
- **THEN** a lista mostra todos os débitos atrasados de qualquer mês, e o seletor de mês fica desabilitado

#### Scenario: Ver atrasados
- **WHEN** a tela mostra dezembro e o usuário clica em "Ver atrasados"
- **THEN** a lista mostra os atrasados de todos os meses, o seletor de mês fica desabilitado e o botão some
