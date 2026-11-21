---
name: pdf-to-text
description: Cheap PDF/DOCX/PPTX reading. Use BEFORE reading any .pdf (or .docx/.pptx) with the Read tool — convert it to Markdown with Microsoft MarkItDown and read/grep the text instead of rendering pages. Triggers on any PDF the user asks to read, cite, summarize, or search.
---

# Reading PDFs cheaply with MarkItDown

Never open a PDF with the Read tool first — page rendering costs many tokens.

1. Make sure the tool exists (install once per container):
   `command -v markitdown || uv tool install 'markitdown[pdf,docx,pptx]' || pip install 'markitdown[pdf,docx,pptx]'`
2. Convert into a cache next to the file (reuse if the .md is newer than the PDF):
   ```bash
   f="path/to/file.pdf"; out="${f%.*}.md"
   [ "$out" -nt "$f" ] || markitdown "$f" -o "$out"
   wc -w "$out"
   ```
   For a whole folder: `for f in *.pdf; do [ "${f%.*}.md" -nt "$f" ] || markitdown "$f" -o "${f%.*}.md"; done`
3. Read economically: `grep -n -i "keyword" file.md` first, then read only the needed line ranges (`sed -n '120,200p'`). Read the whole .md only when the user needs the full document.
4. Fallback: if the .md is empty or garbled (scanned PDF, image-only pages, important figures/formulas), tell the user and only then read the specific pages with Read (`pages: "3-4"`).
