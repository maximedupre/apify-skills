# Match album editions

Check `albumName` and `albumArtists` against each requested release. Allow several matches per search term to find different editions. If several editions fit, flag the ambiguity and list each distinct `albumId` separately.

Count each ID once across searches. Each total covers every track on that release, so adding editions can count shared tracks twice.
