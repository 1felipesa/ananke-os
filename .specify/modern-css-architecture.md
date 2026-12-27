# Especificação Funcional: Arquitetura CSS Moderna (MDN 2026 & Baseline)

> **Módulo:** Ananke OS CSS & UI Architecture  
> **Agente Principal:** `css-architect`  
> **Skill Primária:** `premium-css-patterns`  
> **Metodologia:** Spec-Driven Development (SDD) com Sintaxe EARS  
> **Referência Técnica:** MDN Web Docs CSS (2025/2026), Web Platform Baseline & [`GoogleChrome/modern-web-guidance`](https://github.com/GoogleChrome/modern-web-guidance) (plugin global instalado)  
> **Status:** Fase 1 - SPECIFY

---

## 1. Visão Geral e Propósito

Esta especificação define a atualização de espectro amplo do ecossistema CSS do **Ananke OS** (`css-architect`, `premium-css-patterns` e documentação correlata), alinhando-o às práticas modernas do **MDN Web Docs (2026)** e ao **Web Platform Baseline** (Widely Available e Newly Available com *progressive enhancement*). Além disso, torna o **Material Design 3 (M3)** um perfil opcional em vez de dependência obrigatória.

---

## 2. Requisitos do Sistema (Sintaxe EARS)

### 2.1 Requisitos Onipresentes (Ubiquitous)

* **UBIQ-CSS-01 (Cascata & Escopo):** O sistema DEVE organizar folhas de estilo com `@layer` (ex.: `reset`, `tokens`, `base`, `components`, `utilities`, `overrides`) para controle determinístico de especificidade, utilizando `:where()` para defaults de baixa especificidade e `@scope` ou CSS Nesting nativo (máximo 2–3 níveis) para encapsulamento de componentes.
* **UBIQ-CSS-02 (Propriedades Lógicas & Layout Fluido):** O sistema DEVE priorizar propriedades lógicas (`margin-inline`, `padding-block`, `inline-size`, `inset-block`) em vez de direções físicas (`left`, `top`), combinando CSS Grid (2D), Subgrid, Flexbox (1D), unidades dinâmicas de viewport (`dvh`, `svh`) e Container Queries (`@container`, `cqi`/`cqb`).
* **UBIQ-CSS-03 (Sistema de Cores & Temas):** O sistema DEVE adotar o espaço de cores `oklch()` e manipulação via `color-mix(in oklch, ...)` para tokens semânticos, além de `color-scheme: light dark` com a função `light-dark()` para tematização nativa sem duplicação de variáveis.
* **UBIQ-CSS-04 (Tipografia Moderna):** O sistema DEVE aplicar escalas tipográficas fluidas com `clamp()`, balanceamento de quebras de linha com `text-wrap: balance` (títulos) e `text-wrap: pretty` (parágrafos), e `font-variant-numeric: tabular-nums` em dados tabulares/métricas.
* **UBIQ-CSS-05 (Animações em Camada Compositora):** O sistema DEVE restringir transições e animações a propriedades aceleradas por GPU (`transform`, `opacity`, `clip-path`, `filter`) ou custom properties tipadas via `@property`, utilizando curvas de aceleração físicas (`cubic-bezier(...)` / `linear()`).
* **UBIQ-CSS-06 (Acessibilidade & Preferências do Usuário):** O sistema DEVE implementar `:focus-visible` em todos os elementos interativos, respeitar `@media (prefers-reduced-motion: reduce)` e `@media (prefers-contrast: more)`, e garantir contraste mínimo WCAG AA.

### 2.2 Requisitos Disparados por Eventos (Event-Driven)

* **EVT-CSS-01 (Transições de Entrada/Saída e Modais):** QUANDO elementos forem inseridos, removidos ou alternarem entre `display: none` e visível (como `<dialog>`, `popover` ou menus), o sistema DEVE utilizar `@starting-style` e `transition-behavior: allow-discrete` (e `interpolate-size: allow-keywords` para alturas intrínsecas).
* **EVT-CSS-02 (Progressive Enhancement para Recursos 2025/2026):** QUANDO aplicar recursos **Baseline Newly Available** ou avançados — como **CSS Anchor Positioning** (`anchor-name`, `position-anchor`, `position-area`, `@position-try`), **Scroll-Driven Animations** (`animation-timeline: scroll()` / `view()`, `animation-range`) ou **View Transitions API** (`@view-transition`, `view-transition-name`) — o sistema DEVE encapsular ou prover fallback seguro via `@supports (...)`.
* **EVT-CSS-03 (Sincronização do Brain Map):** QUANDO descrições ou relações de agentes/skills de CSS forem alteradas, o sistema DEVE atualizar imediatamente `brain-map/brain-data.js` e a documentação em `.agent/`.
* **EVT-CSS-04 (Consulta Viva via `modern-web-guidance`):** QUANDO implementar ou refatorar componentes HTML/CSS/DOM modernos (dialogs, popovers, forms, tabelas, view transitions, scroll-driven animations, CWV ou acessibilidade), o agente DEVE consultar a skill/CLI oficial `modern-web-guidance` (`search`, `retrieve` e `legacy-scan`) para obter padrões atuais e fallbacks cross-browser antes de codificar.

### 2.3 Requisitos Baseados em Estado (State-Driven)

* **STA-CSS-01 (Tokens de Marca):** SE o projeto possuir `./.specify/brand-guidelines.md`, o agente `css-architect` DEVE mapear os tokens de marca diretamente para CSS Custom Properties tipadas antes de estilizar componentes.
* **STA-CSS-02 (Otimização de Renderização):** ENQUANTO houver seções ou listas extensas fora da viewport inicial, o sistema DEVE aplicar `content-visibility: auto` com `contain-intrinsic-size` adequado.

### 2.4 Requisitos Opcionais (Optional)

* **OPT-CSS-01 (Perfil Material Design 3):** ONDE o operador ou projeto solicitar explicitamente Material Design 3 (M3), o agente `css-architect` DEVE aplicar os tokens de elevação tonal, escala tipográfica e formas do perfil M3; caso contrário, DEVE operar de forma agnóstica ao design system (suportando tokens próprios ou Tailwind CSS v4 `@theme`).
* **OPT-CSS-02 (Seletores Relacionais):** ONDE a estilização depender do estado ou conteúdo de elementos filhos/irmãos, o sistema PODE substituir lógica JavaScript por `:has()`.

### 2.5 Requisitos de Tratamento de Exceções e Indesejados (Unwanted)

* **UNW-CSS-01:** O sistema NUNCA DEVE recomendar ou gerar `transition: all` em código de produção.
* **UNW-CSS-02:** O sistema NUNCA DEVE utilizar `!important` para resolver conflitos de especificidade (devendo usar `@layer` ou `:where()`), exceto em utilitários explícitos de override ou acessibilidade.
* **UNW-CSS-03:** O sistema NUNCA DEVE empregar preto puro (`#000000`) ou branco puro (`#FFFFFF`) em grandes superfícies de leitura, nem valores mágicos sem tokenização.
* **UNW-CSS-04:** O sistema NUNCA DEVE gerar seletores profundamente aninhados (> 3 níveis) que acoplem o CSS à estrutura rígida do DOM.
