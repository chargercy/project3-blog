import re, os
p = r"C:\Users\24246\Downloads\project1-学生版\project3-blog\report\main.tex"
s = open(p, encoding="utf-8").read()
print("chars:", len(s))
print("open braces:", s.count("{"), "close:", s.count("}"))
for m in re.finditer(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}", s):
    f = os.path.join(os.path.dirname(p), m.group(1))
    print(("OK " if os.path.exists(f) else "MISSING ") + m.group(1))
labels = re.findall(r"\\label\{([^}]*)\}", s)
refs = re.findall(r"\\(?:ref|eqref)\{([^}]*)\}", s)
print("labels:", labels)
print("refs:", refs)
print("undefined refs:", [r for r in refs if r not in labels])
print("begin/end:", s.count("\\begin{"), s.count("\\end{"))
