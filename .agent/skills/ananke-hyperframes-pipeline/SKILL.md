---
name: ananke-hyperframes-pipeline
description: Camada operacional do Ananke OS para criação de vídeos 100% motion graphics / faceless com HyperFrames oficial (9:16, 16:9, 1:1). Gerencia calibração com o repositório oficial heygen-com/hyperframes, ponte brand-guidelines.md → frame.md, geração de áudio por cena e legendas via Google AI Studio (Gemini API TTS + cache por hash), e gates de qualidade.
---

# Ananke HyperFrames Pipeline

Esta skill contém **apenas** a camada própria do Ananke OS. Todo o contrato técnico de HTML/CSS/GSAP, direção criativa, animações, mixagem de áudio e CLI vem das **skills oficiais do HyperFrames** instaladas no ambiente.

---

## 1. Fontes Oficiais de Calibração (Single Source of Truth)

| Recurso | Local / URL |
| :--- | :--- |
| **Repositório oficial** | `https://github.com/heygen-com/hyperframes` |
| **Documentação oficial** | `https://hyperframes.heygen.com/introduction` · `https://hyperframes.heygen.com/quickstart` |
| **Exemplos e templates** | `https://github.com/heygen-com/hyperframes-launches` |
| **Skills oficiais locais** | `~/.agents/skills/hyperframes*` (Windows: `%USERPROFILE%\.agents\skills\hyperframes*`) |
| **Atualizar skills** | `npx hyperframes skills update` ou `npx skills add heygen-com/hyperframes` |

### Qual skill oficial consultar em cada fase
- **Entrada / roteamento de formato:** `hyperframes`
- **Contrato HTML, timeline, `<audio>`, `@font-face`, sub-composições:** `hyperframes-core`
- **Direção de arte, `frame.md`, `house-style.md`, `video-composition.md`:** `hyperframes-creative`
- **Padrões de movimento e transições:** `hyperframes-animation` e `hyperframes-keyframes`
- **Mixagem, ducking, EQ e *voiceover carve*:** `hyperframes-audio`
- **Comandos `doctor`, `lint`, `check`, `snapshot`, `timeline`, `audio`, `normalize-audio`, `preview`, `render`, `clean`:** `hyperframes-cli`

---

## 2. Isolamento & Estrutura de Projeto (`./videos/<slug>/`)

Todo projeto de vídeo é isolado fora de `.agent/` e `.specify/`:

```text
videos/<slug>/
├── BRIEF.md                 # Intenção, formato, duração alvo, estilo, voz e trilha
├── STORYBOARD.md            # Roteiro e direção visual cena a cena (aprovado antes do código)
├── frame.md                 # Tokens de marca convertidos de brand-guidelines.md
├── scenes.json              # Manifesto das cenas (id, narração, pausa)
├── timeline.json            # Gerado pelo audio_pipeline.py com durações reais (ffprobe)
├── audio/
│   ├── .cache.json          # Cache por sha256(text + voice + model)
│   ├── scene-01.wav         # PCM WAV 24 kHz gerado via Google AI Studio
│   └── bgm.* / sfx-*        # Opcional (local/CC0 ou API)
├── captions/
│   ├── captions.srt         # Legendas SRT sincronizadas
│   └── captions.json        # Chunks legíveis (1–2 linhas) com start/end reais
├── fonts/                   # Arquivos .woff2/.ttf locais referenciados via @font-face
├── index.html               # Composição HyperFrames principal
└── dist/
    └── <slug>.mp4           # Render final validado
```

---

## 3. Ponte de Identidade (`brand-guidelines.md` → `frame.md`)

Consulte [`references/brand-to-frame.md`](references/brand-to-frame.md) para traduzir `./.specify/brand-guidelines.md` em `./videos/<slug>/frame.md` (lido nativamente por `hyperframes-creative`).

---

## 4. Pipeline de Áudio & Legendas (`scripts/audio_pipeline.py`)

Script Python portátil (apenas stdlib + `ffprobe`, sem dependências obrigatórias de pacotes externos) conectado à **API REST do Google AI Studio (Gemini API)**.

### Configuração da Chave (segurança obrigatória)
Defina `GEMINI_API_KEY` no ambiente ou em um arquivo `.env` local (já ignorado no `.gitignore`). **Nunca** commite nem exiba a chave.

```powershell
# Sessão atual (PowerShell)
$env:GEMINI_API_KEY = "SUA_CHAVE_DO_GOOGLE_AI_STUDIO"

# Variáveis opcionais (evitam hardcode de modelo/voz)
$env:GEMINI_TTS_MODEL = "gemini-2.5-flash-preview-tts"
$env:GEMINI_TTS_VOICE = "Kore"
```

*(Antes de gerar pela primeira vez, confira no Google AI Studio os modelos TTS/áudio ativos para a sua chave e ajuste `GEMINI_TTS_MODEL` conforme necessário.)*

### Formato de `scenes.json`

```json
{
  "slug": "meu-video",
  "pause_seconds": 0.25,
  "voice": "Kore",
  "scenes": [
    { "id": "scene-01", "text": "Você sabia que a maioria dos projetos falha antes do código?" },
    { "id": "scene-02", "text": "Com especificação clara, cada cena nasce sincronizada." }
  ]
}
```

### Comandos

```powershell
# 1. Validar manifesto, cache e payload SEM chamar a API nem gastar cota
python .agent/skills/ananke-hyperframes-pipeline/scripts/audio_pipeline.py `
  --manifest videos/meu-video/scenes.json --dry-run

# 2. Gerar WAV 24 kHz por cena, timeline.json (via ffprobe) e captions.srt/.json
python .agent/skills/ananke-hyperframes-pipeline/scripts/audio_pipeline.py `
  --manifest videos/meu-video/scenes.json

# 3. Trilha sonora / SFX opcional via API (falha graciosa se indisponível na chave)
python .agent/skills/ananke-hyperframes-pipeline/scripts/audio_pipeline.py `
  --manifest videos/meu-video/scenes.json `
  --bgm-prompt "minimal ambient electronic corporate underscore, 95 bpm, no vocals" `
  --dry-run
```

---

## 5. Gates Obrigatórios Antes do Render

1. `npx hyperframes doctor` (pré-voo em projeto novo)
2. `BRIEF.md` + `STORYBOARD.md` aprovados pelo operador
3. `timeline.json` gerado com duração real do áudio (`data-duration` do root = `total_duration`)
4. `npx hyperframes check` com **0 erros** (`lint`, `runtime`, `layout`, `motion`, `contrast`)
5. Inspeção visual via `npx hyperframes preview` ou `npx hyperframes snapshot`
6. `npx hyperframes render -o dist/<slug>.mp4`
7. `npx hyperframes clean` (manutenção opcional de caches)
