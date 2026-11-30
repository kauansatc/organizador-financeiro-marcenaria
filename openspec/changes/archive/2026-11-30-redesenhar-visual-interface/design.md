# Design

## Context

- **Ponto de partida.** O código é o da change `melhorar-ux-interface`:
  - `componentes.linha_registro` desenha cada registro como um cartão com menu "Mais ações" (U4).
  - O tema fica só em `.streamlit/config.toml` (D16).
  - A página `/entrar` tem um CSS próprio em `ui/sessao_web.py`, com as cores copiadas do tema.
- **Restrições que continuam valendo:**
  - Nenhuma dependência Python nova.
  - Nenhum CSS aplicado às telas do Streamlit.
  - Cada membro precisa explicar o código na Etapa 8.
- **Spike feito antes do design.** `AppTest` não tem método para clicar numa linha do `st.dataframe`. Mesmo assim, gravar `at.session_state[chave] = {"selection": {"rows": [1], ...}}` faz o script ler `evento.selection.rows == [1]`. Com isso, os testes DEF-03 continuam automatizáveis.

## Goals / Non-Goals

**Goals:**
- Um só componente de tabela com barra de ações, reaproveitado pelas três listas.
- Toda a identidade visual (cores e fontes) num único lugar por tecnologia: `config.toml` para o Streamlit e um bloco de constantes para `/entrar`.

**Non-Goals:**
- Edição direta na célula com `st.data_editor`. A edição continua no diálogo da U5, que valida obrigatórios e mostra o erro da API.
- Modo escuro.

## Decisions

### V1. Tabela com seleção de uma linha e barra de ações

`componentes.tabela_registros(chave, linhas, colunas, *, excluir, acoes_extra=None, aviso_exclusao=None) -> dict | None` funciona assim:

1. **Barra de ações primeiro.** Um `st.container(horizontal=True)` com Editar, Excluir e as ações extras.
   - A barra vem antes da tabela no layout, mas é preenchida depois de ler a seleção. Para isso, um `st.container()` reserva o espaço.
   - Os botões ficam `disabled` sem seleção.
2. **Tabela em seguida:** `st.dataframe(..., key=f"tabela_{chave}", on_select="rerun", selection_mode="single-row", hide_index=True, column_config=colunas)`.
3. **Retorno:** a função devolve o registro selecionado quando o usuário clica em Editar. Excluir chama `pedir_exclusao` (o diálogo do DEF-03 não muda).
4. **Ação extra dos débitos.** É um callable que recebe o registro selecionado e desenha o próprio botão: Marcar recebido ou Marcar pendente.

**Seleção múltipla (tarefa 5.6):**
- `selection_mode="multi-row"`. A barra recebe a lista de registros selecionados.
- Editar só com exatamente um selecionado.
- Excluir passa pelo mesmo diálogo do DEF-03. Com vários, o texto vira "Excluir 3 registros (A, B, C)?", com no máximo cinco nomes e "e mais N".
- A API não tem exclusão em lote. A interface chama `excluir(id)` uma vez por registro e junta as recusas, por exemplo um cliente com débitos, numa única mensagem de erro que diz quais não foram excluídos e por quê. A seleção é limpa nos dois casos, porque as posições mudaram.
- Marcar recebido e Marcar pendente: a ação extra recebe a lista. Com situações misturadas, Marcar recebido fica desabilitado, com uma dica. O motivo é evitar que um clique faça coisas diferentes em linhas diferentes.

*Histórico:* uma versão em que clicar na linha abria direto o diálogo de edição (commit `04cbd75`) foi revertida para esta barra. Selecionar uma linha disparar a edição ficou contra-intuitivo.

*Alternativas descartadas:*
- **Manter os cartões só com menos borda:** o problema de ler colunas, como numa planilha, continuaria.
- **`st.data_editor` com coluna de checkbox "Selecionar":** é mais um clique e mistura edição com seleção.
- **Endpoint de exclusão em lote na API:** seria transacional, mas muda API, domínio e testes de sistema por uma conveniência de tela; o laço na interface basta para o volume de uma marcenaria.
- **Clicar na linha abre o diálogo do registro:** implementado e revertido (ver histórico).
- **Um botão por linha numa coluna da tabela:** o `st.dataframe` não aceita botões em células.

### V2. Colunas formatadas no Python

