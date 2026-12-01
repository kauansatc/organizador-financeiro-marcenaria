# Organizador Financeiro para Marcenaria

Sistema interno para organizar o fluxo de caixa mensal de uma marcenaria: custos fixos, custos variáveis, despesas variadas, débitos a receber de clientes e lucro esperado do mês. Todos os dados são lançados manualmente.

Trabalho final de Engenharia de Software (SATC, Prof. Lucas Castellan). Os documentos das etapas estão em [`docs/`](docs/), e o plano desta implementação (Etapa 6) está na change OpenSpec arquivada [`openspec/changes/archive/2026-11-30-implementar-organizador-financeiro/`](openspec/changes/archive/2026-11-30-implementar-organizador-financeiro/). As specs atuais de cada capacidade ficam em [`openspec/specs/`](openspec/specs/).

## Como executar

Pré-requisitos: Python **3.14 ou superior** e `make`.

```bash
make install     # cria o .venv e instala as dependências fixadas em requirements.txt
make seed-demo   # cria o banco data/organizador.db com usuários e dados de exemplo
make run         # sobe a API (porta 8000) e a interface (porta 8501)
```

Abra <http://localhost:8501> e entre com um dos usuários de demonstração:

| Login | Senha | Perfil | O que pode fazer |
|---|---|---|---|
| `financeiro` | `financeiro123` | Financeiro | Cadastrar, editar e excluir lançamentos, clientes e débitos; ver o resumo |
| `ceo` | `ceo123` | CEO | Ver apenas o resumo mensal e o lucro esperado |

Outros comandos:

| Comando | O que faz |
|---|---|
| `make seed` | Cria o esquema e os usuários que faltarem, sem apagar nada |
| `make seed-demo` | **Apaga o banco** e o recria com dados do mês corrente e do seguinte |
| `make api` / `make ui` | Sobe só a API ou só a interface |
| `make test` | Roda toda a suíte de testes |

- **Login e sessão:**
  - O login fica em `/entrar`, uma página simples servida pelo mesmo servidor da interface (`ui/servidor.py`). Ela grava o cookie `organizador_sessao` (HttpOnly, SameSite=Lax, válido por 8 h), que JavaScript não consegue ler e que nunca aparece na URL.
  - Recarregar a página ou abrir outra aba mantém o login. "Sair" passa por `/sair`, que encerra a sessão na API e apaga o cookie.
  - Rodar `streamlit run ui/app.py` direto abre a interface sem essas rotas: use `make ui`.
- **Visual:**
  - As cores e as fontes ficam no `[theme]` de `.streamlit/config.toml`.
  - A página `/entrar` repete as cores em `CORES`, no arquivo `ui/sessao_web.py`. Um teste confere que as duas listas são iguais e que o contraste de cada par é de pelo menos 4,5:1.
  - A fonte IBM Plex Sans (licença OFL) fica em `ui/static/fontes/` e é servida em `/fontes`. Nenhuma tela busca fontes na internet.
- **HTTPS:** com a interface atrás de HTTPS, defina `ORGANIZADOR_COOKIE_SEGURO=1` para marcar o cookie como `Secure`.
- **Senhas próprias:** defina `ORGANIZADOR_SENHA_FINANCEIRO` e `ORGANIZADOR_SENHA_CEO` antes do `make seed`. As senhas de demonstração servem apenas para uso local.
- **Outro banco:** `ORGANIZADOR_DB_URL` (por exemplo `sqlite:////tmp/teste.db`).
- **API em outro endereço:** `ORGANIZADOR_API_URL` (padrão `http://localhost:8000`).
- **Documentação interativa da API:** <http://localhost:8000/docs>.

## Arquitetura

Arquitetura em camadas, monolito modular (Etapa 5). Cada camada é uma pasta, e cada módulo da Etapa 5 é um arquivo:

```
 Apresentação   ui/                  Streamlit; fala com a API por HTTP, nunca com o banco
      |
      v  HTTP/JSON
 Aplicação      app/api/             rotas FastAPI, autenticação e permissão por perfil
                app/aplicacao/       um serviço por módulo da Etapa 5
      |
      v
 Domínio        app/dominio/         entidades e regras de negócio puras (sem banco, sem HTTP)
      |
      v
 Persistência   app/persistencia/    SQLAlchemy + SQLite; repositórios
```

| Módulo (Etapa 5 §4) | Serviço | Rotas | Tela |
|---|---|---|---|
| Autenticação e Acesso | `app/aplicacao/autenticacao.py` | `app/api/rotas_auth.py`, `app/api/deps.py` | `ui/sessao_web.py` (`/entrar`, `/sair`, cookie), `ui/app.py` (menu por perfil) |
| Despesas | `app/aplicacao/despesas.py` | `app/api/rotas_despesas.py` | `ui/paginas/lancamentos.py` |
| Clientes e Débitos | `app/aplicacao/clientes_debitos.py` | `app/api/rotas_clientes_debitos.py` | `ui/paginas/clientes_debitos.py` |
| Consolidação Mensal | `app/aplicacao/consolidacao.py` | `app/api/rotas_resumo.py` | `ui/paginas/resumo.py` |

Regras de negócio, todas em `app/dominio/`:

