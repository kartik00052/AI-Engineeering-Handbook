import os, re, json, hashlib, subprocess, textwrap
from pathlib import Path
from datetime import datetime

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, PageBreak, 
    ListFlowable, ListItem, Preformatted, Table, TableStyle, KeepTogether, Image, NextPageTemplate
)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.platypus import Flowable
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit

from pygments import lex
from pygments.lexers import get_lexer_by_name, guess_lexer, TextLexer
from pygments.styles import get_style_by_name

BASE = Path(r"C:\Users\karti\OneDrive\Documents\Desktop\handbook")
BUILD = BASE / "build"
DIAG = BUILD / "diagrams"
DIAG.mkdir(parents=True, exist_ok=True)
OUT = BASE / "AI_Engineering.pdf"

# cover image
COVER_IMG = BASE / "imageAI_files" / "neuralnets_0.jpg"
if not COVER_IMG.exists():
    # fallback
    COVER_IMG = BASE / "imageAI_files" / "cover_art_landscape.jpg"

styles = getSampleStyleSheet()
# Colors
NAVY = colors.HexColor('#0B1F3A')
BLUE = colors.HexColor('#1F5AA6')
LIGHT = colors.HexColor('#EAF2FB')
GRAY = colors.HexColor('#444444')
CODEBG = colors.HexColor('#F5F7FA')
WARNBG = colors.HexColor('#FFF8E6')
NOTEBG = colors.HexColor('#EEF7FF')

def add_styles():
    if 'BookTitle' not in styles: styles.add(ParagraphStyle('BookTitle', fontName='Helvetica-Bold', fontSize=30, leading=36, alignment=TA_CENTER, textColor=colors.white, spaceAfter=18))
    if 'BookSub' not in styles: styles.add(ParagraphStyle('BookSub', fontName='Helvetica', fontSize=14, leading=18, alignment=TA_CENTER, textColor=colors.HexColor('#D7E8FF'), spaceAfter=12))
    if 'BookAuthor' not in styles: styles.add(ParagraphStyle('BookAuthor', fontName='Helvetica-Bold', fontSize=14, leading=18, alignment=TA_CENTER, textColor=colors.white, spaceAfter=6))
    if 'BookMeta' not in styles: styles.add(ParagraphStyle('BookMeta', fontName='Helvetica', fontSize=10, leading=14, alignment=TA_CENTER, textColor=colors.HexColor('#D7E8FF'), spaceAfter=4))
    if 'TOCHeading' not in styles: styles.add(ParagraphStyle('TOCHeading', fontName='Helvetica-Bold', fontSize=20, leading=24, textColor=NAVY, spaceBefore=6, spaceAfter=12))
    if 'Chapter' not in styles: styles.add(ParagraphStyle('Chapter', fontName='Helvetica-Bold', fontSize=22, leading=26, textColor=NAVY, spaceBefore=8, spaceAfter=10))
    if 'Section' not in styles: styles.add(ParagraphStyle('Section', fontName='Helvetica-Bold', fontSize=14, leading=18, textColor=BLUE, spaceBefore=8, spaceAfter=5))
    if 'Subsection' not in styles: styles.add(ParagraphStyle('Subsection', fontName='Helvetica-Bold', fontSize=11, leading=14, textColor=NAVY, spaceBefore=6, spaceAfter=3))
    if 'BodyJ' not in styles: styles.add(ParagraphStyle('BodyJ', fontName='Helvetica', fontSize=9.5, leading=13, alignment=TA_JUSTIFY, spaceAfter=6, textColor=colors.black))
    if 'BodyL' not in styles: styles.add(ParagraphStyle('BodyL', fontName='Helvetica', fontSize=9.5, leading=13, alignment=TA_LEFT, spaceAfter=6, textColor=colors.black))
    if 'Small' not in styles: styles.add(ParagraphStyle('Small', fontName='Helvetica', fontSize=8.5, leading=11, alignment=TA_LEFT, spaceAfter=4, textColor=GRAY))
    if 'CodeMeta' not in styles: styles.add(ParagraphStyle('CodeMeta', fontName='Helvetica-Bold', fontSize=8.5, leading=11, textColor=NAVY, spaceBefore=4, spaceAfter=2))
    if 'CodeBlockText' not in styles: styles.add(ParagraphStyle('CodeBlockText', fontName='Courier', fontSize=7.2, leading=9.2, alignment=TA_LEFT, textColor=colors.black))
    if 'Cell' not in styles: styles.add(ParagraphStyle('Cell', fontName='Helvetica', fontSize=7.8, leading=10, alignment=TA_LEFT))
    if 'CellHdr' not in styles: styles.add(ParagraphStyle('CellHdr', fontName='Helvetica-Bold', fontSize=7.8, leading=10, alignment=TA_LEFT, textColor=colors.white))
    if 'Note' not in styles: styles.add(ParagraphStyle('Note', fontName='Helvetica', fontSize=8.8, leading=11.5, alignment=TA_LEFT, textColor=colors.HexColor('#1a1a1a')))
    if 'Caption' not in styles: styles.add(ParagraphStyle('Caption', fontName='Helvetica-Oblique', fontSize=8.5, leading=10.5, alignment=TA_CENTER, textColor=GRAY, spaceAfter=8))

add_styles()

# pygments style
PYG_STYLE = get_style_by_name('friendly')

def sanitize_text(s):
    if s is None: return ''
    repl = {
        '—':'--','–':'-','‘':"'",'’':"'",'“':'"','”':'"',
        '…':'...','→':'->','←':'<-','≥':'>=','≤':'<=',' ':' ',
        '•':'*','✓':'[ok]','✗':'[x]','─':'-','│':'|','├':'+','└':'+',
        '﻿':'',
    }
    for k,v in repl.items():
        s=s.replace(k,v)
    # strip other non-latin1 chars that Helvetica can't handle
    try:
        s.encode('latin-1')
    except UnicodeEncodeError:
        s = s.encode('latin-1', errors='replace').decode('latin-1')
    return s

