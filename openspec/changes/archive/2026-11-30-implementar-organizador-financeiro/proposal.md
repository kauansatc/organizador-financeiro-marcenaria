# Proposal

## Why

A marcenaria não tem previsibilidade de caixa: custos fixos, custos variáveis, despesas variadas e débitos de clientes não são organizados por mês (Etapa 1). As Etapas 2 a 5 especificaram requisitos, domínio e arquitetura, e a Etapa 7 descreve um plano de testes (CT-01..CT-05, DEF-01..DEF-03) que pressupõe um sistema funcionando. Esta change implementa esse sistema (Etapa 6) e o deixa pronto para a Etapa 8, em que cada integrante precisa explicar e alterar uma parte do código ao vivo.

## What Changes

- Aplicação web interna em camadas (Etapa 5): API FastAPI (aplicação/domínio/persistência) + interface Streamlit (apresentação), persistência em SQLite.
- Autenticação por login/senha com dois perfis: **Financeiro** (cadastra, edita, exclui) e **CEO** (consulta apenas resumo mensal e lucro esperado). Usuários criados por script de seed, sem tela de gestão.
- Cadastro, consulta por mês/categoria, edição e exclusão (com confirmação) de custos fixos, custos variáveis e despesas variadas.
- Cadastro mínimo de clientes (criar, listar, editar; exclusão bloqueada se houver débitos) e cadastro de débitos a receber com atualização de situação PENDENTE ↔ RECEBIDO.
- Sinalização de débito atrasado (PENDENTE com previsão de pagamento anterior a hoje), calculada, sem novo status.
- Resumo mensal calculado (sem tabela) com totais por categoria, recebimentos previstos (com divisão recebido/pendente) e lucro esperado.
- Fórmula **provisória** do lucro esperado: `recebimentos previstos − custos fixos − custos variáveis − despesas variadas`, isolada em um único componente para troca após validação.
- Testes automatizados (unidade, integração, sistema) cobrindo CT-01..CT-05 e regressões DEF-01..DEF-03; README com execução e demonstração.

**Fora desta versão**: pagamentos parciais, novos status de débito, integrações externas, importação automática, outras categorias de receita/despesa, gestão de usuários pela interface.

**Pendências registradas** (não bloqueiam a implementação): validação formal da fórmula do lucro com Financeiro/CEO/professor (B01, RN02); tratamento de pagamentos parciais (B12, RN03).

## Capabilities

### New Capabilities
- `autenticacao`: login, sessão e autorização por perfil (Financeiro, CEO) sobre as operações do sistema.
- `despesas`: ciclo de vida dos lançamentos de despesa (custo fixo, custo variável, despesa variada) organizados por mês de referência.
- `clientes-debitos`: cadastro de clientes e ciclo de vida dos débitos a receber, incluindo situação e sinalização de atraso.
- `consolidacao-mensal`: resumo mensal derivado dos lançamentos e débitos e cálculo do lucro esperado.

### Modified Capabilities
<!-- Nenhuma: projeto sem specs existentes. -->

## Impact

- Repositório greenfield: cria todo o código-fonte, dependências Python (FastAPI, Uvicorn, SQLAlchemy, Streamlit, bcrypt, pytest, httpx), banco SQLite local e scripts de execução/seed.
- Nenhum sistema externo é afetado (RN04, RN05).
- Documentação em `docs/` não é alterada; divergências entre o implementado e as etapas (ex.: `valor >= 0` em despesas, CEO restrito a resumo/lucro) ficam registradas em `design.md` para o relatório final.
