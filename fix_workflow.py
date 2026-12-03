import io

path = r"C:\Users\Guillermito\MarketingBot\venv\vgp-videos\.github\workflows\publish.yml"
with io.open(path, "r", encoding="utf-8-sig") as f:
    content = f.read()

# 1. Agregar paso Install FFmpeg después de Setup Python
old_selenium = """      - name: 🔌 Install Selenium\n        run: pip install selenium"""

new_selenium = """      - name: 🔧 Install FFmpeg\n        run: apt-get update && apt-get install -y ffmpeg\n\n      - name: 🔌 Install Selenium\n        run: pip install selenium"""

if old_selenium in content:
    content = content.replace(old_selenium, new_selenium)
    print("✅ Added FFmpeg install step")
else:
    print("❌ Could not find Install Selenium pattern")

# 2. Reemplazar paso Generate 4 videos
old_gen = """      - name: 🎞️ Generate 4 videos
        env:\n          BASE_CLIP: ${{ github.event.inputs.base_clip_path || 'media/videos/base.mp4' }}\n          AFFILIATE_URL: ${{ github.event.inputs.affiliate_url || 'https://69383z6jy62sey9b8zon0htq6v.hop.clickbank.net' }}\n        run: |\n          chmod +x generate_videos.sh\n          bash generate_videos.sh \"$BASE_CLIP\" \"$AFFILIATE_URL\""""

new_gen = """      - name: 🎞️ Generate 4 videos\n        env:\n          BASE_CLIP: ${{ github.event.inputs.base_clip_path || 'media/videos/base.mp4' }}\n          AFFILIATE_URL: ${{ github.event.inputs.affiliate_url || 'https://69383z6jy62sey9b8zon0htq6v.hop.clickbank.net' }}\n        run: |\n          chmod +x generate_videos.sh\n          bash generate_videos.sh \"$BASE_CLIP\" \"$AFFILIATE_URL\""""

if old_gen in content:
    content = content.replace(old_gen, new_gen)
    print("✅ Workflow patterns ready")
else:
    print("❌ Could not find Generate 4 videos pattern")

with io.open(path, "w", encoding="utf-8-sig") as f:
    f.write(content)

print("✅ Workflow updated successfully")