def esc(s):
    return sanitize_text(s).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')

def md_inline(s):
    # inline code
    s = esc(s)
    s = re.sub(r'`([^`]+)`', lambda m: f'<font name="Courier" color="#0B3D91">{m.group(1)}</font>', s)
    # bold
    s = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'__([^_]+)__', r'<b>\1</b>', s)
    # italics (simple)
    s = re.sub(r'(?<!\*)\*([^*\n]+)\*(?!\*)', r'<i>\1</i>', s)
    # links [text](url)
    s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', lambda m: f'<link href="{m.group(2)}" color="blue"><u>{m.group(1)}</u></link>', s)
    return s


# continue generate_ai_engineering_pdf.py
from reportlab.platypus.doctemplate import _doNothing

class DocWithTOC(BaseDocTemplate):
    def __init__(self, filename, **kw):
        self.allowSplitting = 1
        BaseDocTemplate.__init__(self, filename, **kw)
        self.chapter = ''

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph):
            style = flowable.style.name
            text = flowable.getPlainText()
            if style == 'Chapter':
                self.chapter = text
                key = 'ch-' + hashlib.md5(text.encode()).hexdigest()[:10]
                self.canv.bookmarkPage(key)
                self.canv.addOutlineEntry(text, key, 0, 0)
                self.notify('TOCEntry', (0, text, self.page, key))
            elif style == 'Section':
                key = 'sec-' + hashlib.md5((self.chapter+text).encode()).hexdigest()[:10]
                self.canv.bookmarkPage(key)
                self.canv.addOutlineEntry(text, key, 1, 0)
                self.notify('TOCEntry', (1, text, self.page, key))

    def _footer(self, canv, doc):
        canv.saveState()
        canv.setStrokeColor(colors.HexColor('#C9D6E5'))
        canv.setLineWidth(0.5)
        canv.line(doc.leftMargin, 0.6*inch, A4[0]-doc.rightMargin, 0.6*inch)
        canv.setFont('Helvetica', 8)
        canv.setFillColor(colors.HexColor('#44556B'))
        canv.drawString(doc.leftMargin, 0.42*inch, sanitize_text('Kartik Sharma — AI Engineer | github.com/kartik00052'))
        canv.drawRightString(A4[0]-doc.rightMargin, 0.42*inch, f'Page {doc.page}')
        if getattr(doc, 'chapter', ''):
            canv.setFont('Helvetica-Oblique', 8)
            canv.drawCentredString(A4[0]/2, 0.42*inch, doc.chapter[:90])
        canv.restoreState()


def pyg_style_for(ttype):
    while ttype is not None:
        try:
            st = PYG_STYLE.style_for_token(ttype)
            if st:
                return st
        except Exception:
            pass
        ttype = ttype.parent
    return {}

def code_rich(text, lexer_name='python'):
    try:
        lexer = get_lexer_by_name(lexer_name)
    except Exception:
        try:
            lexer = guess_lexer(text)
        except Exception:
            lexer = TextLexer()
    out = []
    for ttype, value in lex(text, lexer):
        if not value:
            continue
        st = pyg_style_for(ttype)
        color = '#' + st['color'] if st.get('color') else '#111111'
        val = esc(value).replace('\n', '<br/>').replace('  ', '&nbsp;&nbsp;').replace('\t','&nbsp;&nbsp;&nbsp;&nbsp;')
        if not val:
            continue
        tags_open = f'<font name="Courier" size="7" color="{color}">'
        tags_close = '</font>'
        if st.get('bold'):
            tags_open += '<b>'; tags_close = '</b>' + tags_close
        if st.get('italic'):
            tags_open += '<i>'; tags_close = '</i>' + tags_close
        out.append(tags_open + val + tags_close)
    # split by line breaks for Preformatted
    joined = ''.join(out)
    # Preformatted likes plain text; but we need rich markup. Use Paragraph in table-like block per line
    return joined


