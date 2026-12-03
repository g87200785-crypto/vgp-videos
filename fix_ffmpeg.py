import io
path = r"C:\Users\Guillermito\MarketingBot\venv\vgp-videos\.github\workflows\publish.yml"
with io.open(path, "r", encoding="utf-8-sig") as f:
    content = f.read()

old = "run: apt-get update && apt-get install -y ffmpeg"
new = "run: sudo apt-get update && sudo apt-get install -y ffmpeg"
if old in content:
    content = content.replace(old, new)
    io.open(path, "w", encoding="utf-8-sig").write(content)
    print("✅ FFmpeg step updated to sudo")
else:
    print("❌ Pattern not found")
