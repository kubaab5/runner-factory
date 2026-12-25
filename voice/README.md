## Turn a script into speech with several voices

Write a dialogue the way you write it in a chat. Every speaker gets a voice, and you get **one finished audio file** with natural pauses between the lines, plus subtitles.

```text
Anna: How do you keep bread fresh? In the fridge, right?
Ben: No! [pause 0.5] The cold makes it go stale faster.
```

Works for podcasts, video voiceovers, lessons, language practice, audio versions of articles and voice prompts. One voice for the whole text works too.

One request gives you:

- **MP3 or WAV**, leveled to about -16 LUFS, a common podcast loudness
- **SRT and VTT** subtitles, timed by the real length of every phrase
- **Segments** in JSON: who speaks, the text, start and end

You need no API key and no account with a voice service.

## Example input

```json
{
  "text": "Anna: Hello and welcome!\nBen: Good to be here.",
  "speakers": ["Anna=af_heart", "Ben=am_michael"],
  "format": "mp3"
}
```

To make many files in one run, put the texts into `texts`. Each one becomes a separate file.

## Example output

```json
{
  "audioUrl": "https://api.apify.com/v2/key-value-stores/.../records/001.mp3",
  "srtUrl": "https://api.apify.com/v2/key-value-stores/.../records/001.srt",
  "vttUrl": "https://api.apify.com/v2/key-value-stores/.../records/001.vtt",
  "durationSeconds": 2.8,
  "characters": 34,
  "segments": [{ "start": 0.15, "end": 1.2, "speaker": "Anna", "voice": "af_heart", "text": "Hello and welcome!" }]
}
```

## Voices

The first letter of a voice is its language, the second is woman (f) or man (m).

| Language | Voices |
|---|---|
| English, US | af_heart, af_bella, af_nicole (whisper), af_aoede, af_kore, af_sarah, af_nova, af_sky, af_alloy, af_jessica, af_river, am_michael, am_fenrir, am_puck, am_echo, am_eric, am_liam, am_onyx, am_adam |
| English, UK | bf_emma, bf_isabella, bf_alice, bf_lily, bm_george, bm_fable, bm_lewis, bm_daniel |
| Spanish | ef_dora, em_alex |
| French | ff_siwis |
| Italian | if_sara, im_nicola |
| Portuguese, Brazil | pf_dora, pm_alex |

Good first choices: `af_heart`, `af_bella`, `am_michael`, `bf_emma`. Choose a voice of the language of your text: an English voice reads Spanish badly.

## Script rules

- `Name:` at the start of a line changes the speaker, if the name is in `speakers`
- `[pause 1.5]` makes a pause, up to 10 seconds
- An empty line or a new line makes a short pause
- Names of speakers and pause marks are not read and not charged

## Price

You pay for every started 100 characters of each text, and only when the audio is ready. A minute of speech is about 850 to 1,000 characters.

## Limits

- Up to 60,000 characters in one text and 100 texts in one run
- Unusual names and abbreviations can be read wrong. Write them as they sound.
- There are no emotion settings and no voice cloning.

Your text is processed inside the run and is not sent to any other service. The voices are computer-made. Tell your listeners so where the law or the platform asks for it, and do not use them to pass as a real person.

## FAQ

**Can I use the audio commercially?** The voice model is released under the Apache 2.0 license, which allows commercial use.

**Can I use it from n8n, Make or Zapier?** Yes, through the Apify integration, the API or MCP.

**I want to put the voice on a video.** Use [Video Editor API](https://apify.com/trytoberich/video-editor-api). For captions that highlight every word use [Auto Captions](https://apify.com/trytoberich/auto-captions).

**Something is wrong?** Open an issue on the Issues tab and add the text you used.

## Credits

Voices: [Kokoro 82M](https://huggingface.co/hexgrad/Kokoro-82M) (Apache 2.0) with [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) (MIT). Pronunciation: eSpeak NG (GPL 3.0).