class CodeBlock(Flowable):
    def __init__(self, code, lexer_name='python', max_width=None, font_size=6.8, leading=8.6):
        Flowable.__init__(self)
        self.code = code.replace('\r\n','\n').rstrip('\n')
        self.lexer_name = lexer_name
        self.font_size = font_size
        self.leading = leading
        self.max_width = max_width
        self.lines = self.code.split('\n')
        self._wrapped = []

    def wrap(self, availWidth, availHeight):
        if self._wrapped:
            return self.width, self.height
        self.width = self.max_width or availWidth
        # rough wrap by characters for Courier
        char_w = self.font_size * 0.6
        max_chars = max(40, int((self.width - 52) / char_w))
        wrapped = []
        for i, line in enumerate(self.lines, 1):
            if line == '':
                wrapped.append((i, ''))
                continue
            # preserve indent
            indent = len(line) - len(line.lstrip(' '))
            chunks = textwrap.wrap(line, width=max_chars, subsequent_indent=' ' * min(indent+2, 8), break_long_words=True, break_on_hyphens=False) or ['']
            for j, ch in enumerate(chunks):
                wrapped.append((i if j==0 else '', ch))
        self._wrapped = wrapped
        self.height = max(20, len(wrapped) * self.leading + 14)
        return self.width, self.height

    def split(self, availWidth, availHeight):
        if not self._wrapped:
            self.wrap(availWidth, availHeight)
        max_lines = int((availHeight - 14) / self.leading)
        if max_lines < 2:
            return []
        if len(self._wrapped) <= max_lines:
            return []
        first = self._wrapped[:max_lines]
        second = self._wrapped[max_lines:]
        def make(lines):
            cb = CodeBlock.__new__(CodeBlock)
            Flowable.__init__(cb)
            cb.code = ''
            cb.lexer_name = self.lexer_name
            cb.font_size = self.font_size
            cb.leading = self.leading
            cb.max_width = self.width
            cb.lines = []
            cb._wrapped = lines
            cb.width = self.width
            cb.height = max(20, len(lines)*self.leading + 14)
            return cb
        return [make(first), make(second)]

    def draw(self):
        canv = self.canv
        canv.saveState()
        canv.setFillColor(colors.HexColor('#F7F9FC'))
        canv.setStrokeColor(colors.HexColor('#C9D6E5'))
        canv.roundRect(0, 0, self.width, self.height, 4, stroke=1, fill=1)
        # line number gutter
        canv.setFillColor(colors.HexColor('#EEF3F8'))
        canv.rect(0, 0, 34, self.height, stroke=0, fill=1)
        canv.setStrokeColor(colors.HexColor('#D7E2EE'))
        canv.line(34,0,34,self.height)
        y = self.height - 10
        for ln, textline in self._wrapped:
            if y < 6:
                break
            canv.setFont('Courier', self.font_size)
            canv.setFillColor(colors.HexColor('#6A7683'))
            if ln != '':
                canv.drawRightString(30, y, str(ln))
            canv.setFillColor(colors.HexColor('#1A1A1A'))
            # draw with simple pygments coloring by tokenizing line (best effort)
            x = 40
            try:
                lexer = get_lexer_by_name(self.lexer_name)
            except Exception:
                lexer = TextLexer()
            for ttype, value in lex(textline, lexer):
                if not value or value.strip() == '' and '\n' in value:
                    continue
                st = pyg_style_for(ttype)
                color = '#' + st['color'] if st.get('color') else '#1A1A1A'
                canv.setFillColor(colors.HexColor(color))
                font = 'Courier-Bold' if st.get('bold') else 'Courier'
                try:
                    canv.setFont(font, self.font_size)
                except Exception:
                    canv.setFont('Courier', self.font_size)
                v = sanitize_text(value.replace('\t','    ')).replace('\n','').replace('\r','')
                if not v:
                    continue
                canv.drawString(x, y, v)
                x += canv.stringWidth(v, font, self.font_size)
            y -= self.leading
        canv.restoreState()


def para(text, style='BodyJ', space=0):
    if not text.strip():
        return Spacer(1, 6)
    return Paragraph(md_inline(text.strip()), styles[style])


def bullet(items, style='BodyL'):
    flow = []
    for it in items:
        flow.append(ListItem(Paragraph(md_inline(it), styles[style]), leftIndent=10))
    return ListFlowable(flow, bulletType='bullet', leftIndent=8, bulletFontSize=6, spaceBefore=2, spaceAfter=4)


def note_box(text, bg=NOTEBG, title='Note'):
    p = Paragraph(f'<b>{esc(title)}:</b> {md_inline(text)}', styles['Note'])
    t = Table([[p]], colWidths=[6.7*inch])
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),bg),('BOX',(0,0),(-1,-1),0.7,colors.HexColor('#9BB7D6')),('PADDING',(0,0),(-1,-1),7)]))
    return t


def render_table(rows):
    if not rows: return None
    # normalize
    n = max(len(r) for r in rows)
    rows = [r + ['']*(n-len(r)) for r in rows]
    data = []
    for i,r in enumerate(rows):
        style = 'CellHdr' if i==0 else 'Cell'
        data.append([Paragraph(md_inline(c.strip()), styles[style]) for c in r])
    # widths
    avail = 6.9*inch
    col = avail / n
    t = Table(data, colWidths=[col]*n, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#1F4E79')),
        ('TEXTCOLOR',(0,0),(-1,0),colors.white),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white, colors.HexColor('#F4F8FC')]),
        ('GRID',(0,0),(-1,-1),0.35,colors.HexColor('#9CB3C9')),
        ('VALIGN',(0,0),(-1,-1),'TOP'),
        ('PADDING',(0,0),(-1,-1),4),
    ]))
    return t


def mermaid_to_image(code, name_hint):
    h = hashlib.md5(code.encode()).hexdigest()[:10]
    safe = re.sub(r'[^a-zA-Z0-9_-]+','-', name_hint)[:40].strip('-') or 'diagram'
    mmd = DIAG / f'{safe}-{h}.mmd'
    png = DIAG / f'{safe}-{h}.png'
    if png.exists() and png.stat().st_size > 1000:
        return png
    mmd.write_text(code, encoding='utf-8')
    # try mmdc
    mmdc = r'C:\Users\karti\AppData\Roaming\npm\mmdc.cmd'
    cmd = [mmdc, '-i', str(mmd), '-o', str(png), '-b', 'white', '-s', '2'] if os.path.exists(mmdc) else ['mmdc','-i',str(mmd),'-o',str(png),'-b','white','-s','2']
    try:
        subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if png.exists() and png.stat().st_size > 1000:
            return png
    except Exception:
        pass
    return None