- **Valor:** vai como número (`Decimal` convertido só para exibição), e a ordenação pelo cabeçalho fica numérica.
  - A exibição pt-BR ("R$ 2.500,00") vem de um `pandas.Styler.format(formatos.moeda)`. Sem `format` no `column_config`, o `st.dataframe` mostra o texto do `Styler` e ordena pelo valor bruto.
  - O `NumberColumn` sozinho não serve: só formata em padrão americano ou com `printf` ("R$ 2500.00").
  - A conversão para número acontece só na tabela; somas e totais continuam em `Decimal` (DEF-02).
  - Se o spike da tarefa 2.1 mostrar que a ordenação não usa o valor bruto, o plano B é `NumberColumn(format="localized")` com o rótulo "Valor (R$)", que usa os separadores do navegador.
  - **Na implementação (spike 2.1):** clicar no cabeçalho ordenou R$ 150,00 < R$ 300,00 < R$ 820,45 < R$ 2.500,00, e a linha selecionada na tabela ordenada abriu o registro certo no Editar (a seleção devolve a posição original). O plano B não foi usado.
- **Datas:** vão como texto `formatos.data`.
- **Situação:** vai como texto ("Pendente", "Recebido" ou "Atrasado"). A cor vem de um `pandas.Styler` só nessa coluna: verde para Recebido, vermelho para Atrasado, e Pendente sem cor.
  - O `pandas` já vem com o Streamlit, então não é dependência nova.
  - A cor nunca é o único sinal, porque o texto já diz a situação.
- **Colunas internas:** o `id` vai junto no DataFrame, mas oculto (fora de `column_order`), para mapear a linha selecionada até o registro.

### V3. Fontes locais: IBM Plex Sans

- **Escolha:** IBM Plex Sans, pesos 400 e 600, em `woff2`, com a licença `OFL.txt` em `ui/static/fontes/`. É uma sans técnica, legível em tabela e diferente da fonte padrão.
- **Como os arquivos são servidos:** uma rota `Mount("/fontes", StaticFiles(...))` entra em `sessao_web.ROTAS`. Ela serve tanto o `@font-face` de `/entrar` quanto o `[[theme.fontFaces]]` do Streamlit (`url = "/fontes/IBMPlexSans-Regular.woff2"`).
  - O middleware não bloqueia as fontes, porque elas não pedem `text/html`.
- **Tema:** `font` e `headingFont` usam `"IBM Plex Sans"`, e o `headingFontWeights` é 600.
- **Plano B:** se o spike (tarefa 1.1) mostrar que o `fontFaces` não aceita a URL absoluta `/fontes/...` sob `st.App`, a solução é `server.enableStaticServing = true` com os arquivos em `ui/static/`, servidos em `/app/static/`. Nesse caso, `/entrar` também aponta para lá.

**Na implementação (spike 1.1):** o `[[theme.fontFaces]]` aceitou `/fontes/...` sob `st.App`, e `document.fonts.check` deu `true` no resumo e em `/entrar`. Por isso o plano B não foi usado. O Streamlit ainda baixa a própria Source Sans, mas do mesmo servidor, então nenhuma requisição de fonte sai para outro domínio.

*Alternativas descartadas:*
- **Google Fonts por URL:** faz uma requisição externa a cada abertura e falha offline (spec `identidade-visual`).
- **Fonte do sistema (`system-ui`):** não muda a cara de Streamlit padrão.

### V4. Paleta

| Papel | Cor | Contraste |
|---|---|---|
| Fundo | `#FFFFFF` | — |
| Fundo secundário (sidebar, campos) | `#F3F4F6` | texto 14,9:1 |
| Texto | `#1C2024` | 16,4:1 |
| Borda | `#D5D9DE` | — |
| Acento (primária, link, foco) | `#2B5A85` | branco sobre ele 7,2:1 |
| Verde (recebido, lucro positivo) | `#1E7A3C` | 5,4:1 |
| Vermelho (atraso, risco de caixa) | `#B3261E` | 6,5:1 |
| Texto secundário em `/entrar` | `#5B6470` | 6,0:1 |

- **Onde as cores ficam:** em `config.toml` e repetidas num dicionário `CORES` em `sessao_web.py`.
- **Teste de consistência:** um teste lê `config.toml` com `tomllib` e confere que `CORES` tem os mesmos valores. Isso cumpre a spec "Mesma identidade na entrada e na interface" sem precisar de um navegador.
- **Teste de contraste:** a fórmula da WCAG vira uma função de teste pequena que confere os pares da tabela.
- **Outros ajustes do tema:** `baseRadius` cai para `0.25rem` (menos "cartão"), e `showWidgetBorder` continua `true`.

