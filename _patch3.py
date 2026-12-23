p=r"C:\Users\karti\OneDrive\Documents\Desktop\handbook\build\generate_ai_engineering_pdf.py"
s=open(p,encoding='utf-8').read()
helper = """def pyg_style_for(ttype):
    while ttype is not None:
        try:
            st = PYG_STYLE.style_for_token(ttype)
            if st:
                return st
        except Exception:
            pass
        ttype = ttype.parent
    return {}

"""
s=s.replace("def code_rich(", helper + "def code_rich(")
s=s.replace("st = PYG_STYLE.style_for_token(ttype)", "st = pyg_style_for(ttype)")
open(p,'w',encoding='utf-8').write(s)
print('ok', s.count('pyg_style_for'))