def md_to_flowables(md_text, chapter_name=''):
    lines = md_text.replace('\r\n','\n').split('\n')
    i=0
    flow=[]
    in_code=False
    code_lang='text'
    code_lines=[]
    in_table=False
    table_rows=[]
    para_buf=[]
    list_buf=[]

    def flush_para():
        nonlocal para_buf
        if para_buf:
            text=' '.join([x.strip() for x in para_buf]).strip()
            if text:
                flow.append(para(text, 'BodyJ'))
            para_buf=[]
    def flush_list():
        nonlocal list_buf
        if list_buf:
            flow.append(bullet(list_buf, 'BodyL'))
            list_buf=[]
    def flush_table():
        nonlocal table_rows, in_table
        if table_rows:
            t=render_table(table_rows)
            if t: flow.append(t); flow.append(Spacer(1,6))
        table_rows=[]; in_table=False

    while i < len(lines):
        line = lines[i]
        # code fence
        if line.strip().startswith('```'):
            fence = line.strip()[3:].strip()
            if not in_code:
                flush_para(); flush_list(); flush_table()
                in_code=True; code_lang=fence or 'text'; code_lines=[]
            else:
                in_code=False
                code = '\n'.join(code_lines)
                if code_lang.lower() in ('mermaid','mmd'):
                    img = mermaid_to_image(code, chapter_name or 'diagram')
                    if img:
                        try:
                            im = Image(str(img))
                            avail_w=6.9*inch
                            scale=min(1.0, avail_w/im.imageWidth, 3.8*inch/im.imageHeight)
                            im.drawWidth=im.imageWidth*scale
                            im.drawHeight=im.imageHeight*scale
                            flow.append(Spacer(1,4))
                            flow.append(im)
                            flow.append(Paragraph('<i>Diagram rendered from Mermaid source.</i>', styles['Caption']))
                        except Exception:
                            flow.append(note_box('Mermaid diagram could not be rendered as image. Source included below.', WARNBG, 'Diagram warning'))
                            flow.append(CodeBlock(code, 'text'))
                    else:
                        flow.append(note_box('Mermaid CLI/rendering unavailable for this diagram; source shown for completeness.', WARNBG, 'Diagram source'))
                        flow.append(CodeBlock(code, 'text'))
                else:
                    lexer = code_lang.lower() if code_lang else 'text'
                    # map common names
                    alias={'js':'javascript','ts':'typescript','py':'python','sh':'bash','powershell':'powershell','ps1':'powershell','yml':'yaml','yaml':'yaml','json':'json','sql':'sql','dockerfile':'dockerfile','env':'ini','md':'markdown','text':'text','':'text'}
                    lexer = alias.get(lexer, lexer)
                    flow.append(CodeBlock(code, lexer))
                    flow.append(Spacer(1,4))
                code_lines=[]; code_lang='text'
            i+=1; continue
        if in_code:
            code_lines.append(line); i+=1; continue

        # table
        if line.strip().startswith('|') and '|' in line.strip()[1:]:
            flush_para(); flush_list()
            cells=[c.strip() for c in line.strip().strip('|').split('|')]
            # skip separator
            if all(re.match(r'^:?-{3,}:?$', c.replace(' ','')) for c in cells):
                in_table=True; i+=1; continue
            table_rows.append(cells); in_table=True; i+=1; continue
        else:
            if in_table:
                flush_table()

        # headings
        m = re.match(r'^(#{1,6})\s+(.*)$', line)
        if m:
            flush_para(); flush_list()
            level=len(m.group(1)); text=m.group(2).strip()
            if level==1:
                flow.append(Paragraph(md_inline(text), styles['Chapter']))
            elif level==2:
                flow.append(Paragraph(md_inline(text), styles['Section']))
            else:
                flow.append(Paragraph(md_inline(text), styles['Subsection']))
            i+=1; continue

        # blockquote / callout
        if line.strip().startswith('>'):
            flush_para(); flush_list()
            quote=line.strip()[1:].strip()
            flow.append(note_box(quote, NOTEBG, 'Note'))
            i+=1; continue

        # list
        lm = re.match(r'^\s*[-*]\s+(.*)$', line)
        if lm:
            flush_para(); list_buf.append(lm.group(1).strip()); i+=1; continue
        nm = re.match(r'^\s*\d+[.)]\s+(.*)$', line)
        if nm:
            flush_para(); list_buf.append(nm.group(1).strip()); i+=1; continue
        else:
            flush_list()

        # hr
        if line.strip() in ('---','***','___'):
            flush_para(); flow.append(Spacer(1,4)); i+=1; continue

        # blank
        if not line.strip():
            flush_para(); i+=1; continue

        para_buf.append(line)
        i+=1

    if in_code and code_lines:
        flow.append(note_box('Unclosed code fence in source; included as-is.', WARNBG, 'Source warning'))
        flow.append(CodeBlock('\n'.join(code_lines), code_lang or 'text'))
    flush_para(); flush_list(); flush_table()
    return flow


CHAPTERS = [
    ("01", "Understanding AI Systems From Scratch", "part-01-understanding-ai-systems.md"),
    ("02", "LLM Fundamentals and Transformer Architecture", "part-02-llm-fundamentals.md"),
    ("03", "Prompt Engineering and Context Engineering", "part-03-prompt-context-engineering.md"),
    ("04", "Embeddings, Vector Databases and RAG", "part-04-embeddings-vector-rag.md"),
    ("05", "Building AI Agents From Scratch", "part-05-agents-from-scratch.md"),
    ("06", "LangChain and LangGraph", "part-06-langchain-langgraph.md"),
    ("07", "Model Context Protocol and Tool Integration", "part-07-mcp-tool-integration.md"),
    ("08A", "Product Architecture Evidence Map", "part-08a-product-architecture-evidence-map.md"),
    ("08", "Architecture of Claude Code, OpenAI Codex and OpenCode", "part-08-coding-agent-engineering.md"),
    ("09", "ChatGPT-Like Assistant Architecture", "part-09-chatgpt-like-assistant-architecture.md"),
    ("10", "Gemini, Gemini CLI and Google Antigravity", "part-10-gemini-gemini-cli-antigravity.md"),
    ("11", "Production Backend Engineering for AI", "part-11-production-backend.md"),
    ("12", "AI Security, Reliability and Evaluation", "part-12-security-reliability-evaluation.md"),
    ("13", "Deployment, Model Serving and Optimization", "part-13-deployment-model-serving.md"),
    ("14", "Complete AI Engineering Technology Stack Comparison", "part-14-technology-stack-comparison.md"),
    ("16", "Advanced AI Engineering Concepts", "part-16-advanced-ai-engineering.md"),
    ("17", "AI Engineer Career and Interview Preparation", "part-17-career-interview-prep.md"),
    ("G", "Complete AI Engineering Glossary", "glossary.md"),
]

