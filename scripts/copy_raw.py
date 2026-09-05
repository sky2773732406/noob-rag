# scripts/copy_raw.py
# 任务：把 D 盘数据集2 里的 docx/txt 复制到项目 data/raw/
import shutil,pathlib

SRC = pathlib.Path(r"D:\2026050800068031\B题\B题数据集\数据集\数据集2：后续流入的半结构化记录数据")
DST = pathlib.Path("E:\项目实践\RAG-Summer\data\\raw")
DST.mkdir(parents=True, exist_ok=True)
EXTS = {".docx", ".txt",".pdf"}

for f in SRC.iterdir():
    if f.suffix.lower() in EXTS:
        shutil.copy2(f, DST/f.name)

print("已复制",len(list(DST.iterdir())), "个文件")