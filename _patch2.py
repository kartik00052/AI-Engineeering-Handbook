p=r"C:\Users\karti\OneDrive\Documents\Desktop\handbook\build\generate_ai_engineering_pdf.py"
s=open(p,encoding='utf-8').read()
# avoid duplicate style names
s=s.replace("styles.add(ParagraphStyle('Code'", "if 'CodeBlockText' not in styles: styles.add(ParagraphStyle('CodeBlockText'")
s=s.replace("styles['Code']", "styles['CodeBlockText']")
# also guard all adds
repls = [
    ("styles.add(ParagraphStyle('BookTitle'","if 'BookTitle' not in styles: styles.add(ParagraphStyle('BookTitle'"),
    ("styles.add(ParagraphStyle('BookSub'","if 'BookSub' not in styles: styles.add(ParagraphStyle('BookSub'"),
    ("styles.add(ParagraphStyle('BookAuthor'","if 'BookAuthor' not in styles: styles.add(ParagraphStyle('BookAuthor'"),
    ("styles.add(ParagraphStyle('BookMeta'","if 'BookMeta' not in styles: styles.add(ParagraphStyle('BookMeta'"),
    ("styles.add(ParagraphStyle('TOCHeading'","if 'TOCHeading' not in styles: styles.add(ParagraphStyle('TOCHeading'"),
    ("styles.add(ParagraphStyle('Chapter'","if 'Chapter' not in styles: styles.add(ParagraphStyle('Chapter'"),
    ("styles.add(ParagraphStyle('Section'","if 'Section' not in styles: styles.add(ParagraphStyle('Section'"),
    ("styles.add(ParagraphStyle('Subsection'","if 'Subsection' not in styles: styles.add(ParagraphStyle('Subsection'"),
    ("styles.add(ParagraphStyle('BodyJ'","if 'BodyJ' not in styles: styles.add(ParagraphStyle('BodyJ'"),
    ("styles.add(ParagraphStyle('BodyL'","if 'BodyL' not in styles: styles.add(ParagraphStyle('BodyL'"),
    ("styles.add(ParagraphStyle('Small'","if 'Small' not in styles: styles.add(ParagraphStyle('Small'"),
    ("styles.add(ParagraphStyle('CodeMeta'","if 'CodeMeta' not in styles: styles.add(ParagraphStyle('CodeMeta'"),
    ("styles.add(ParagraphStyle('Cell'","if 'Cell' not in styles: styles.add(ParagraphStyle('Cell'"),
    ("styles.add(ParagraphStyle('CellHdr'","if 'CellHdr' not in styles: styles.add(ParagraphStyle('CellHdr'"),
    ("styles.add(ParagraphStyle('Note'","if 'Note' not in styles: styles.add(ParagraphStyle('Note'"),
    ("styles.add(ParagraphStyle('Caption'","if 'Caption' not in styles: styles.add(ParagraphStyle('Caption'"),
]
for a,b in repls: s=s.replace(a,b)
open(p,'w',encoding='utf-8').write(s)
print('ok')
