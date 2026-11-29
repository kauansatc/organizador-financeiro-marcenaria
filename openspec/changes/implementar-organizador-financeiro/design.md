# Design

## Context

O repositório está vazio (só `docs/` e `openspec/`). O material de base é `docs/steps/` (Etapas 1–5 e 7). A arquitetura, o domínio e o modelo de dados já foram definidos nas Etapas 4 e 5. A Etapa 7 descreve testes como já executados sobre um protótipo "FastAPI + Streamlit" em ambiente local, então o código precisa tornar aqueles casos (CT-01..05, DEF-01..03) verdadeiros e verificáveis. A Etapa 8 exige que cada integrante explique e altere uma parte do sistema ao vivo. Motivação e escopo: ver `proposal.md`. Requisitos: ver `specs/`.

Ambiente disponível: Python 3.14, pip, make, docker.

## Goals / Non-Goals

**Goals:**
- Mapear 1:1 as camadas e os módulos da Etapa 5 para pastas do código, de modo que cada integrante possa "ser dono" de um módulo na defesa.
- Concentrar as regras de negócio (validação, atraso, totais, lucro) em funções puras do domínio, testáveis sem banco nem HTTP.
- Subir o sistema completo, com dados de demonstração, em poucos comandos.
- Registrar explicitamente cada ponto em que a implementação diverge dos documentos das etapas.

**Non-Goals:**
- Implantação em servidor, HTTPS, alta disponibilidade (RNF05 não tem meta definida).
- Migrações versionadas de esquema (banco local recriável a partir do seed).
- Responsividade mobile ou testes de compatibilidade além de navegadores desktop atuais.

## Decisions

### D1. Fórmula do lucro esperado: provisória e isolada
`lucro = recebimentos previstos − custos fixos − custos variáveis − despesas variadas` (Etapa 2 §7), implementada em uma única função do domínio (`dominio/lucro.py`). Nenhuma outra camada calcula lucro. A UI exibe a fórmula como texto, junto com a indicação "provisória".
- *Por quê:* Etapa 7 §5 diz que a fórmula foi "mantida em observação"; Etapa 5 §4.1 pede a "estratégia de cálculo isolada".
- *Alternativa descartada:* hierarquia Strategy com várias fórmulas configuráveis. É complexidade especulativa: só existe uma fórmula. Trocar a função é uma alteração de poucas linhas e um bom exemplo para a defesa ao vivo.

### D2. Recebimentos previstos = todos os débitos do mês
A soma inclui PENDENTE e RECEBIDO. O resumo traz também `recebido`, `pendente` e `atrasado` (valor e quantidade).
- *Por quê:* o lucro é uma previsão do mês e não deve cair quando um pagamento acontece. O CT-03 ("refletido no resumo") é atendido pela divisão recebido/pendente.
- *Alternativa descartada:* somar só os PENDENTE. Distorce o lucro previsto quando o recebimento acontece.

### D3. Stack: FastAPI + Streamlit + SQLite + SQLAlchemy
- **API** (FastAPI, Uvicorn): camada de Aplicação, exposta em HTTP/JSON.
- **UI** (Streamlit): camada de Apresentação. Consome a API via `httpx` e nunca acessa o banco (Etapa 5 §4.1: "Apresentação não executa consultas SQL nem calcula totais").
- **Persistência**: SQLAlchemy 2.x (ORM) sobre SQLite em arquivo (`data/organizador.db`). Um banco em memória é usado nos testes.
- *Por quê:* é a única stack citada nos docs (Etapa 7 §4). O SQLite atende o "banco relacional local" da Etapa 5 §3.1, não exige servidor e facilita a demonstração.
- *Alternativas descartadas:* Postgres (setup extra sem ganho para o volume da marcenaria); só Streamlit (quebra a separação de camadas e diverge da Etapa 7).