### V5. Menos enfeite: regras aplicadas

- **Ícones:**
  - Ficam só na navegação lateral e no botão "Sair".
  - Saem dos títulos, dos expanders, dos botões de formulário e dos avisos `st.info`.
  - `st.warning`, `st.error`, `st.info` e `st.toast` ficam sem `icon=` (o Streamlit não põe ícone por padrão; a cor do aviso já basta).
- **Legendas:** sai a legenda "N registro(s) · total R$ X". O total vai para um rodapé à direita, logo abaixo da tabela, e o filtro não se repete. Na barra de ações ele ficaria coberto pela barra de ferramentas da tabela, que aparece ao passar o mouse.
- **Aviso de atraso:** sai a frase "Escolha a situação Atrasado para vê-los."; o botão "Ver atrasados" (V6) faz isso.
- **Avisos de lista vazia:** viram uma linha de texto simples ("Nenhum lançamento para o filtro selecionado."), em vez de um `st.info`. O `placeholder` do `st.dataframe` serve só para células vazias.
- **Resumo:**
  - Três `st.metric` lado a lado: lucro esperado (com delta e selo, conforme U7), recebimentos previstos e total de despesas.
  - Abaixo, uma tabela de duas colunas (Item, Valor) com os seis totais de detalhamento.
  - **Na implementação:** o `st.table` ignorou o alinhamento do `Styler`, então o detalhamento usa `st.dataframe` (largura 480) com a mesma formatação da V2. Os três cards ficam num `st.grid(3)` para terem largura igual, e a legenda da fórmula fica logo abaixo deles, em vez de dentro do card do lucro, que ficava três vezes mais alto que os outros.
  - O aviso de atraso continua, um só.
  - A fórmula provisória continua em `st.caption`, porque o RN02 exige mostrá-la.
- **Selos:** `st.badge` "Lucro positivo" ou "Risco de caixa" fica, mas sem ícone.

### V6. Atalhos

- **"Mês atual":** um `st.button` ao lado do seletor de mês, numa `st.container(horizontal=True, vertical_alignment="bottom")`, com `on_click` que grava o mês corrente na chave do seletor (`lanc_mes`, `deb_mes`, `resumo_mes`) antes do redesenho. Fica `disabled` quando o seletor já está no mês corrente. Em Débitos, o callback também apaga `deb_filtro_situacao` se ele for `ATRASADO`.
- **"Ver atrasados" em Débitos:** o `st.warning` não aceita filhos, então o botão fica logo abaixo do aviso. O `on_click` grava `deb_filtro_situacao = "ATRASADO"`. O botão não aparece com o filtro já aplicado.
- **"Ver atrasados" no Resumo (só Financeiro):** o callback grava `deb_filtro_situacao = "ATRASADO"` e `cd_visao = "Débitos a receber"`, e o script chama `st.switch_page` para a página de Débitos.
  - **Risco:** o Streamlit pode descartar o estado de um widget que não foi desenhado na execução anterior. Um spike confere se o filtro chega aplicado.
  - **Plano B:** passar o filtro num parâmetro da URL (`?situacao=atrasado`), que a página de Débitos lê e aplica uma vez.

## Risks / Trade-offs

- **[Risco] O agent-browser não clica em células do `st.dataframe`, que desenha a grade em canvas.**
  - Mitigação: na verificação visual, a seleção é feita por clique de mouse em coordenadas do canvas. O clique em JS não funciona ali.
  - O roteiro de `.agents/README.md` é atualizado.
- **[Risco] `[[theme.fontFaces]]` com URL de rota própria pode não ser aceito.** Mitigação: o spike da tarefa 1.1 e o plano B da V3.
- **[Trade-off] Selecionar a linha e depois clicar na ação é um clique a mais do que o botão na linha.** Em troca, a exclusão acidental fica ainda mais difícil, e a tabela fica limpa.
- **[Risco] Os testes DEF-03 mudam de gatilho.** Eles continuam cobrindo o mesmo comportamento (cancelar não exclui) e são atualizados na mesma tarefa que troca o componente.

## Migration Plan

1. Arquivar `implementar-organizador-financeiro` e depois `melhorar-ux-interface`. O REMOVED de `interface-registros` depende de a capability já existir em `openspec/specs/`.
2. Sem migração de dados. O rollback é reverter o commit.
