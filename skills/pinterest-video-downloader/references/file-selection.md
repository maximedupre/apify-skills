# File selection for pin lookups

- For an MP4, use the `url` of a video entry in `mediaVariants` with `format: mp4`. With `mediaType: both`, a video row can have an image in `downloadUrl`. If no MP4 entry is available, report that the pin has no direct MP4 in the results.
- For an image in mixed-media results, use the `url` of an entry in `mediaVariants` with `type: image`, even when `downloadUrl` points to the MP4. Use the same entries to choose a specific image size by comparing `width` and `height`. Label each returned image link as an image. If the user requested an image and no image entry is available, report that the results contain no image.
- For captions, check `captions` for available track URLs and languages.
- For Idea Pin videos, match each requested page to its `pageNumber` in `ideaPinPages`. The Actor can omit pages with no videos, so array positions can differ from page numbers. For a file request, use the `url` of an entry with `format: mp4` in that page's `videos` list. Report each requested page absent from the results or present without an MP4. For a streaming request, label any M3U8 link as a playlist.
