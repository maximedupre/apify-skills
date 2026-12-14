# Highest-resolution video from downloadLinks

`downloadUrl` is the file that Facebook labels HD or SD. Facebook often also offers DASH streams with a higher resolution, but these have no sound. To get the sharpest video, join the best video-only stream with the audio stream.

1. In the row, keep the `downloadLinks` items whose `mimeType` starts with `video/`. These are the video-only DASH streams. Items with `mimeType: null` are the files Facebook labels HD and SD.
2. Pick the video stream with the largest `height` (then the largest `bitrate`). Facebook often labels it `Source` or a size such as `720p`.
3. Pick the item whose `mimeType` starts with `audio/`. If there is none, the video has no separate audio stream: use `downloadUrl` instead, and check it for sound as the Gotchas section of SKILL.md describes.
4. Download both files at once, because each link can expire (see `expiresAt`), then join them without re-encoding:

```bash
curl -sSL -o video.mp4 "$VIDEO_URL"
curl -sSL -o audio.mp4 "$AUDIO_URL"
ffmpeg -loglevel error -i video.mp4 -i audio.mp4 -c copy -map 0:v:0 -map 1:a:0 merged.mp4
```

Example: for video `1455419742704462`, the main HD link had about 545 kbps, while the `Source` stream was 576x1024 at about 2266 kbps, and the audio stream had `mimeType: "audio/mp4"`.
