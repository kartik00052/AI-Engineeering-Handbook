p=r"C:\Users\karti\OneDrive\Documents\Desktop\handbook\build\generate_ai_engineering_pdf.py"
s=open(p,encoding='utf-8').read()
s=s.replace("Made by Kartik Sharma — AI Engineer", "Made by Kartik Sharma - AI Engineer")
s=s.replace("['Author', 'Kartik Sharma — AI Engineer']", "['Author', 'Kartik Sharma - AI Engineer']")
s=s.replace("author='Kartik Sharma — AI Engineer'", "author='Kartik Sharma - AI Engineer'")
open(p,'w',encoding='utf-8').write(s)
print('remaining em dash in raw Paragraphs:', s.count('Kartik Sharma —'))