CODE_SECTIONS = [
    ("Part 2 - LLM Fundamentals", [
        "code/part-02/tiny_next_token.py",
        "code/part-02/self_attention_tiny.py",
        "code/part-02/agent_loop_toy.py",
    ]),
    ("Part 3 - Prompt/Context Engineering", [
        "code/part-03/prompt_templates.py",
        "code/part-03/structured_output_pydantic.py",
        "code/part-03/tool_call_loop.py",
        "code/part-03/context_budget.py",
    ]),
    ("Part 4 - RAG and Codebase Retrieval", [
        "code/part-04/rag_from_scratch.py",
        "code/part-04/bm25_hybrid_rrf.py",
        "code/part-04/codebase_rag.py",
        "code/part-04/sample_repo/app.py",
        "code/part-04/sample_repo/auth.py",
        "code/part-04/sample_repo/db.py",
        "code/part-04/sample_repo/utils.py",
    ]),
    ("Part 5 - Agents From Scratch", [
        "code/part-05/agent_from_scratch.py",
        "code/part-05/sample_project_calc.py",
        "code/part-05/sample_project_test_calc.py",
    ]),
    ("Part 6 - LangGraph", [
        "code/part-06/langgraph_agent.py",
    ]),
    ("Part 7 - MCP Integration", [
        "code/part-07/mcp_stdio_server.py",
        "code/part-07/mcp_stdio_client.py",
        "code/part-07/mcp_fastapi_server.py",
        "code/part-07/test_mcp_fastapi.py",
        "code/part-07/agent_uses_mcp.py",
    ]),
    ("Part 11 - Production Backend", [
        "code/part-11/fastapi_agent_api.py",
        "code/part-11/test_fastapi_agent_api.py",
    ]),
    ("Part 12 - Security/Evaluation", [
        "code/part-12/tool_policy.py",
        "code/part-12/eval_agent.py",
    ]),
    ("Part 13 - Deployment Configs", [
        "code/part-13/Dockerfile",
        "code/part-13/docker-compose.yml",
        "code/part-13/github-actions-ci.yml",
        "code/part-13/.env.example",
    ]),
]

FILE_DESCRIPTIONS = {
    "code/part-02/tiny_next_token.py": "A tiny bigram next-token generator showing probabilistic token selection and temperature intuition.",
    "code/part-02/self_attention_tiny.py": "A minimal self-attention calculation showing scores, softmax weights, and weighted outputs.",
    "code/part-02/agent_loop_toy.py": "A toy agent loop contrasting one-shot response with tool-call -> observation -> final answer.",
    "code/part-03/prompt_templates.py": "Builds structured system/developer/user/few-shot messages for a review task.",
    "code/part-03/structured_output_pydantic.py": "Validates LLM-style JSON output using Pydantic schemas and shows validation errors.",
    "code/part-03/tool_call_loop.py": "Demonstrates a function-calling loop with schema validation and tool-result feedback.",
    "code/part-03/context_budget.py": "Prioritizes context sections under a token budget (heuristic estimator).",
    "code/part-04/rag_from_scratch.py": "End-to-end local RAG: chunking, hashed bag-of-words (lexical, not semantic) retrieval, relevance threshold, cited grounded answer.",
    "code/part-04/bm25_hybrid_rrf.py": "BM25 lexical retrieval + hashed feature-vector search + Reciprocal Rank Fusion + simple metrics (model-free local stand-in).",
    "code/part-04/codebase_rag.py": "Codebase retrieval with AST symbol chunks, hashed lexical vector search, symbol search, and incremental reindex.",
    "code/part-04/sample_repo/app.py": "Sample app entrypoint for codebase RAG indexing/login flow.",
    "code/part-04/sample_repo/auth.py": "Sample auth helper for password hashing and validation.",
    "code/part-04/sample_repo/db.py": "Sample in-memory user store.",
    "code/part-04/sample_repo/utils.py": "Sample error formatting utility.",
    "code/part-05/agent_from_scratch.py": "Complete mini coding agent: planning, tool registry, tool execution, test verification, retries, stop conditions.",
    "code/part-05/sample_project_calc.py": "Buggy calculator fixture (add uses subtraction) for agent repair demo.",
    "code/part-05/sample_project_test_calc.py": "Test fixture asserting add(2,3)==5.",
    "code/part-06/langgraph_agent.py": "LangGraph StateGraph with planner/coder/tester nodes, conditional routing, and checkpointing.",
    "code/part-07/mcp_stdio_server.py": "Minimal MCP-style JSON-RPC stdio simulation (subset pinned to 2024-11-05) exposing tools/resources.",
    "code/part-07/mcp_stdio_client.py": "Minimal stdio JSON-RPC client that initializes, lists tools, and calls tools.",
    "code/part-07/mcp_fastapi_server.py": "FastAPI JSON-RPC simulation exposing MCP-style methods over HTTP POST /mcp (pinned to 2024-11-05; not Streamable HTTP/OAuth/SDK).",
    "code/part-07/test_mcp_fastapi.py": "Smoke test for the FastAPI MCP-style JSON-RPC simulation using TestClient.",
    "code/part-07/agent_uses_mcp.py": "Toy agent that discovers tools via JSON-RPC then selects and invokes them.",
    "code/part-11/fastapi_agent_api.py": "Minimal FastAPI agent backend with session chat, SSE streaming, and background job endpoint.",
    "code/part-11/test_fastapi_agent_api.py": "Smoke test for the FastAPI agent API endpoints.",
    "code/part-12/tool_policy.py": "Policy gate for tool execution: allowlist, workspace path checks, command restrictions, approval flags.",
    "code/part-12/eval_agent.py": "Tiny evaluation harness for pass/fail agent cases and pass-rate reporting.",
    "code/part-13/Dockerfile": "Container image definition for FastAPI service.",
    "code/part-13/docker-compose.yml": "Local multi-service stack (API, worker, Postgres, Redis, Ollama).",
    "code/part-13/github-actions-ci.yml": "CI workflow for lint/tests/eval/build.",
    "code/part-13/.env.example": "Example environment variables for local deployment.",
}

