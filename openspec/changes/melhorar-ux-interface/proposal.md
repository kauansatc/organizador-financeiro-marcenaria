# Proposal

## Why

Uma revisão da interface no navegador (agent-browser, 1366×900 e 390×844, perfis Financeiro e CEO, sobre os dados de `make seed-demo`) encontrou problemas que atrapalham o uso do dia a dia e a demonstração da Etapa 8:

- **Recarregar a página (F5) desconecta o usuário**, porque o token fica só na memória da sessão do Streamlit.
- **Débitos atrasados de meses anteriores somem da tela.** O filtro de mês esconde, por exemplo, um débito de outubro ainda pendente quando a tela mostra novembro, e o aviso de atraso só conta o mês selecionado.
- **As linhas de débito quebram em duas a 1366px**: o botão Excluir cai para uma segunda linha.
- Os filtros ficam desalinhados.
- O formulário mostra só o primeiro erro.
- O lucro esperado não muda de aspecto quando é positivo.
- A exclusão de um cliente com débitos só é recusada depois que o usuário confirma.

## What Changes

**Sessão persistente:**
- O login passa a ser feito numa página própria do servidor da interface, que grava um cookie de sessão HttpOnly. Assim, recarregar a página ou abrir uma nova aba mantém o usuário conectado até a sessão expirar (8 h) ou até ele sair.
- O botão "Sair" invalida a sessão na API e apaga o cookie.
- Sessão expirada leva de volta ao login, com aviso.
- **BREAKING (execução):** a interface passa a subir por `ui/servidor.py`. O `make ui` e o `make run` são atualizados; quem roda `streamlit run ui/app.py` direto perde o login.

**Atrasos de qualquer mês:**
- Novo endpoint `GET /debitos/atrasados`, que lista os débitos pendentes com previsão anterior a hoje, de qualquer mês.
- A página de débitos ganha um aviso fixo com o total geral em atraso.
- A situação "Atrasado" passa a ser uma opção de filtro, e ignora o mês selecionado.

**Ajustes de interface:**
- Cada linha de registro passa a ter as informações à esquerda e as ações à direita, sem quebra a 1366px:
  - débitos mantêm "Marcar recebido/pendente" como ação principal;
  - "Editar" e "Excluir" vão para um menu "Mais ações";
  - a edição passa a abrir num diálogo.
- Os filtros ficam alinhados.
- O formulário lista de uma vez todos os campos obrigatórios vazios antes de chamar a API.
- O lucro esperado mostra a variação em relação ao mês anterior, com cor e texto, e um selo de "Lucro positivo" ou "Risco de caixa".
- O diálogo de exclusão de cliente avisa a regra antes de confirmar.
- Retoques menores:
  - títulos sem o ícone de link;
  - legenda dos lançamentos sem o mês repetido;
  - na sidebar, o perfil não repete o nome do usuário;
  - login centralizado.

**Ferramentas:** o uso do agent-browser para conferir a interface fica documentado em `.agents/README.md`.

## Capabilities

### New Capabilities

- `sessao-interface`: como a interface mantém e encerra a sessão do usuário no navegador (login, recarga, nova aba, saída, expiração).
- `interface-registros`: convenções observáveis das telas de registro: linhas com ações, edição em diálogo, validação do formulário, alinhamento e largura mínima suportada.

### Modified Capabilities

Nenhuma. A change anterior (`implementar-organizador-financeiro`) ainda não foi arquivada, então `openspec/specs/` está vazio. Os comportamentos novos de débitos e do resumo entram como requisitos ADDED nas capacidades que ela cria:

- `clientes-debitos`: consulta de débitos atrasados de todos os meses e aviso geral de atraso.
- `consolidacao-mensal`: comparação do lucro esperado com o mês anterior.

Arquive a change anterior antes desta.

## Impact

- **API:**
  - novo `GET /debitos/atrasados` (Financeiro), com serviço e repositório correspondentes;
  - os contratos existentes não mudam.
- **Interface:**
  - novo `ui/servidor.py` (`st.App` com as rotas `/entrar` e `/sair` e um middleware que exige o cookie);
  - mudam `ui/app.py`, `ui/componentes.py` e as três páginas.
- **Execução:** `Makefile` (`ui`, `run`) e `README.md`.
- **Testes:**
  - novos testes de sistema do endpoint;
  - testes das rotas de login e saída;
  - testes `AppTest` dos novos componentes;
  - os testes DEF-03 são adaptados ao menu "Mais ações".
- **Dependências:** nenhuma nova (Starlette já vem com o Streamlit e com o FastAPI).
