name: Render Breaking News Video
on:
  repository_dispatch:
    types: [create-video]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Install FFmpeg
        run: sudo apt-get update && sudo apt-get install -y ffmpeg fonts-dejavu
      - name: Generate Video
        env:
          HOOK_TEXT: ${{ github.event.client_payload.hook_text }}
          MOOD_COLOR: ${{ github.event.client_payload.mood_color }}
        run: python3 make_video.py
      - name: Upload Video to Catbox (Free Direct MP4 Link)
        id: upload
        run: |
          URL=$(curl -s -F "reqtype=fileupload" -F "fileToUpload=@output.mp4" https://catbox.moe)
          echo "video_url=$URL" >> $GITHUB_OUTPUT
      - name: Send Video URL back to Activepieces
        run: |
          curl -X POST "${{ github.event.client_payload.webhook_url }}" \
          -H "Content-Type: application/json" \
          -d "{\"video_url\": \"${{ steps.upload.outputs.video_url }}\", \"caption\": \"${{ github.event.client_payload.hook_text }}\"}"