def code_purpose(path):
    p = path.replace('\\','/')
    return FILE_DESCRIPTIONS.get(p, 'Supporting source/config file used by the handbook.')


def explain_block_for_code(path, code):
    p = path.replace('\\','/')
    lines = code.splitlines()
    imports = [l for l in lines if l.startswith('import ') or l.startswith('from ')]
    funcs = [re.sub(r'def\s+([A-Za-z_0-9]+)\s*\(.*', r'\1', l) for l in lines if l.startswith('def ')]
    classes = [re.sub(r'class\s+([A-Za-z_0-9]+).*', r'\1', l) for l in lines if l.startswith('class ')]
    has_main = any('__main__' in l for l in lines)
    low = p.lower()
    is_config = not low.endswith('.py')
    is_fixture = ('sample_repo' in low or 'sample_project' in low)
    bullets = []
    if is_config:
        if low.endswith('dockerfile'):
            bullets.append('Build recipe: base image, working directory, dependency install, user, exposed port, startup command.')
            bullets.append('Requires matching requirements.txt and application package to build successfully.')
        elif low.endswith(('.yml', '.yaml')) and 'github-actions' in low:
            bullets.append('CI workflow: lint, tests, eval gate, and container build steps.')
            bullets.append('Requires the referenced requirements.txt and eval/run_evals.py to pass.')
        elif low.endswith(('.yml', '.yaml')):
            bullets.append('Compose services, ports, environment, volumes, and dependencies.')
            bullets.append('Add healthchecks/readiness and secret management before production use.')
        elif '.env' in low:
            bullets.append('Runtime environment variables for local development only.')
            bullets.append('Replace placeholder secrets via a secret manager; never commit real credentials.')
        return bullets
    if is_fixture:
        bullets.append('Small sample/fixture file used by a demo; not a standalone entrypoint.')
        if classes:
            bullets.append('Classes: ' + ', '.join(classes))
        if funcs:
            bullets.append('Functions: ' + ', '.join(funcs[:14]))
        return bullets
    if imports:
        bullets.append('Imports/dependencies: ' + ', '.join(imports[:10]) + (' ...' if len(imports)>10 else ''))
    if classes:
        bullets.append('Classes: ' + ', '.join(classes))
    if funcs:
        bullets.append('Functions: ' + ', '.join(funcs[:14]) + (' ...' if len(funcs)>14 else ''))
    if has_main:
        bullets.append('Includes a runnable `__main__` demo/test entrypoint.')
    bullets.append('Execution flow: inputs/config -> core logic/functions -> output/side effects (print, API response, file change, or result object).')
    bullets.append('Common mistakes: wrong path/env vars, missing dependencies, schema mismatch, no validation, or skipping tests.')
    bullets.append('Connection to AI systems: this pattern appears in real agent backends (context building, tool execution, retrieval, policy gates, eval, or deployment).')
    return bullets


def cover_story():
    flow = []
    flow.append(Spacer(1, 0.9*inch))
    if COVER_IMG.exists():
        try:
            im = Image(str(COVER_IMG))
            max_w = 6.5*inch
            max_h = 3.2*inch
            scale = min(max_w/im.imageWidth, max_h/im.imageHeight)
            im.drawWidth = im.imageWidth*scale
            im.drawHeight = im.imageHeight*scale
            # center by table
            t = Table([[im]], colWidths=[6.8*inch])
            t.setStyle(TableStyle([('ALIGN',(0,0),(-1,-1),'CENTER'),('BOX',(0,0),(-1,-1),1,colors.HexColor('#6FA7E8')),('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#102948')),('PADDING',(0,0),(-1,-1),6)]))
            flow.append(t)
            flow.append(Spacer(1, 0.2*inch))
        except Exception:
            pass
    flow.append(Paragraph('THE COMPLETE AI ENGINEERING HANDBOOK', styles['BookTitle']))
    flow.append(Paragraph('From LLM Fundamentals to Engineering ChatGPT, Claude Code, OpenAI Codex, Gemini and Autonomous AI Agents', styles['BookSub']))
    flow.append(Spacer(1, 0.15*inch))
    flow.append(Paragraph('Made by Kartik Sharma - AI Engineer', styles['BookAuthor']))
    flow.append(Paragraph('<link href="https://github.com/kartik00052" color="#A9D1FF"><u>github.com/kartik00052</u></link>', styles['BookMeta']))
    flow.append(Spacer(1, 0.25*inch))
    meta = [
        'A practical, evidence-aware textbook combining AI fundamentals, LLM internals, RAG, agent systems, MCP, backend engineering, security, deployment, and real Python implementations.',
        f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M")}',
        'Educational use. Verify product-specific claims against official docs/source.'
    ]
    for m in meta:
        flow.append(Paragraph(m, styles['BookMeta']))
    flow.append(Spacer(1, 0.5*inch))
    flow.append(Paragraph('Standalone PDF: theory + diagrams + complete source code + explanations.', styles['BookMeta']))
    flow.append(NextPageTemplate('All'))
    flow.append(PageBreak())
    return flow