| Regra | Onde |
|---|---|
| Valores com centavos exatos, sem float (RNF06, DEF-02) | `dinheiro.py` |
| Despesa: campos obrigatórios, mês `AAAA-MM`, valor >= 0 (RF01–RF03, DEF-01) | `despesas.py` |
| Débito: valor > 0, situação PENDENTE/RECEBIDO, mês = mês da previsão, atraso (RF04, RF05, RN03) | `debitos.py` |
| Totais do mês (RF08, RN-D05) | `resumo.py` |
| **Lucro esperado** (RF09, RN02) | `lucro.py` |

## Onde alterar a fórmula do lucro

A fórmula foi aprovada pelo Financeiro e pelo CEO na aceitação final (backlog B01):

```
lucro esperado = recebimentos previstos − custos fixos − custos variáveis − despesas variadas
```

Ela fica só em [`app/dominio/lucro.py`](app/dominio/lucro.py): a função `calcular_lucro_esperado` e o texto `FORMULA_LUCRO`, que a tela mostra junto do valor. Para mudar a regra:

1. Edite a função e o texto em `lucro.py`.
2. Ajuste os testes de valor esperado em `tests/unit/test_resumo.py` e `tests/system/test_resumo_api.py`.
3. Rode `make test`.

Nenhuma tela, rota ou tabela precisa mudar (RNF07).

"Recebimentos previstos" soma **todos** os débitos com previsão no mês, recebidos ou não. Assim, marcar um débito como recebido não altera o lucro previsto. O resumo mostra à parte quanto já foi recebido, quanto está pendente e quanto está atrasado.

## Testes

```bash
make test
```

| Pasta | Nível (Etapa 7 §4) | O que cobre |
|---|---|---|
| `tests/unit/` | Unidade | Regras do domínio e formatação pt-BR |
| `tests/integration/` | Integração | Repositórios, CHECKs e chaves estrangeiras do SQLite, autenticação, seed |
| `tests/system/` | Sistema | API completa via `TestClient`, permissões, desempenho (RNF02) |
| `tests/ui/` | Interface | Telas com `AppTest` e a API simulada |

Os testes ligados ao plano da Etapa 7 levam o ID no nome:

| Caso | Teste |
|---|---|
| CT-01 | `tests/system/test_despesas_api.py::test_ct01_cadastrar_custo_fixo` |
| CT-02 | `tests/system/test_clientes_debitos_api.py::test_ct02_cadastrar_debito_cliente_existente` |
| CT-03 | `tests/system/test_clientes_debitos_api.py::test_ct03_marcar_recebido_e_desfazer`, `tests/system/test_resumo_api.py::test_ct03_situacao_reflete_no_resumo` |
| CT-04 | `tests/system/test_resumo_api.py::test_ct04_resumo_totais`, `tests/unit/test_resumo.py::test_ct04_...` |
| CT-05 | `tests/system/test_resumo_api.py::test_ct05_exclusao_recalcula_resumo` |
| DEF-01 | `tests/unit/test_despesas.py::test_def01_valor_negativo_rejeitado`, `tests/system/test_despesas_api.py::test_def01_valor_negativo_422` |
| DEF-02 | `tests/unit/test_dinheiro.py::test_def02_soma_sem_erro_de_arredondamento` |
| DEF-03 | `tests/ui/test_def03_cancelar_exclusao_lancamento.py`, `tests/ui/test_def03_cancelar_exclusao_debito.py` |

Para listar só esses testes: `.venv/bin/pytest -v -k "ct0 or def0"`.

## Divergências em relação aos documentos das etapas

Registre-as na seção "o que mudou" do relatório final (Etapa 8). O detalhe de cada uma está no [design.md](openspec/changes/archive/2026-11-30-implementar-organizador-financeiro/design.md).

| Documento | Previsto | Implementado | Motivo |
|---|---|---|---|
| Etapa 5 §6.1 | `valor DECIMAL(12,2)` | `INTEGER` em centavos, com `Decimal` no código | O SQLite não tem decimal exato; evita o erro de arredondamento do DEF-02 |
| Etapa 5 §6 | Tabelas `usuario`, `cliente`, `debito_a_receber`, `lancamento_despesa` | Mais a tabela `sessao` | Login com token e logout que invalida a sessão (RNF03) |
| Etapa 4 §6 | Três subclasses de `LancamentoDespesa` | Uma classe com o enum `Categoria` | As três têm os mesmos dados e regras; a tabela já era única (Etapa 5 §6) |
| Etapa 4 §5 / RNF03 | Permissões a definir | CEO vê só o resumo e o lucro; Financeiro faz todo o resto | Casos de uso da Etapa 4 |
| Etapa 2 §7 / RN02 | Fórmula do lucro a validar | Débitos previstos do mês entram como recebimentos | Aprovada pelo Financeiro e pelo CEO na aceitação final (B01) |
| Etapa 2 RN03 / B12 | Pagamento parcial e atraso a definir | Atraso calculado (pendente com previsão vencida); parcial fora desta versão | Atraso não exige mudar o modelo; parcial exigiria uma tabela nova |
| Etapa 5 §4 (Apresentação) | Login como tela da interface | Página `/entrar` fora do Streamlit e sessão em cookie HttpOnly | O Streamlit não grava cookies; sem isso, recarregar a página desconectava o usuário |
| — | Cadastro de cliente sem requisito próprio | Cadastro mínimo; exclusão bloqueada se houver débitos | O CT-02 exige "cliente existente" |

## Ferramentas para agentes de código

As skills do Streamlit e do FastAPI e o MCP do Streamlit estão em [`.agents/`](.agents/README.md).
