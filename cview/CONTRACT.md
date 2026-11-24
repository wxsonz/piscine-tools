# CONTRACT: cview/

## Job
Draw parsed C as HTML and SVG fragments.

Kind: edge

## Owns
`cview/*.py`, `tests/cview/`.

## Publishes
- `cview_esc(text)`: HTML-escaped text.
- `cview_fn_anchor(fn)`: the id of a function card.
- `cview_svg_graph(nodes, edges, ambiguous, colors, roots, flags)`: call graph.
- `cview_function_card(fn, known, color, ...)`, `cview_source_html(parsed, id, ...)`.
- `cview_page(title, body, extra_css)`: a whole page, `look/skin.css` inlined.
- `PALETTE`: file colours.

## Uses
- `creader/`: `CTRL`, `C_KEYWORDS`, `IDENT`
- `look/skin.css` (a file)

## Behaviours (one test each)
- **B1** When text holds `<`, `&` or a quote, then it is escaped.
- **B2** When the graph has no functions, then it says so.
- **B3** When a page is made, then it needs no other file but its fonts.
- **B4** When source is drawn, then every line has its own id.

## Rules here
Strings in, strings out; reads only `look/skin.css`.

## Done when
`python3 check/run.py` passes.