def front_matter_story():
    flow=[]
    flow.append(Paragraph('About This Handbook', styles['Chapter']))
    flow.append(para('This PDF combines the handbook Markdown chapters and the actual Python/configuration source files in the `handbook/` directory into one learning artifact. It is designed to teach both concepts and implementation.', 'BodyJ'))
    flow.append(para('Evidence labels used in architecture/product claims: [V] Verified source, [O] Open-source evidence, [D] Documented capability, [I] Inference. Proprietary internals are not invented.', 'BodyJ'))
    flow.append(note_box('The CODEPILOT project was intentionally skipped in the source material. This PDF does not claim CODEPILOT was implemented; it is listed only as a future project.', WARNBG, 'Project status'))
    flow.append(Paragraph('How to Use This Book', styles['Section']))
    flow.append(bullet([
        'Read Parts 1-2 for AI/LLM foundations.',
        'Read Parts 3-5 for prompt/context, RAG, and agent engineering.',
        'Read Parts 6-10 for LangGraph, MCP, and real product architectures.',
        'Read Parts 11-14 for production backend, security, deployment, and stack decisions.',
        'Use Part 16-17 and the Glossary for advanced topics and interview prep.',
        'Study the "Complete Code Appendix" for full runnable source code and explanations.'
    ]))
    flow.append(Paragraph('Learning Prerequisites', styles['Section']))
    flow.append(bullet([
        'Basic Python programming (functions, classes, modules).',
        'Basic command line and Git familiarity.',
        'Basic web/API concepts (HTTP, JSON).',
        'No advanced ML math required, but curiosity helps.'
    ]))
    flow.append(PageBreak())
    return flow


def toc_story():
    flow=[]
    flow.append(Paragraph('Table of Contents', styles['TOCHeading']))
    toc = TableOfContents()
    toc.levelStyles = [
        ParagraphStyle(name='TOCLevel0', fontName='Helvetica-Bold', fontSize=9.5, leading=12, leftIndent=0, firstLineIndent=0, spaceBefore=2, textColor=NAVY),
        ParagraphStyle(name='TOCLevel1', fontName='Helvetica', fontSize=8.8, leading=11, leftIndent=12, firstLineIndent=0, spaceBefore=0, textColor=colors.black),
    ]
    flow.append(toc)
    flow.append(PageBreak())
    return flow, toc


def source_validation_story(included_files, missing_files, diagram_count):
    flow=[]
    flow.append(Paragraph('Source Inclusion and Validation Report', styles['Chapter']))
    flow.append(para('This section records source files inspected/included during PDF generation.', 'BodyL'))
    rows=[['Type','Count/Status']]
    rows.append(['Markdown chapters included', str(len([f for f in included_files if f.endswith('.md')]))])
    rows.append(['Python/config/code files included', str(len([f for f in included_files if not f.endswith('.md')]))])
    rows.append(['Diagrams rendered (Mermaid->image)', str(diagram_count)])
    rows.append(['Missing requested files', str(len(missing_files))])
    rows.append(['Output PDF', 'AI_Engineering.pdf'])
    rows.append(['Author', 'Kartik Sharma - AI Engineer'])
    rows.append(['GitHub', 'https://github.com/kartik00052'])
    flow.append(render_table(rows))
    flow.append(Spacer(1,8))
    flow.append(Paragraph('Included files', styles['Section']))
    flow.append(bullet(included_files[:120], 'Small'))
    if len(included_files)>120:
        flow.append(para(f'... and {len(included_files)-120} more files.', 'Small'))
    if missing_files:
        flow.append(Paragraph('Missing files', styles['Section']))
        flow.append(bullet(missing_files, 'Small'))
    else:
        flow.append(note_box('No requested source files were missing during generation. This is an inclusion check only; it does not verify build, lint, tests, or deployment.', NOTEBG, 'Validation'))
    flow.append(PageBreak())
    return flow


def build_code_appendix_story():
    flow=[]
    flow.append(Paragraph('Complete Code Appendix (Full Source + Explanations)', styles['Chapter']))
    flow.append(para('This appendix includes the complete source code for every requested Python implementation and deployment configuration. No code is omitted. Fixture files and illustrative deployment templates are labeled.', 'BodyJ'))
    for section, files in CODE_SECTIONS:
        flow.append(Paragraph(section, styles['Section']))
        for rel in files:
            p = BASE / rel.replace('/', os.sep)
            if not p.exists():
                flow.append(note_box(f'Missing file: {rel}', WARNBG, 'Missing'))
                continue
            code = p.read_text(encoding='utf-8', errors='replace')
            flow.append(Paragraph(f'File: {rel}', styles['Subsection']))
            flow.append(para(f'Purpose: {code_purpose(rel)}', 'BodyL'))
            # concept/use
            concept = 'Implementation/demo supporting the corresponding handbook chapter.'
            if 'part-02' in rel: concept='LLM internals intuition: token generation, attention, agent loop basics.'
            elif 'part-03' in rel: concept='Prompt/context engineering: templates, structured outputs, tool-calling, context budgeting.'
            elif 'part-04' in rel: concept='RAG and codebase retrieval: chunking, embeddings, BM25/hybrid, AST indexing.'
            elif 'part-05' in rel: concept='Agent systems from scratch: tool registry, state/loop, verification, repair.'
            elif 'part-06' in rel: concept='LangGraph orchestration: state graph, conditional routing, checkpointing.'
            elif 'part-07' in rel: concept='MCP/tool integration: JSON-RPC, tool discovery/invocation, FastAPI/agent usage.'
            elif 'part-11' in rel: concept='Production backend API patterns: sessions, streaming, background jobs.'
            elif 'part-12' in rel: concept='Security and evaluation: policy gating, path/command controls, eval harness.'
            elif 'part-13' in rel: concept='Deployment/model serving configuration: containerization, compose stack, CI, env vars.'
            flow.append(para(f'Concept demonstrated: {concept}', 'BodyL'))
            flow.append(para('Why useful: turns chapter theory into executable/inspectable behavior, making debugging and system design concrete.', 'BodyL'))
            # explanation bullets
            for b in explain_block_for_code(rel, code):
                flow.append(para(f'- {b}', 'Small'))
            # IO/observations
            if rel.endswith('.py'):
                flow.append(para('Expected behavior/output: run the script with `python <file>` (or run tests where indicated). Output depends on inputs; demos print intermediate steps/results. See chapter notes for expected sample output.', 'Small'))
            else:
                flow.append(para('Expected behavior/output: configuration consumed by Docker/Compose/GitHub Actions/runtime environment; validates by successful build/deploy/startup.', 'Small'))
            if 'sample_repo' in rel or 'sample_project' in rel:
                flow.append(note_box('This is a sample/fixture file used by a demo; it is intentionally small.', NOTEBG, 'Fixture'))
            if 'part-13' in rel:
                flow.append(note_box('Illustrative deployment template: requires the matching requirements.txt, app.main:app, app.worker, and eval/run_evals.py from your project to build and pass CI. Dev-only secrets must be replaced.', WARNBG, 'Template caveat'))
            flow.append(Paragraph('Complete source code (full, untruncated):', styles['CodeMeta']))
            lexer='python'
            low=rel.lower()
            if low.endswith('.yml') or low.endswith('.yaml'): lexer='yaml'
            elif low.endswith('dockerfile'): lexer='dockerfile'
            elif low.endswith('.env.example') or low.endswith('.env'): lexer='ini'
            elif low.endswith('.md'): lexer='markdown'
            flow.append(CodeBlock(code, lexer))
            flow.append(Spacer(1,6))
    return flow


