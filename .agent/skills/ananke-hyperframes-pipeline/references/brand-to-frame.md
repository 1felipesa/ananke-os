# Ponte de Identidade: `brand-guidelines.md` → `frame.md`

A skill oficial `hyperframes-creative` lê nativamente `frame.md` (precedência: `frame.md` → `design.md` → `DESIGN.md`), onde o **frontmatter YAML** define os tokens normativos e o corpo traz contexto visual.

Sempre que `./.specify/brand-guidelines.md` (ou outro guideline indicado pelo operador) existir, converta-o para `./videos/<slug>/frame.md` antes de escrever HTML.

---

## Mapeamento Rápido

| Origem (`brand-guidelines.md`) | Destino (`videos/<slug>/frame.md`) |
| :--- | :--- |
| Paleta principal / secundária / acento / fundo / texto | `colors:` no frontmatter YAML |
| Fontes Display e Body | `typography:` + arquivos locais em `videos/<slug>/fonts/` |
| Raios de borda, sombras, espaçamento | `tokens:` no frontmatter YAML |
| Tom de voz e personalidade | `tone:` + seção narrativa de direção de arte |
| Restrições legais / selos obrigatórios | Seção **Guardrails** (ex.: selo `"Ilustrativo / Simulação"`) |

---

## Template `videos/<slug>/frame.md`

```markdown
---
brand: "<Nome do Projeto>"
format: "16:9 | 9:16 | 1:1"
colors:
  background: "#0B0D12"
  surface: "#141821"
  primary: "#4F46E5"
  accent: "#10B981"
  text: "#F8FAFC"
  muted: "#94A3B8"
typography:
  display: "Plus Jakarta Sans"
  body: "Inter"
  source: "local @font-face in ./fonts/"
tone: "<técnico | editorial | energético | minimalista>"
constraints:
  require_audio_when_narrated: true
  illustrative_badge_for_mock_data: true
---

## Direção de Arte

- **Estética:** Derivar da marca e do assunto — nunca aplicar glassmorphism escuro por padrão.
- **Composição:** Seguir `hyperframes-creative/references/house-style.md` e `video-composition.md`.
- **Áreas seguras de legenda:**
  - `9:16` (`1080×1920`): evitar faixa inferior da UI (`>= 1520px`) e borda direita de botões (`>= 940px`).
  - `16:9` (`1920×1080`): margem lateral `>= 96px` e margem inferior `>= 72px`.
  - `1:1` (`1080×1080`): margem lateral/inferior `>= 80px`.
```

---

## Regra Crítica de Fontes (`hyperframes-core`)

O `npx hyperframes lint` rejeita qualquer `font-family` nomeado sem `@font-face` apontando para um arquivo local (`font_family_without_font_face`).

- **Opção A (preferida):** copiar `.woff2`/`.ttf` para `videos/<slug>/fonts/` e declarar `@font-face` relativo no CSS.
- **Opção B (rápida/sem download):** usar apenas *system font stack* compatível com o lint.
