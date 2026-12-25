## Add captions to a video automatically

**Auto Captions** listens to your video, writes down every word with its exact time and burns captions into the picture. The word being spoken lights up, as in popular Reels, Shorts and TikTok videos. You also get the subtitle files and the plain text.

One request gives you:

- **MP4 with captions** in the original shape: vertical, square or wide
- **SRT and VTT** subtitle files for YouTube, players and editors
- **Text** with punctuation, as a TXT file and in the results
- **Word timestamps** in JSON

Audio files work too: you get the text and subtitles without a video.

## Example input

```json
{
  "files": ["https://example.com/reel.mp4"],
  "style": "pop",
  "highlightColor": "#FFE600",
  "position": "bottom"
}
```

Just looking? Use `sample:1` as the link. It is built in.

## Example output

```json
{
  "videoUrl": "https://api.apify.com/v2/key-value-stores/.../records/01.mp4",
  "srtUrl": "https://api.apify.com/v2/key-value-stores/.../records/01.srt",
  "vttUrl": "https://api.apify.com/v2/key-value-stores/.../records/01.vtt",
  "txtUrl": "https://api.apify.com/v2/key-value-stores/.../records/01.txt",
  "text": "The house was empty when I came in...",
  "durationSeconds": 13.31,
  "wordCount": 45,
  "words": [{ "word": "The", "start": 0.0, "end": 0.24 }]
}
```

## Styles

- **Pop:** big capitals, a few words at a time. Made for short vertical videos.
- **Box:** two lines on a dark box. Easy to read on a busy picture.
- **Clean:** a thin outline, for interviews and lessons.

Change the text color, the highlight color, the position and the number of words shown at once. Set `wordsPerCaption` to 1 for one word at a time.

## Languages

The language is detected automatically: Bulgarian, Croatian, Czech, Danish, Dutch, English, Estonian, Finnish, French, German, Greek, Hungarian, Italian, Latvian, Lithuanian, Maltese, Polish, Portuguese, Romanian, Russian, Slovak, Slovenian, Spanish, Swedish and Ukrainian. Other languages are not supported.

## Price

You pay per started minute, and only for files that are ready. Text and subtitles have one price, the video with captions is added on top. Turn the video off if you only need text.

## Limits

- Links must open a file. A YouTube, TikTok or Instagram page is not a file.
- Up to 50 files in one run, 1 GB and 4 hours each
- Video is returned in up to 1920 pixels on the longer side
- Speech recognition makes mistakes, mostly with names, strong accents, loud music and several people talking at once. Check the text before you publish it.
- It does not translate and does not name the speakers.

Your files are processed inside the run and are not sent to any other service. Use only material you have the rights to.

## FAQ

**Can I use it from n8n, Make or Zapier?** Yes, through the Apify integration, the API or MCP.

**I need to join clips or add music.** Use [Video Editor API](https://apify.com/trytoberich/video-editor-api) and pass it the SRT file from here.

**Something is wrong?** Open an issue on the Issues tab and add the link you used.

## Credits

Speech recognition: Parakeet TDT 0.6B v3 by NVIDIA (CC BY 4.0), converted for [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx). Font: Inter (SIL OFL).