### D4. Estrutura de pastas espelha a Etapa 5
```
app/
  dominio/          # Camada Domínio: entidades, enums, regras puras
    dinheiro.py     #   parse/validação de valores monetários (Decimal, 2 casas)
    despesas.py     #   Categoria, validação de lançamento
    debitos.py      #   StatusDebito, validação, esta_atrasado()
    lucro.py        #   calcular_lucro_esperado()  <- D1
    resumo.py       #   ResumoMensal + consolidar()
  persistencia/     # Camada Persistência
    db.py           #   engine, sessão, criação do esquema
    modelos.py      #   tabelas ORM (usuario, sessao, cliente, debito_a_receber, lancamento_despesa)
    repositorios.py #   UsuarioRepo, DespesaRepo, ClienteRepo, DebitoRepo
  aplicacao/        # Camada Aplicação: um serviço por módulo da Etapa 5
    autenticacao.py
    despesas.py
    clientes_debitos.py
    consolidacao.py
  api/              # Borda HTTP da camada Aplicação
    main.py, deps.py (sessão do banco, usuário atual, exigir_perfil)
    rotas_auth.py, rotas_despesas.py, rotas_clientes_debitos.py, rotas_resumo.py
    esquemas.py     #   modelos Pydantic de entrada/saída
ui/                 # Camada Apresentação (Streamlit)
  app.py            #   login, navegação por perfil
  cliente_api.py    #   wrapper httpx
  paginas/ lancamentos.py, clientes_debitos.py, resumo.py
scripts/seed.py     # usuários (D6) + dados de demonstração opcionais
tests/ unit/, integration/, system/
```
- *Por quê:* cada pasta corresponde a uma camada e cada arquivo a um módulo da Etapa 5, o que deixa a rastreabilidade óbvia no relatório final e na defesa. A dependência só flui para baixo: `api → aplicacao → dominio`, e `aplicacao → persistencia`.

### D5. Dinheiro: `Decimal` no código, centavos inteiros no SQLite
O domínio e a API usam `decimal.Decimal`, quantizado em 2 casas (`ROUND_HALF_EVEN` só quando necessário; entradas com mais de 2 casas são **rejeitadas**, não arredondadas). No SQLite, os valores ficam em uma coluna `INTEGER` de centavos, com conversão num `TypeDecorator`. A API recebe e devolve valores como string decimal (`"820.45"`), nunca float.
- *Por quê:* o SQLite não tem DECIMAL de verdade, e o `Numeric` do SQLAlchemy sobre SQLite passa por float. Isso reproduziria exatamente o DEF-02. Centavos inteiros coincidem com a nota "valor em centavos" da Etapa 4 §3.
- *Divergência registrada:* a Etapa 5 §6.1 especifica `DECIMAL(12,2)`. O tipo lógico se mantém (2 casas exatas), mas o tipo físico é `INTEGER` de centavos.

### D6. Validações de valor
- Despesas: `valor >= 0` (Etapa 7 DEF-01; CHECK no banco e validação no domínio e na UI).
- Débitos: `valor > 0` (Etapa 5 §6.1).
- Mais de 2 casas decimais é rejeitado nos dois casos.
- `mes_referencia`: string `AAAA-MM` validada (mês 01–12), armazenada como `CHAR(7)` e indexada (Etapa 5).

### D7. Autenticação: token opaco em tabela `sessao` + hash bcrypt
O login (`POST /auth/login`) valida a senha com a biblioteca `bcrypt` (uso direto, sem `passlib`) e cria uma linha em `sessao(token, usuario_id, expira_em)` com um token aleatório (`secrets.token_urlsafe`), que expira em 8 horas. As requisições enviam `Authorization: Bearer <token>`. O logout apaga a linha.
- *Por quê:* atende o "logout invalida a sessão" da spec de forma trivial e é fácil de explicar.
- *Alternativa descartada:* JWT stateless. Logout exigiria uma lista de bloqueio, o que é mais complexidade com menos clareza.
- *Divergência registrada:* a tabela `sessao` não existe no modelo da Etapa 5. É um suporte técnico ao RNF03.

