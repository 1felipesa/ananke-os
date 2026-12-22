---
name: video
description: Cria, diagnostica, valida e renderiza vídeos 100% motion graphics / faceless (animações curtas, explicativos e apresentações) em 9:16, 16:9 e 1:1 com HyperFrames oficial, áudio por cena via Google AI Studio e legendas sincronizadas.
agent: hyperframes-director
---

# /video — HyperFrames Faceless Video Workflow

Ponto de entrada único para produção de vídeos **100% motion graphics / faceless** no Ananke OS, calibrado diretamente com o repositório oficial [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes).

---

## Como Usar

- **Novo vídeo explicativo narrado:** `/video explicativo 16:9 sobre <tema> (~60s)`
- **Animação curta sem narração:** `/video animacao 9:16 de 8s para lançamento de <produto>`
- **Apresentação / deck animado:** `/video apresentacao 16:9 a partir de <fonte/brief>`
- **Aproveitar roteiro pronto:** `/video usar roteiro=<caminho> formato=9:16`
- **Diagnóstico / manutenção:** `/video doctor` · `/video check videos/<slug>` · `/video clean videos/<slug>`

---

## Fluxo em 6 Etapas

1. **Pré-voo oficial:**
   - Executa `npx hyperframes doctor` (em projeto novo) ou `npx hyperframes@latest upgrade --project videos/<slug> --check` (em projeto existente).
   - Se necessário atualizar as skills oficiais locais: `npx hyperframes skills update`.
2. **Isolamento & Identidade:**
   - Cria o workspace em `./videos/<slug>/` (nunca dentro de `.agent/` ou `.specify/`).
   - Traduz `brand-guidelines.md` (se existir) para `./videos/<slug>/frame.md`.
3. **Socratic Gate (`BRIEF.md` + `STORYBOARD.md`):**
   - Pergunta apenas dados ausentes e apresenta o storyboard cena a cena (narração, visual, ritmo, áudio).
   - **Pausa obrigatória** até aprovação explícita do operador.
4. **Áudio por Cena & Legendas (Google AI Studio):**
   - Gera `./videos/<slug>/scenes.json` e roda `audio_pipeline.py --dry-run` primeiro.
   - Depois gera `audio/scene-XX.wav` (cache por hash), `timeline.json` (duração real via `ffprobe`) e `captions/captions.srt` + `captions/captions.json`.
   - BGM/SFX opcionais via arquivo local/CC0 ou tentativa opcional via API com fallback explícito.
5. **Autoria HyperFrames:**
   - Consulta as skills oficiais em `~/.agents/skills/hyperframes*` (`core`, `creative`, `animation`, `keyframes`, `audio`).
   - Monta a composição respeitando `data-width`/`data-height`, `data-duration` exato do `timeline.json`, `class="clip"`, `<audio id="...">` e `@font-face` local.
6. **Check, Preview & Render:**
   - Executa `npx hyperframes check` (bloqueia render se houver erro).
   - Abre `npx hyperframes preview` ou gera `npx hyperframes snapshot` nos quadros-chave.
   - Renderiza `npx hyperframes render -o dist/<slug>.mp4` e orienta `npx hyperframes clean` se necessário.
