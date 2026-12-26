## Transcribe audio and video to text, and add captions to a video

Send a link to a video or audio file and get a **transcript** with punctuation, **SRT and VTT subtitles** and the exact time of every word. If you want, the captions are also burned into the picture, and the word being spoken lights up, as in popular Reels, Shorts and TikTok videos.

You need no API key and no account with a speech to text service.

| You need | Settings | You get |
|---|---|---|
| Text from a podcast, interview, lecture, meeting or voice message | `captionedVideo: false` | TXT, SRT, VTT, JSON |
| Subtitles for YouTube or a video editor | `captionedVideo: false` | SRT, VTT |
| A video that is ready to post, with captions on it | leave as is | MP4 and all the files above |

The video keeps its shape: vertical, square or wide. MP4, MOV, WebM, MP3, WAV, M4A and other common formats work.

## Example: audio or video to text

```json
{
  "files": ["https://example.com/interview.mp3"],
  "captionedVideo": false
}
```

## Example: captions on a video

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

You pay per started minute, and only for files that are ready. Text and subtitles have one price, the video with captions is added on top. If you only need the transcript, set `captionedVideo` to `false`, and the price for captions is not charged. An audio file is always charged for text only.

## Limits

- Links must open a file. A YouTube, TikTok or Instagram page is not a file.
- Up to 50 files in one run, 1 GB and 4 hours each
- Video is returned in up to 1920 pixels on the longer side
- Speech recognition makes mistakes, mostly with names, strong accents, loud music and several people talking at once. Check the text before you publish it.
- It does not translate and does not name the speakers.

Your files are processed inside the run and are not sent to any other service. Use only material you have the rights to.

## FAQ

**Can it transcribe a YouTube, TikTok or Instagram link?** No. It takes a link to the file itself, or a Google Drive or Dropbox share link.

**How do I transcribe many files?** Put up to 50 links into `files`. Each one becomes a separate result.

**Can I use it from n8n, Make or Zapier?** Yes, through the Apify integration, the API or MCP.

**I need to join clips or add music.** Use [Video Editor API](https://apify.com/trytoberich/video-editor-api) and pass it the SRT file from here.

**Something is wrong?** Open an issue on the Issues tab and add the link you used.

## Credits

Speech recognition: Parakeet TDT 0.6B v3 by NVIDIA (CC BY 4.0), converted for [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx). Font: Inter (SIL OFL).