### D8. Autorização por perfil na borda da API
A dependência FastAPI `exigir_perfil("FINANCEIRO")` protege todas as rotas de escrita e de listagem detalhada. `GET /resumo/{mes}` aceita FINANCEIRO e CEO. A UI mostra ao CEO apenas a página de resumo, mas é a API que garante a regra.
- *Base:* Etapa 4 §5 (o CEO só tem "Consultar resumo mensal" e "Visualizar lucro esperado") e Etapa 5 §3.1.

### D9. Confirmação de exclusão na Apresentação
A API expõe `DELETE` direto. A confirmação (DEF-03) é responsabilidade da UI: um `st.dialog` com os botões "Confirmar" e "Cancelar". O DELETE só é chamado no "Confirmar".
- *Por quê:* a confirmação é interação com o usuário (Apresentação). Colocá-la na API, com um parâmetro `?confirmar=true`, só duplicaria a regra.
- *Teste:* `streamlit.testing.v1.AppTest` com a API simulada verifica que o "Cancelar" não dispara o DELETE.

### D10. Cliente: exclusão bloqueada por FK
`debito_a_receber.cliente_id` tem `FOREIGN KEY ... ON DELETE RESTRICT`, com `PRAGMA foreign_keys=ON` ativado em toda conexão SQLite. O serviço verifica antes de excluir e retorna 409 com uma mensagem clara. A FK é a garantia final.

### D11. Atraso calculado
`esta_atrasado(debito, hoje)` retorna `status == PENDENTE and previsao_pagamento < hoje`. A função recebe `hoje` como parâmetro para ser determinística nos testes. A API inclui `atrasado: bool` em cada débito, e o resumo inclui `atrasado_total` e `atrasado_qtd`. Nada disso é persistido.

### D12. Herança de despesas em tabela única
Uma única tabela `lancamento_despesa` com a coluna discriminadora `categoria` (Etapa 5 §6). No código, `Categoria` é um enum. Não são criadas três classes ORM: as três especializações não têm comportamento distinto, e a separação existe apenas como valor do enum.
- *Divergência leve:* o diagrama da Etapa 4 mostra três subclasses. O enum preserva a semântica com menos código.

### D13. Execução e demonstração
- `make install` cria o venv e instala as dependências (`requirements.txt`).
- `make seed` cria o esquema e os usuários `financeiro`/`ceo` que faltarem (idempotente), com senhas definidas por variáveis de ambiente e um padrão documentado no README para a demo. `make seed-demo` (`scripts.seed --demo`) apaga o banco e o recria com dados de exemplo do mês corrente e do seguinte.
- `make run` sobe a API (porta 8000) e a UI (porta 8501).
- `make test` roda o pytest.
- *Alternativa descartada:* docker-compose como caminho principal. Fica opcional; `make` sobre um venv é mais simples para alterar ao vivo.

### D14. Estratégia de testes (Etapa 7)
- **Unidade** (`tests/unit`): dinheiro (precisão, rejeição de negativos e de mais de 2 casas: DEF-01, DEF-02), atraso, consolidação e lucro com dados conhecidos (CT-04, HU07).
- **Integração** (`tests/integration`): repositórios com SQLite em memória, CHECKs e FK (débito sem cliente, exclusão de cliente com débito).
- **Sistema** (`tests/system`): `TestClient` do FastAPI cobrindo CT-01..CT-05 de ponta a ponta, as permissões do CEO e o tempo de resposta do resumo com a massa de teste (RNF02).
- **UI** (`tests/ui`): `AppTest` para o DEF-03 (cancelar exclusão).
- Cada teste de CT/DEF leva o ID no nome (`test_ct01_...`), para gerar a evidência do relatório.

### D15. Ambiente: Python 3.14 + pip/venv
O projeto exige Python >= 3.14 (`.python-version` e checagem no `make install`), com venv e pip. As versões das dependências são fixadas no `requirements.txt` (tarefa 1.2).
- *Por quê:* é o Python disponível na máquina. Foi verificado num venv que fastapi, streamlit (com pyarrow), sqlalchemy 2.1, pydantic 2 e bcrypt 5 instalam e importam no 3.14.
- *Senhas:* `bcrypt` direto em vez de `passlib`. O `passlib` não é mantido e quebra com bcrypt >= 4.1.
- *Alternativas descartadas:* Python 3.12 (exigiria instalação extra sem ganho funcional); `uv` (não está instalado; pip + venv é o caminho mais simples de explicar na defesa).