def build_chapter_story(num, title, md_file, included_files, missing_files, diagram_counter):
    flow=[]
    p = BASE / md_file
    flow.append(Paragraph(f'Chapter {num}: {title}', styles['Chapter']))
    flow.append(para(f'Source file: `{md_file}`', 'Small'))
    if not p.exists():
        missing_files.append(md_file)
        flow.append(note_box(f'Source file not found: {md_file}', WARNBG, 'Missing'))
        flow.append(PageBreak())
        return flow
    md = p.read_text(encoding='utf-8', errors='replace')
    included_files.append(md_file)
    # remove top-level duplicate heading if present
    md_lines = md.splitlines()
    if md_lines and md_lines[0].startswith('# '):
        md = '\n'.join(md_lines[1:])
    chapter_flow = md_to_flowables(md, chapter_name=f'Chapter {num}: {title}')
    # count diagrams by marker
    diagram_counter[0] += sum(1 for x in chapter_flow if isinstance(x, Image))
    flow.extend(chapter_flow)
    flow.append(PageBreak())
    return flow


def build():
    included_files=[]
    missing_files=[]
    diagram_counter=[0]
    story=[]
    story.extend(cover_story())
    story.extend(front_matter_story())
    toc_story_list, toc = toc_story()
    story.extend(toc_story_list)

    # include README and research plan as reference chapters
    for num,title,md in [("R0","Research Snapshot and Production Plan","00-research-and-plan.md"),
                        ("A","Repository Guide (README)","README.md"),
                        ("15","CODEPILOT Project (Intentionally Skipped)","part-15-codepilot-skipped.md")]:
        story.extend(build_chapter_story(num,title,md,included_files,missing_files,diagram_counter))

    for num,title,md in CHAPTERS:
        story.extend(build_chapter_story(num,title,md,included_files,missing_files,diagram_counter))

    # code appendix
    story.extend(build_code_appendix_story())
    # mark code/config files as included
    for _, files in CODE_SECTIONS:
        for rel in files:
            p = BASE / rel.replace('/', os.sep)
            if p.exists():
                included_files.append(rel.replace('\\','/'))
            else:
                missing_files.append(rel.replace('\\','/'))

    story.extend(source_validation_story(included_files, missing_files, diagram_counter[0]))

    doc = DocWithTOC(str(OUT), pagesize=A4, leftMargin=0.55*inch, rightMargin=0.55*inch, topMargin=0.55*inch, bottomMargin=0.8*inch, title='The Complete AI Engineering Handbook', author='Kartik Sharma - AI Engineer')
    # cover has dark background drawn on first page
    def on_cover(canv, doc_):
        canv.saveState()
        canv.setFillColor(colors.HexColor('#0B1F3A'))
        canv.rect(0,0,A4[0],A4[1],stroke=0,fill=1)
        # accent
        canv.setFillColor(colors.HexColor('#123B6D'))
        canv.rect(0,0,A4[0],1.2*inch,stroke=0,fill=1)
        canv.restoreState()
    # first page template
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id='normal')
    doc.addPageTemplates([
        PageTemplate(id='Cover', frames=[frame], onPage=on_cover),
        PageTemplate(id='All', frames=[frame], onPage=doc._footer),
    ])

    doc.multiBuild(story)

    # report files
    report = {
        'pdf': str(OUT),
        'generated_at': datetime.now().isoformat(),
        'included_files_count': len(included_files),
        'missing_files': missing_files,
        'diagrams_rendered': diagram_counter[0],
        'chapters': [md for _,_,md in CHAPTERS],
    }
    (BUILD / 'content_inclusion_report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    # markdown report
    lines = ['# Content Inclusion Report','','## Included files']
    for f in included_files:
        lines.append(f'- {f}')
    lines += ['','## Missing files']
    lines += [f'- {m}' for m in missing_files] or ['- None']
    (BUILD / 'content_inclusion_report.md').write_text('\n'.join(lines), encoding='utf-8')
    return report

if __name__ == '__main__':
    report = build()
    print(json.dumps(report, indent=2))
