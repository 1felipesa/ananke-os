# Specification: HyperFrames Faceless Video System (Ananke OS)

> **Versão:** v1.1  
> **Status:** Aprovado (SDD Fase 1: SPECIFY)  
> **Owner:** `@sdd-specialist` → `@hyperframes-director`  
> **Nota de migração (Reset Total):** Substitui integralmente o legado removido (`motion-video-engineer.md`, `.agent/skills/programmatic-video-editing/`, `.agent/workflows/reel.md`, `.specify/programmatic-video-editing.md`).

---

## 1. Objetivo

Estabelecer o sistema nativo do Ananke OS para criação de **vídeos 100% motion graphics / faceless** (animações curtas, vídeos explicativos e apresentações/decks animados) em **múltiplos formatos** (`9:16`, `16:9` e `1:1`), com **áudio por cena gerado via Google AI Studio (Gemini API TTS)**, **trilha/SFX opcionais** (API quando disponível ou arquivos locais/CC0), **legendas sincronizadas** e **conformidade técnica estrita com o contrato oficial do HyperFrames**.

---

## 2. Fontes Oficiais de Calibração (Single Source of Truth)

O agente, a skill e o workflow DEVEM manter calibração direta com a documentação oficial da HeyGen (nunca inventar atributos ou comandos legados como `validate`/`inspect`):

- **Repositório oficial:** `https://github.com/heygen-com/hyperframes`
- **Documentação oficial:** `https://hyperframes.heygen.com/introduction` e `https://hyperframes.heygen.com/quickstart`
- **Exemplos / templates oficiais:** `https://github.com/heygen-com/hyperframes-launches`
- **Instalação / atualização de skills oficiais:** `npx skills add heygen-com/hyperframes` (interativo) ou `npx hyperframes skills update` (refresh)
- **Comandos oficiais de diagnóstico e qualidade:** `npx hyperframes doctor`, `npx hyperframes upgrade --project . --check`, `npx hyperframes lint`, `npx hyperframes check`, `npx hyperframes snapshot`, `npx hyperframes timeline`, `npx hyperframes audio`, `npx hyperframes normalize-audio`, `npx hyperframes preview`, `npx hyperframes render`, `npx hyperframes clean`
- **Localização portátil das skills oficiais:** `~/.agents/skills/hyperframes*` (Windows: `%USERPROFILE%\.agents\skills\hyperframes*`)
- **Pré-requisitos locais validados:** Node.js `v24.14.0` (mínimo `22.19+`), `ffmpeg`/`ffprobe`, `python`

> **Regra de ouro:** O Ananke OS **NÃO duplica** documentação técnica do HyperFrames. Ele sempre referencia e obedece às skills oficiais instaladas no ambiente e à documentação oficial no GitHub.

---

## 3. Arquitetura & Fronteira de Responsabilidades

| Camada | Nome | Responsabilidade |
| :--- | :--- | :--- |
| **Agente** | `hyperframes-director` | Conduz brief, storyboard, direção criativa, geração de áudio/legendas, orquestração das skills oficiais do HyperFrames e entrega validada. |
| **Skill (Ananke OS)** | `ananke-hyperframes-pipeline` | Camada própria do Ananke OS: intake em PT-BR, ponte `brand-guidelines.md` → `frame.md`, script Python de áudio/legendas (Google AI Studio + cache por hash), calibração com o repo oficial e gates de QA. |
| **Workflow** | `/video` | Ponto de entrada único para criar, revisar, diagnosticar (`doctor`/`check`) ou renderizar vídeos faceless com HyperFrames. |
| **Fronteira com `/script`** | `video-script-architect` | Opcional: quando o operador já trouxer roteiro pronto (ex.: vindo de `/script`), `/video` importa o texto aprovado sem reescrevê-lo do zero; caso contrário, gera o roteiro diretamente no `STORYBOARD.md`. |
| **Skills Oficiais (Delegadas)** | `~/.agents/skills/hyperframes*` | Contrato HTML/DOM/timeline (`hyperframes-core`), direção criativa (`hyperframes-creative`), animações/transições (`hyperframes-animation` / `hyperframes-keyframes`), mixagem/ducking (`hyperframes-audio`), CLI/validação (`hyperframes-cli`) e roteamento (`hyperframes`). |

### 3.1 Isolamento de Projetos Gerados
- Cada projeto de vídeo DEVE ser criado em `./videos/<slug>/` (ou diretório explícito informado pelo operador), **nunca** dentro de `.agent/` ou `.specify/`.
- `BRIEF.md`, `STORYBOARD.md`, `frame.md`, `hyperframes.json`, `audio/`, `captions/` e `dist/` pertencem ao diretório do projeto em `./videos/<slug>/`.
- A pasta `videos/` é ignorada no `.gitignore` do repositório principal do Ananke OS para evitar mistura de renders e artefatos de mídia com o código do framework.

