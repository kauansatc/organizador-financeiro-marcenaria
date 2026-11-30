# identidade-visual Specification

## Purpose

Dar à interface uma identidade visual própria e consistente (tipografia, cores e contraste), igual nas telas do Streamlit e na página de entrada, sem depender de serviços externos.

## Requirements

### Requirement: Fontes servidas pelo próprio sistema
A interface e a página de entrada SHALL usar a família tipográfica do projeto, servida pelo próprio servidor da interface. A abertura de qualquer tela MUST NOT fazer requisições a domínios externos para obter fontes.

#### Scenario: Abrir o resumo sem internet
- **WHEN** o usuário abre o resumo numa máquina sem acesso à internet
- **THEN** os textos aparecem na família tipográfica do projeto, e nenhuma requisição de fonte sai para outro domínio

#### Scenario: Página de entrada
- **WHEN** o usuário abre `/entrar`
- **THEN** o título, os rótulos e o botão usam a mesma família tipográfica da interface

### Requirement: Um único acento de cor
A interface SHALL usar uma só cor de destaque, em botões principais, links e foco. Verde e vermelho SHALL aparecer apenas com significado: lucro positivo ou recebido, e risco de caixa ou atraso.

#### Scenario: Botão principal e situação
- **WHEN** a tela de débitos mostra o botão de salvar e um débito atrasado
- **THEN** o botão usa a cor de destaque, e só a situação "Atrasado" usa vermelho

### Requirement: Contraste legível
Texto comum e texto sobre a cor de destaque SHALL ter contraste de pelo menos 4,5:1 com o fundo onde aparecem.

#### Scenario: Conferência da paleta
- **WHEN** as cores do tema são conferidas com a fórmula de contraste da WCAG 2.1
- **THEN** texto sobre fundo, texto sobre fundo secundário e texto do botão principal sobre o acento ficam todos em 4,5:1 ou mais

### Requirement: Mesma identidade na entrada e na interface
A página de entrada SHALL usar as mesmas cores de fundo, texto, borda e destaque do tema da interface.

#### Scenario: Da entrada para o resumo
- **WHEN** o usuário entra e é levado ao resumo
- **THEN** fundo, texto e cor do botão principal são os mesmos nas duas telas
