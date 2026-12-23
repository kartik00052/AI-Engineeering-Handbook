# PDF Validation Report

- Output: `C:\Users\karti\OneDrive\Documents\Desktop\handbook\AI_Engineering.pdf`
- Pages: 174
- Size: 4.31 MB
- Generator: `build/generate_ai_engineering_pdf.py`
- Generated: 2026-12-23T16:20:02

## Checks
- Valid PDF header/EOF: pass
- Replacement/U+FFFD characters: 0
- Stray ZapfDingbats glyph artifacts in code blocks: 0
- Markdown chapters included: 21 (README, research plan, 17 parts + glossary, CODEPILOT-skipped notice)
- Code/config files included: 31 (runtime scratch `code/part-05/_work_calc` excluded)
- Missing requested source files: 0
- Mermaid diagrams rendered to images: 76 / 76 (0 unrendered); `build/diagrams`: 78 `.mmd` + 78 `.png`
- Cover: title, subtitle, author (Kartik Sharma), GitHub (github.com/kartik00052), cover image from `imageAI_files/neuralnets_0.jpg` (via `imageAI.html`)
- Table of contents and PDF outline bookmarks: present (248 entries)
- Source inclusion and validation report section: present
- Audit corrections applied from `build/audit_correction_report.md` (3 HIGH, 18 MEDIUM, 6 LOW)

## Errors fixed in generator
1. `pyg_style_for` recursive self-call (`pyg_style_for(ttype)`) caused recursion storms; replaced with `PYG_STYLE.style_for_token(ttype)`.
2. `mmdc` used invalid `-w 1600` flag; replaced with `-s 2` and explicit `mmdc.cmd` path (76 diagrams now render).
3. `CodeBlock.draw` emitted Pygments trailing `\n` tokens, producing stray ZapfDingbats glyphs; newlines now skipped.
4. `CodeBlock.wrap` recomputed `_wrapped` for split parts, wiping their content; now preserves pre-split `_wrapped`.
5. `CodeBlock.split` returned `[self]` when content fit, risking layout loops; now returns `[]` to postpone.
6. Duplicate page-template registration in `DocWithTOC.__init__`; removed so `Cover`/`All` templates apply cleanly.
7. Raw em dashes in cover strings produced replacement characters; replaced with plain ASCII.