### 3.2 Roteamento Nativo por Tipo de Vídeo
- **Animação curta (<10s, sem narração):** delegar ao padrão `/motion-graphics` (composição enxuta).
- **Apresentação / deck animado:** delegar ao padrão `/slideshow`.
- **Vídeo explicativo narrado (multi-cena):** composição modular com sub-composições (`<template>`) + áudio por cena (*scene-based TTS*).

---

## 4. Requisitos Formais (Sintaxe EARS)

### 4.1 Reset Limpo (Ubiquitous)
- **REQ-01:** O sistema DEVE remover integralmente `motion-video-engineer.md`, `.agent/skills/programmatic-video-editing/`, `.agent/workflows/reel.md` e `.specify/programmatic-video-editing.md` antes de ativar o novo módulo.
- **REQ-02:** O sistema DEVE atualizar todas as referências cruzadas em `.agent/rules/GEMINI.md`, `.agent/ARCHITECTURE.md`, `.agent/docs/categorias.md`, `README.md` e `brain-map/brain-data.js`.

### 4.2 Escopo de Conteúdo, Formatos & Identidade (Ubiquitous)
- **REQ-03:** O sistema DEVE suportar vídeos 100% *motion graphics / faceless* nos tipos: **animação curta**, **vídeo explicativo** e **apresentação/deck animado**.
- **REQ-04:** O sistema DEVE suportar aspect ratios **9:16 (1080×1920)**, **16:9 (1920×1080)** e **1:1 (1080×1080)**, declarados via `data-width` e `data-height` no root da composição (nunca hardcoded em `body` ou `#viewport`), com `fps` padrão `30` (`60` opcional).
- **REQ-05:** QUANDO um arquivo `brand-guidelines.md` existir no projeto, o sistema DEVE extrair paleta, tipografia, tom e restrições e materializá-los em `frame.md` (frontmatter normativo lido nativamente por `hyperframes-creative`).
- **REQ-06:** Qualquer `font-family` nomeado na composição DEVE possuir `@font-face` apontando para arquivo local embarcado (`.woff2`/`.ttf`) ou utilizar apenas *system font stack* compatível com o lint `font_family_without_font_face`.

### 4.3 Pré-voo, Brief & Gate de Aprovação (Event-driven)
- **REQ-07:** Antes de criar um projeto novo, o sistema DEVE executar `npx hyperframes doctor` (e em projetos existentes, `npx hyperframes@latest upgrade --project . --check`).
- **REQ-08:** QUANDO o operador acionar `/video` para uma nova criação, o agente DEVE coletar apenas informações ausentes (tema/objetivo, tipo, formato, duração alvo, estilo visual, voz/idioma e necessidade de trilha/SFX) e gerar `./videos/<slug>/BRIEF.md` e `./videos/<slug>/STORYBOARD.md` cena a cena.
- **REQ-09:** O agente DEVE pausar e aguardar aprovação explícita do operador sobre `BRIEF.md` e `STORYBOARD.md` antes de chamar APIs externas de áudio ou escrever HTML de composição.

### 4.4 Áudio por Cena via Google AI Studio & Mídia Opcional (Event-driven / Optional / Unwanted)
- **REQ-10:** O sistema DEVE gerar narração em áudio **por cena** (`audio/scene-XX.wav`, PCM WAV 24 kHz) via script Python próprio conectado à **API do Google AI Studio (Gemini API)**, usando variável de ambiente `GEMINI_API_KEY` (ou `.env` ignorado pelo git) e modelo/voz configuráveis via flag ou variável de ambiente (`GEMINI_TTS_MODEL`, `GEMINI_TTS_VOICE`).
- **REQ-11:** O script de áudio DEVE suportar `--dry-run` (valida payload sem consumir cota) e **cache por hash** (`texto + voz + modelo`) para evitar regenerar cenas inalteradas.
- **REQ-12:** O sistema DEVE medir a duração real (via `ffprobe`) de cada arquivo `audio/scene-XX.wav` e derivar `data-start` e `data-duration` de cada cena — e o `data-duration` exato do root — a partir da soma real das durações + respiro configurável (padrão `0.25s`), garantindo zero *drift*, zero corte e zero congelamento de último frame.
- **REQ-13:** ONDE o operador solicitar trilha sonora de fundo (BGM) ou SFX, o sistema DEVE aceitar arquivos locais/bibliotecas livres (CC0) **ou**, se disponível e habilitado via API (`GEMINI_API_KEY` + modelo de música/áudio suportado), acionar geração opcional via API com `--dry-run` e falha graciosa (fallback explícito para arquivo local/sem trilha, nunca silenciosamente sem avisar).
- **REQ-14:** Todo `<audio>` posicionado na composição DEVE possuir `id` único e seguir mixagem, fade, ducking e *voiceover carve* segundo `hyperframes-audio` e normalização via `npx hyperframes normalize-audio` quando aplicável.
- **REQ-15:** SE a variável `GEMINI_API_KEY` estiver ausente ou a chamada de API falhar quando narração tiver sido solicitada, ENTÃO o sistema DEVE interromper o fluxo com mensagem clara de configuração e NÃO renderizar vídeo mudo silenciosamente.

