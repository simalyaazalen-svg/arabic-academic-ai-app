import html
from app.schemas import ProcessedDocument

TITLE_COLORS = {
    1: "#153e75",
    2: "#7c2d12",
    3: "#166534",
}


def _safe(value: str) -> str:
    return html.escape(value or "", quote=True)


def build_document_html(doc: ProcessedDocument) -> str:
    toc_items = []
    content_items = []

    for index, section in enumerate(doc.sections, start=1):
        anchor = f"section-{index}"
        color = TITLE_COLORS.get(section.level, "#153e75")
        indent_class = f"toc-level-{section.level}"
        heading_tag = f"h{min(section.level + 1, 4)}"
        title = _safe(section.title)

        toc_items.append(
            f'<li class="{indent_class}"><a href="#{anchor}">{title}</a></li>'
        )

        paragraphs = "\n".join(
            f"<p>{_safe(paragraph)}</p>" for paragraph in section.paragraphs if paragraph.strip()
        )
        content_items.append(
            f"""
            <section class="section level-{section.level}" id="{anchor}">
              <{heading_tag} style="color:{color}">{title}</{heading_tag}>
              {paragraphs}
            </section>
            """
        )

    keywords = "، ".join(_safe(keyword) for keyword in doc.keywords)
    abstract = _safe(doc.abstract)
    subtitle = _safe(doc.subtitle)

    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8" />
  <title>{_safe(doc.title)}</title>
  <style>
    @page {{
      size: A4;
      margin: 24mm 20mm 22mm 20mm;
      @bottom-center {{
        content: "صفحة " counter(page) " من " counter(pages);
        font-family: "Noto Naskh Arabic", "Amiri", serif;
        font-size: 10pt;
        color: #475569;
      }}
    }}

    * {{ box-sizing: border-box; }}

    body {{
      direction: rtl;
      unicode-bidi: embed;
      font-family: "Noto Naskh Arabic", "Amiri", "Times New Roman", serif;
      font-size: 14.5pt;
      line-height: 1.95;
      color: #111827;
      background: #ffffff;
      text-align: right;
    }}

    .cover {{
      min-height: 210mm;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      text-align: center;
      page-break-after: always;
      border: 1px solid #dbeafe;
      padding: 28mm 18mm;
    }}

    .cover h1 {{
      margin: 0 0 18px;
      font-size: 30pt;
      color: #153e75;
      line-height: 1.5;
    }}

    .cover .subtitle {{
      font-size: 16pt;
      color: #475569;
    }}

    .meta-box {{
      width: 82%;
      margin-top: 36px;
      padding: 18px 24px;
      border-top: 2px solid #bfdbfe;
      border-bottom: 2px solid #bfdbfe;
      color: #334155;
    }}

    .toc {{
      page-break-after: always;
    }}

    .toc h2, .abstract h2 {{
      color: #153e75;
      border-bottom: 2px solid #bfdbfe;
      padding-bottom: 8px;
      margin-bottom: 18px;
      font-size: 21pt;
    }}

    .toc ol {{
      list-style: none;
      padding: 0;
      margin: 0;
    }}

    .toc li {{
      margin: 8px 0;
      font-size: 13.5pt;
    }}

    .toc-level-2 {{ padding-right: 18px; }}
    .toc-level-3 {{ padding-right: 36px; font-size: 12.5pt; }}

    .toc a {{
      text-decoration: none;
      color: #111827;
    }}

    .toc a::after {{
      content: leader('.') target-counter(attr(href), page);
      color: #64748b;
    }}

    .abstract {{
      page-break-after: always;
    }}

    .keywords {{
      margin-top: 22px;
      padding: 12px 16px;
      background: #f8fafc;
      border-right: 4px solid #153e75;
    }}

    h2, h3, h4 {{
      font-weight: 700;
      page-break-after: avoid;
      line-height: 1.45;
      margin: 24px 0 10px;
    }}

    h2 {{
      font-size: 21pt;
      border-bottom: 1.5px solid #dbeafe;
      padding-bottom: 6px;
    }}

    h3 {{ font-size: 18pt; }}
    h4 {{ font-size: 16pt; }}

    p {{
      margin: 0 0 12px;
      text-align: justify;
      text-justify: inter-word;
    }}

    .section {{
      page-break-inside: avoid;
      margin-bottom: 16px;
    }}
  </style>
</head>
<body>
  <main>
    <section class="cover">
      <h1>{_safe(doc.title)}</h1>
      <div class="subtitle">{subtitle}</div>
      <div class="meta-box">وثيقة أكاديمية منسقة آلياً</div>
    </section>

    <section class="toc">
      <h2>فهرس المحتويات</h2>
      <ol>
        {''.join(toc_items)}
      </ol>
    </section>

    {f'<section class="abstract"><h2>الملخص</h2><p>{abstract}</p>{f"<div class=\"keywords\"><strong>الكلمات المفتاحية:</strong> {keywords}</div>" if keywords else ""}</section>' if abstract else ''}

    {''.join(content_items)}
  </main>
</body>
</html>"""
