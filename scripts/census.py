import pathlib,collections

root = pathlib.Path("E:\项目实践\RAG-Summer\data\\raw")
files = list(root.iterdir())
counts = collections.Counter(f.suffix.lower() for f in files)
total = sum(f.stat().st_size for f in files)

print("入库文件总数:",len(files))
for ext,n in counts.most_common():
    print(f"{ext}: {n} 个")
print(f"总体积:{total/1024/1024:.2f} MB")