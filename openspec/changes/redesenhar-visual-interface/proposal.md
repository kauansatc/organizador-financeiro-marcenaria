# Proposal

## Why

A interface funciona, mas parece genérica, com cara de gerada automaticamente:

- cada registro vira um cartão com borda, selo e menu "⋮";
- há ícones em quase todos os botões e avisos, e legendas de apoio em quase todos os blocos;
- a fonte é a padrão do Streamlit;
- a paleta bege e marrom é a escolha temática óbvia para uma marcenaria.

Para uma ferramenta de controle financeiro que o Financeiro usa todo dia, a interface precisa ser mais densa e sóbria. Também precisa ser fácil de comparar por colunas, como uma planilha, que é a referência de quem lança despesas.

## What Changes

- **Listas viram tabelas (BREAKING para a UI e os testes):**
  - Lançamentos, débitos e clientes passam a aparecer numa tabela com colunas formatadas: valor em R$ alinhado à direita, data em pt-BR e situação em texto.
  - Clicar numa linha abre o registro num diálogo, com o formulário de edição, Excluir (com confirmação no próprio diálogo) e, nos débitos, Marcar recebido ou Marcar pendente.
  - Não há barra de ações separada da tabela. Uma primeira versão com barra foi trocada porque selecionar a linha não tinha efeito visível.
  - Saem os cartões por registro e o menu "Mais ações".
- **Tipografia própria:**
  - Uma família sem serifa com personalidade, servida pelo próprio servidor da interface, sem buscar nada na internet.
  - Vale para a interface e para a página `/entrar`.
- **Menos enfeite:**
  - Ícones só na navegação e onde não houver texto.
  - Um aviso por página, no máximo.
  - Sem legendas que repitam o filtro.
  - O resumo passa a abrir com três números (lucro esperado, recebimentos previstos e total de despesas). O detalhe por categoria e por situação vai para uma tabela compacta.
- **Atalhos:**
  - Botão "Mês atual" junto ao seletor de mês em Lançamentos, Débitos e Resumo.
  - Botão "Ver atrasados" junto ao aviso de atraso: em Débitos aplica o filtro Atrasado; no Resumo, para o Financeiro, abre Débitos já filtrado.
- **Paleta sóbria:**
  - Neutros frios com um único acento.
  - Verde e vermelho ficam só para o significado (lucro ou risco, recebido ou atrasado).
  - A página `/entrar` usa a mesma paleta.

## Capabilities

### New Capabilities
- `identidade-visual`: fontes servidas localmente, paleta com um único acento e contraste mínimo, e a mesma identidade na interface e na página de entrada.

### Modified Capabilities
- `interface-registros`:
  - "Linha de registro em uma única faixa" e "Ações secundárias agrupadas" são substituídas por listagem em tabela e registro aberto em diálogo ao clicar na linha.
  - Entra o atalho "Mês atual".
  - "Exclusão de cliente avisa a regra antes da confirmação" continua valendo.
  - Esta capability foi criada pela change `melhorar-ux-interface`, ainda não arquivada.
- `consolidacao-mensal`: o resumo abre com três indicadores principais e mostra o detalhamento em tabela; o aviso de atraso ganha o atalho "Ver atrasados" para o Financeiro. Os valores exibidos e as regras não mudam.
- `clientes-debitos`: o aviso geral de atraso ganha o botão "Ver atrasados", que aplica o filtro. Esta requisição foi criada pela change `melhorar-ux-interface`, ainda não arquivada.

## Impact

- **Código:**
  - `ui/componentes.py`: `linha_registro` sai e entra um componente de tabela que abre o registro em diálogo ao clicar na linha.
  - As páginas `ui/paginas/lancamentos.py`, `ui/paginas/clientes_debitos.py` e `ui/paginas/resumo.py`.
  - `ui/app.py` (ícones e título) e `ui/sessao_web.py` (CSS da página `/entrar`).
  - `.streamlit/config.toml`: tema, fontes e `enableStaticServing`.
  - Nova pasta de fontes em `ui/static/`, com arquivos sob licença OFL.
- **Testes:**
  - Os DEF-03 de lançamento e débito e `tests/ui/test_componentes.py` trocam o gatilho: de `menu_button` para seleção de linha mais botões do diálogo.
  - `test_resumo_ui.py` passa a conferir a nova disposição.
- **Sem mudança na API, no domínio, no banco nem nas dependências Python.**
- **Documentação:** README (divergências) e `.agents/README.md` (o roteiro do agent-browser precisa clicar na linha da tabela e esperar o diálogo).
- **Ordem de arquivamento:** `implementar-organizador-financeiro`, depois `melhorar-ux-interface` e por fim esta change.
