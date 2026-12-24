#set page(paper: "a4", margin: (left: 24mm, right: 24mm, top: 22mm, bottom: 20mm), header: align(right)[#text(size: 8pt, fill: rgb("#657B83"))[信息论与编码 · 期末复习精讲]], footer: context align(center)[#text(size: 9pt, fill: rgb("#657B83"))[#counter(page).display()]])
#set text(font: ("SimSun", "Microsoft YaHei"), size: 11pt, lang: "zh", fill: rgb("#26343D"))
#set par(justify: true, leading: 0.62em, spacing: 0.65em, first-line-indent: 0pt)
#set heading(numbering: "1.1")
#let ink = rgb("#1D4A56")
#let accent = rgb("#168879")
#show heading.where(level: 1): it => block(sticky: true, above: 12pt, below: 17pt)[
  #rect(width: 100%, fill: ink, radius: 2pt, inset: 14pt)[#text(font: "Microsoft YaHei", size: 19pt, weight: "bold", fill: white)[#if it.numbering != none { counter(heading).display(); [ · ] }#it.body]]
]
#show heading.where(level: 2): it => block(above: 12pt, below: 6pt)[#text(font: "Microsoft YaHei", size: 13pt, weight: "bold", fill: ink)[#counter(heading).display() #it.body]]
#let source(body) = text(size: 8.5pt, fill: rgb("#677982"))[资料 · #body]
#let box(title, body) = block(width: 100%, fill: rgb("#F0F7F5"), stroke: (left: 2pt + accent), inset: 9pt, radius: 2pt, above: 6pt, below: 8pt, breakable: false)[
  #text(font: "Microsoft YaHei", weight: "bold", fill: accent)[#title]
  #v(4pt)
  #body
]
#let exercise(title, file) = block(width: 100%, stroke: 0.6pt + rgb("#A8C1BE"), radius: 2pt, inset: 10pt, breakable: false, above: 10pt, below: 12pt)[
  #text(font: "Microsoft YaHei", weight: "bold", fill: ink)[#title]
  #v(3pt)
  #source[2026期中复习参考.pdf]
  #v(6pt)
  #image(file, width: 100%)
]
#let graphic(file, caption) = figure(image(file, width: 76%), caption: caption)
