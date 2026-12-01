# Batch sources

For playlists, set `findBy` to `playlist` and pass full YouTube `/playlist?list=...` links in `playlistUrls`. Convert a watch link with a playlist ID into this form.

```json
{"resultType":"videoWithSound","findBy":"playlist","playlistUrls":[{"url":"https://www.youtube.com/playlist?list=PLObrtcm1Kw6MUrlLNDbK9QRg8VDJg0gOW"}],"resolution":"1080p","videoFormat":"mp4","maxItems":3}
```

For channels, set `findBy` to `channel` and pass handles or HTTPS channel home links in `channels`. The Actor opens the Videos and Shorts tabs.

```json
{"resultType":"videoWithSound","findBy":"channel","channels":["@YouTube"],"resolution":"720p","videoFormat":"webm","maxItems":3}
```
