import os, zipfile
root = r"C:\Users\24246\Downloads\project1-学生版\project3-blog\report"
out = os.path.join(root, "project3-report-overleaf.zip")
figs = ["01_guest_home.png","02_guest_post.png","03_guest_new_redirect_login.png",
        "08_mina_edit_form_prefilled.png","10_mina_home_after_edit.png","12_kai_edit_forbidden.png"]
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.write(os.path.join(root, "main.tex"), "main.tex")
    for n in figs:
        z.write(os.path.join(root, "figs", n), "figs/" + n)
    z.write(os.path.join(root, "main.pdf"), "main.pdf")
print("zip:", out, os.path.getsize(out), "bytes")
with zipfile.ZipFile(out) as z:
    for i in z.infolist():
        print("  ", i.filename, i.file_size)
