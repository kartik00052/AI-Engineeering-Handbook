import io,sys
p=r"C:\Users\karti\OneDrive\Documents\Desktop\handbook\build\generate_ai_engineering_pdf.py"
s=open(p,encoding='utf-8').read()
old = """def esc(s):
    return (s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;'))"""
new = """def sanitize_text(s):
    if s is None: return ''
    repl = {
        '\u2014':'--','\u2013':'-','\u2018':"'",'\u2019':"'",'\u201c':'"','\u201d':'"',
        '\u2026':'...','\u2192':'->','\u2190':'<-','\u2265':'>=','\u2264':'<=','\u00a0':' ',
        '\u2022':'*','\u2713':'[ok]','\u2717':'[x]','\u2500':'-','\u2502':'|','\u251c':'+','\u2514':'+',
        '\ufeff':'',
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
    return sanitize_text(s).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')"""
assert old in s, "not found"
s=s.replace(old,new)
# also sanitize plain code drawing
old2 = """                canv.drawString(x, y, value.replace('\\t','    '))
                x += canv.stringWidth(value.replace('\\t','    '), font if font else 'Courier', self.font_size)"""
new2 = """                v = sanitize_text(value.replace('\\t','    '))
                canv.drawString(x, y, v)
                x += canv.stringWidth(v, font if font else 'Courier', self.font_size)"""
if old2 in s:
    s=s.replace(old2,new2)
# fix CoverBg to not be too aggressive? keep.
open(p,'w',encoding='utf-8').write(s)
print('patched')
