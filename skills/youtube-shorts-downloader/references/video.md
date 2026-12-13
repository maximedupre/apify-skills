# Video files with sound

## Choose quality and file size

- Set `preferredResolution` for the main file. After applying limits, the Actor tries higher qualities only if no video is at or below the target. Use `maxResolution` to cap the shorter side of every video.
- Set `maxFileSizeMb` in decimal MB. Omit it or use `0` for no size limit. A positive limit excludes videos of unknown size. The main file must also fit after joining video and audio. Audio-only files are exempt.

## Check the main download

When the Actor joins video and audio, `bestDownloadUrl` points to the video stream alone.

For each row with `mediaFileUrl`, return that link or download it if requested. Report the extension and available quality from `bestFormat`. If the link is missing, report that no main file was saved. The row can still contain details and other files.
