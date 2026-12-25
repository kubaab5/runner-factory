## Merge clips, add captions and music, get one MP4

**Video Editor API** turns a list of files into a finished video. Send links to your clips and images, and optionally captions, a voiceover and music. You get back a direct MP4 link and a thumbnail. No watermark and nothing to install.

It is made for automations: Reels, Shorts and TikTok pipelines, AI video workflows, product clips, and anything you would otherwise script with FFmpeg.

## What it does

- **Merges** up to 60 video clips and images in the order you give
- **Trims** each clip with `start` and `end`
- **Resizes** to 9:16, 1:1, 4:5 or 16:9 with crop, blurred background or black bars
- **Burns in captions** from SRT, an SRT link or plain text, in three styles and any color
- **Adds a voiceover and music.** Music loops, gets quieter under the voice and fades out
- **Fades** between clips
- **Matches the length** of the video to the voiceover

## Example input

```json
{
  "clips": [
    { "url": "https://example.com/intro.mp4", "start": 2, "end": 6 },
    { "url": "https://example.com/photo.jpg", "duration": 3 },
    { "url": "https://example.com/outro.mp4" }
  ],
  "format": "9:16",
  "fit": "blur",
  "transition": "0.4",
  "captions": "Three clips. One request. Ready to post.",
  "musicUrl": "https://example.com/track.mp3",
  "musicVolume": 20
}
```

Just looking? Use `sample:1` and `sample:2` as clip links. They are built in.

## Example output

```json
{
  "videoUrl": "https://api.apify.com/v2/key-value-stores/.../records/video.mp4",
  "thumbnailUrl": "https://api.apify.com/v2/key-value-stores/.../records/thumbnail.jpg",
  "durationSeconds": 12.4,
  "width": 1080,
  "height": 1920,
  "sizeMb": 8.7,
  "clips": 3
}
```

## Captions

Pass SRT text for exact timing. Plain text is split into short lines and spread evenly over the video, so it does not follow speech word by word. Latin, Cyrillic and Greek letters are supported.

## Limits

- Links must point straight to a file. A YouTube or TikTok page is not a file.
- Up to 1 GB per file and 30 minutes of finished video
- More memory means a faster render. 4 GB suits most jobs, 8 GB is better for long 1080p videos.
- Files are kept as long as your Apify plan keeps run storage. Download what you need.

Use only material you have the rights to.

## FAQ

**Is a failed run charged?** The price per minute is charged only after a video is ready.

**Can I call it from n8n, Make or Zapier?** Yes, through the Apify integration, the API or MCP.

**Something is missing or broken?** Open an issue on the Issues tab with the input you used.