### D16. Convenções de UI (design system leve sobre Streamlit)
O Streamlit não oferece biblioteca de componentes. O "design system" é composto por um tema (`.streamlit/config.toml`) e por convenções aplicadas em todas as páginas, implementadas em `ui/formatos.py` e `ui/componentes.py`:
- **Tema:** paleta neutra em tons de madeira. Cor primária `#8B5E3C`, fundo `#FAF7F2`, fundo secundário `#EFE6DA`, texto `#2B2118`, fonte sans-serif. Não há identidade visual da marcenaria registrada nos docs; trocar a paleta é editar só o `config.toml`.
- **Formatos (pt-BR):** moeda `R$ 1.229,55`, mês exibido como `nov/2026` (o valor interno continua `AAAA-MM`), datas `dd/mm/aaaa`. A UI nunca mostra Decimal cru nem float.
- **Cores semânticas:** RECEBIDO verde, PENDENTE neutro, ATRASADO vermelho, lucro negativo em vermelho com o rótulo "Risco de caixa". A cor nunca é o único sinal: sempre vem acompanhada de texto.
- **Layout de página:** título, depois filtros no topo (mês e categoria/cliente/situação), formulário de cadastro em `st.expander`, tabela de registros e ações por registro (editar, excluir, marcar recebido).
- **Feedback:** sucesso via `st.toast`; erros de validação via `st.error` com a mensagem da API em pt-BR; 403/401 com mensagem padrão e retorno ao login quando a sessão expirar.
- **Confirmação:** um único componente `confirmar_exclusao()` (`st.dialog`) usado em todas as exclusões (D9, DEF-03).
- **Navegação:** sidebar com o nome e o perfil do usuário e o botão Sair. Para o FINANCEIRO: Lançamentos, Clientes e Débitos, Resumo. Para o CEO: só Resumo.
- **Rótulos:** os termos dos documentos ("Custo fixo", "Custo variável", "Despesa variada", "Débito a receber", "Previsão de pagamento"), apoiando o RNF01.
- *Alternativas descartadas:* React com uma biblioteca de componentes (seria uma terceira aplicação e diverge da Etapa 7 §4); CSS customizado injetado no Streamlit (frágil a cada atualização do Streamlit).

## Risks / Trade-offs

- [A fórmula provisória pode ser rejeitada pelos stakeholders ou pelo professor] → isolada em `dominio/lucro.py` com teste próprio; trocar é uma edição local. A UI indica que é provisória.
- [Divergências com os documentos (centavos INTEGER, tabela `sessao`, enum no lugar de subclasses, CEO sem lista detalhada)] → listadas neste design; incluir na seção "o que mudou" do relatório final (Etapa 8).
- [O Streamlit reexecuta o script a cada interação, e o estado do diálogo de confirmação pode ser frágil] → usar `st.dialog` e `st.session_state` explicitamente, com o teste `AppTest` do DEF-03.
- [Python 3.14 é recente; uma atualização de dependência pode ainda não ter wheel] → versões fixadas no `requirements.txt`, já verificadas no 3.14.
- [Duas aplicações para subir (API + UI)] → `make run` sobe as duas; o README traz o passo a passo.
- [Senhas padrão de demonstração] → aceitável para ambiente local acadêmico; o seed permite definir as senhas por variável de ambiente.

## Migration Plan

Não se aplica: sistema novo, sem dados nem usuários existentes. O "rollback" é apagar `data/organizador.db` e rodar o seed de novo.

## Open Questions

- Validação formal da fórmula do lucro com Financeiro/CEO/professor (B01). Não muda a estrutura, só o conteúdo de `dominio/lucro.py`.
- Tratamento de pagamentos parciais (B12), adiado. Se entrar depois, a Etapa 5 §7 prevê uma tabela auxiliar de parcelas.
- Link real do quadro Trello (Etapa 3 §10), fora do código.