### 4.5 Legendas Sincronizadas (Ubiquitous)
- **REQ-16:** O sistema DEVE gerar legendas sincronizadas por cena a partir do texto aprovado + duração real do áudio (com opção de alinhamento/transcrição via Gemini API quando disponível), exportando `captions/captions.srt` e `captions/captions.json` (chunks legíveis de 1–2 linhas) dentro do projeto.
- **REQ-17:** As legendas renderizadas na composição DEVEM respeitar área segura proporcional ao formato (`9:16`, `16:9` ou `1:1`) e contraste mínimo aprovado pelo `npx hyperframes check`.

### 4.6 Conformidade Técnica, QA & Limpeza (Ubiquitous / Unwanted)
- **REQ-18:** O sistema DEVE obedecer estritamente às regras de `hyperframes-core` (`data-composition-id`, `class="clip"`, `window.__timelines["<id>"]` com `paused: true`, `<audio>` com `id` único, ausência de `crossorigin` em mídia, ausência de `gsap_css_transform_conflict`, ausência de tween de `visibility`/`autoAlpha` em `.clip`, e `<style>`/`<script>` dentro de `<template>` em sub-composições).
- **REQ-19:** O sistema DEVE executar `npx hyperframes check` após montar a composição e bloquear a renderização final SE houver qualquer erro em `lint`, `runtime`, `layout`, `motion` ou `contrast`.
- **REQ-20:** Antes do render MP4 final (`npx hyperframes render`), o sistema DEVE gerar preview (`npx hyperframes preview`) ou *stills* (`npx hyperframes snapshot`) nos momentos-chave para validação visual contra o `STORYBOARD.md`.
- **REQ-21:** Após entregas aprovadas ou em manutenção, o sistema DEVE recomendar/executar `npx hyperframes clean` para remover artefatos temporários e caches mortos.

### 4.7 Qualidade, Ética & Anti-Padrões (Ubiquitous / Unwanted)
- **REQ-22:** É proibido forçar um layout fixo único ou estética genérica; cada projeto DEVE aplicar direção visual coerente com o tema e `frame.md`, seguindo `hyperframes-creative` (`house-style.md` e `video-composition.md`).
- **REQ-23:** O sistema NUNCA DEVE inventar métricas, preços, estatísticas ou depoimentos fictícios sem exibir selo explícito **"Ilustrativo / Simulação"**.
- **REQ-24:** O sistema NUNCA DEVE commitar ou exibir valores de `GEMINI_API_KEY` em código, logs, HTML ou documentação.
- **REQ-25:** É proibido entregar vídeo sem áudio quando narração tiver sido especificada no `BRIEF.md`.

---

## 5. Critérios de Aceitação (Fase de Validação)

1. Zero referências operacionais ativas a `motion-video-engineer`, `programmatic-video-editing` ou `/reel` fora da nota de migração/histórico desta spec.
2. Novo trio (`hyperframes-director`, `ananke-hyperframes-pipeline`, `/video`) registrado e sincronizado em `ARCHITECTURE.md`, `GEMINI.md`, `README.md`, `categorias.md` e `brain-map/brain-data.js`.
3. `videos/` adicionado ao `.gitignore`.
4. `python .agent/scripts/checklist.py .` aprovado sem erros (ou apenas skips esperados de módulos inexistentes).
5. Script `audio_pipeline.py` (TTS por cena + cache por hash + medição `ffprobe` + geração de SRT/JSON + suporte opcional a BGM/SFX) testado com `--dry-run` e checagem clara de `GEMINI_API_KEY` (sem gastar cota).
6. Piloto ponta a ponta (1 vídeo curto 15–20s faceless com narração + legenda + `npx hyperframes check` limpo + MP4 renderizado) executado quando o operador disponibilizar `GEMINI_API_KEY` e aprovar o brief do piloto.

---

## 6. Fora de Escopo (v1)

- Edição de vídeos *talking-head* (gravação de rosto/câmera real).
- Automação de navegador para `flow.google.com`.
- Publicação automática em redes sociais.
