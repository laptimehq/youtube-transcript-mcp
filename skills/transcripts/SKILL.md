---
name: transcripts
description: Video data through the transcripts MCP tools (YouTube transcripts, Any video link, TikTok transcripts, Reel transcripts, Douyin transcripts). Use when the user wants video data looked up, searched, exported, monitored or summarised.
---

# YouTube Transcript MCP

5 video tools plus Apify's run and dataset tools, served by the `transcripts` MCP server. Each video tool starts a paid run on the user's Apify account. The run record comes back in the tool response; the rows are read from the run's dataset.

| Tool (client prefixes vary) | Use for |
|---|---|
| `laptime--youtube-transcript-scraper` | YouTube transcripts: Videos, Shorts, channels, playlists or keywords: text, timestamps, chapters, SRT and VTT, language, views. |
| `laptime--video-transcript-scraper` | Any video link: YouTube, TikTok, Instagram, Facebook and X in one tool: whatever links you have. |
| `laptime--tiktok-transcript-scraper` | TikTok transcripts: TikTok videos and profiles: captions or speech-to-text, SRT. |
| `laptime--instagram-reels-transcript-scraper` | Reel transcripts: Instagram reels or a whole profile to text, with the spoken hook. |
| `laptime--douyin-transcript-scraper` | Douyin transcripts: Douyin (抖音) videos to Chinese text, with optional English translation. |
| `get-dataset-items` | Read the rows of a finished run |
| `get-actor-run` | Check a run that is still going |
| `fetch-actor-details` | Full input reference and README of any tool |

If only Apify's generic `call-actor` is available, call it with `actor: "laptime/<name>"` (for example `laptime/youtube-transcript-scraper`) and the same input; the run flow is the same.

## Run flow

1. **Start.** Call the tool with an input from the recipes below. The response is the run record: `runId`, `status`, `statusMessage` and `storages.datasets.default` with `id` and `itemCount`. Most Laptime runs finish within this first call.
2. **Wait if needed.** While `status` is `READY` or `RUNNING`, call `get-actor-run` with the `runId` and tell the user the run is still going. Never start a second run for the same question: a running run keeps working, and a new one is billed again.
3. **Fetch.** Call `get-dataset-items` with the dataset `id`, `limit` 20 to 50 and a `fields` projection of the main fields listed per tool. Page with `offset` until you have what the question needs.
4. **Answer.** Summarise with links. Read `statusMessage`: it says how many rows came back, and why when none did (rows that filters drop and runs that return nothing are not charged).

`FAILED` means the run broke: report `statusMessage` and change the input before retrying. `TIMED-OUT` and `ABORTED` can hold partial rows: fetch them and say the result is partial.

## Cost

Every returned row is billed to the user's Apify account (prices below are free-plan list prices; paid plans pay less). Start small (the limits in the recipes) unless the user asks for more, and say what a bigger run would cost before starting it.

## Tools and input recipes

### YouTube transcripts (`laptime--youtube-transcript-scraper`)

From $1.99/1K transcripts, no start fee. A video in 2.1 s, no API key. Works on videos without captions (speech-to-text). Video URLs, Shorts, channels, playlists or keywords: text, timestamps, chapters, SRT/VTT, language, views. Optional AI summary.

Through MCP this tool sends one HTTP request to the Actor's server: pass `method`, `path` and `query`. The first request starts a run in the user's account that stays ready for 5 minutes, so follow-up requests answer fast. The answer comes back in the response itself, not in a dataset.
One call is one video. For channels, playlists, profiles or many links at once, use `laptime--video-transcript-scraper`, which runs them as one batch.

- `GET /`: Transcript of one video. Query parameters:
  - `url` (required): YouTube video URL or 11-character video id.
  - `format`: json (default: the full row), text (plain transcript), timestamped ([mm:ss] lines), srt or vtt.
  - `language`: Preferred caption language (ISO code, e.g. en, es). Default: the video's own language.
  - `translateTo`: YouTube only: a caption track in this language, else ask YouTube to machine-translate (YouTube usually refuses: the original captions then come back, with the reason in statusReason).
  - `speechToText`: auto (default: only when there are no captions), always or never.
  - `maxSpeechMinutes`: Longest video to transcribe with speech-to-text, in minutes (default 60, up to 240). Longer videos come back as too_long (free).
  - `listOnly`: true: only the caption tracks and metadata, no transcript. Free.
  - `summary`: true adds aiSummary and aiKeyPoints (ai-summary event, $0.005).
  - `segments`: false drops the timed segments from the JSON row.
  - `timestamped`: true adds timestampedText ([mm:ss] lines) to the JSON row.
  - `srt`: true adds the SRT subtitle file to the JSON row (field srt).
  - `vtt`: true adds the WebVTT subtitle file to the JSON row (field vtt).

Example call:

```json
{"method": "GET", "path": "/", "query": {"url": "https://www.youtube.com/watch?v=1jI7WcVQmwM", "format": "text"}}
```

Output: Main fields: status, thumbnailUrl, title, author, platform, language, transcriptSource, durationSeconds, wordCount, text, url.

Cost: pay per result, no start fee (Free-plan prices; paid Apify plans pay less): Transcript (captions) $1.99 per 1,000, Transcript (speech-to-text) $3.99 per 1,000, Speech-to-text minute $2 per 1,000, AI summary $5 per 1,000.

### Any video link (`laptime--video-transcript-scraper`)

From $1.99/1K transcripts, no start fee, failures free. Up to 36x faster than the transcript Actors we timed. No login. YouTube, TikTok, Instagram Reels, Facebook and X: video URLs, channels, playlists or keywords. Speech-to-text when there are no captions. Timestamps, SRT/VTT.

Inputs (other fields: `fetch-actor-details`):

- `startUrls`: One link per line. Videos: YouTube (watch, Shorts, youtu.be, live replays or the bare 11-character id), TikTok (also vm.tiktok.com short links), Instagram reels…
- `languages` (default []): Caption languages in order of preference (ISO codes such as "en", "es", "pt-BR"); the first one the video has wins, creator-made before auto-generated
- `maxVideosPerChannel` (default 10): For YouTube channels and playlists and Instagram and TikTok profiles: how many videos to transcribe, newest first (TikTok shows logged-out visitors only its latest ~10)
- `onlyNew` (default false): Skip videos that an earlier run with the same monitor name already delivered
- `monitorName`: Name of the only-new memory, e.g. "mkbhd-daily"; runs with the same name share it
- `includeSrt` (default false): Add the transcript as an SRT subtitle file in "srt"
- `includeVtt` (default false): Add the transcript as a WebVTT subtitle file in "vtt"
- `aiSummary` (default false): Add "aiSummary" (2-4 sentences) and "aiKeyPoints" (3-7 takeaways) to each transcript, written by Claude Haiku

the input the Store form opens with:

```json
{"startUrls": ["https://www.youtube.com/watch?v=dQw4w9WgXcQ", "https://www.tiktok.com/@apifytech/video/7398101551744552225"]}
```

transcribe Instagram reels and TikToks to text:

```json
{"startUrls": ["https://www.instagram.com/reel/DehZj9wggt0/", "https://www.tiktok.com/@thatdudecancook/video/7649086431641521421"]}
```

get transcripts of a YouTube channel's new videos every day:

```json
{"startUrls": ["https://www.youtube.com/@lexfridman"], "maxVideosPerChannel": 10, "onlyNew": true, "monitorName": "lex-daily", "aiSummary": true}
```

Output: Main fields: status, thumbnailUrl, title, author, platform, language, transcriptSource, durationSeconds, wordCount, text, url.

Cost: pay per result, no start fee (Free-plan prices; paid Apify plans pay less): Transcript $1.99 per 1,000, Speech-to-text transcript $3.99 per 1,000, Speech-to-text minute $2 per 1,000, AI summary $5 per 1,000.

### TikTok transcripts (`laptime--tiktok-transcript-scraper`)

From $1.99/1K transcripts, no start fee, failures free. Captions first, speech-to-text otherwise. No login. Paste video links or profiles (latest videos): text, timestamps, SRT/VTT, language, the hook, caption, author, views and date.

Through MCP this tool sends one HTTP request to the Actor's server: pass `method`, `path` and `query`. The first request starts a run in the user's account that stays ready for 5 minutes, so follow-up requests answer fast. The answer comes back in the response itself, not in a dataset.
One call is one video. For channels, playlists, profiles or many links at once, use `laptime--video-transcript-scraper`, which runs them as one batch.

- `GET /`: Transcript of one video. Query parameters:
  - `url` (required): TikTok video URL (or a vm.tiktok.com short link).
  - `format`: json (default: the full row), text (plain transcript), timestamped ([mm:ss] lines), srt or vtt.
  - `language`: Preferred caption language (ISO code, e.g. en, es). Default: the video's own language.
  - `speechToText`: auto (default: only when there are no captions), always or never.
  - `maxSpeechMinutes`: Longest video to transcribe with speech-to-text, in minutes (default 60, up to 240). Longer videos come back as too_long (free).
  - `listOnly`: true: only the caption tracks and metadata, no transcript. Free.
  - `summary`: true adds aiSummary and aiKeyPoints (ai-summary event, $0.005).
  - `segments`: false drops the timed segments from the JSON row.
  - `timestamped`: true adds timestampedText ([mm:ss] lines) to the JSON row.
  - `srt`: true adds the SRT subtitle file to the JSON row (field srt).
  - `vtt`: true adds the WebVTT subtitle file to the JSON row (field vtt).

Example call:

```json
{"method": "GET", "path": "/", "query": {"url": "https://www.tiktok.com/@apifytech/video/7398101551744552225", "format": "text"}}
```

Output: Main fields: status, thumbnailUrl, title, author, platform, language, transcriptSource, durationSeconds, wordCount, text, url.

Cost: pay per result, no start fee (Free-plan prices; paid Apify plans pay less): Transcript (captions) $1.99 per 1,000, Transcript (speech-to-text) $3.99 per 1,000, Speech-to-text minute $2 per 1,000, AI summary $5 per 1,000.

### Reel transcripts (`laptime--instagram-reels-transcript-scraper`)

It turns Instagram reels into text: paste reel links or profiles (or a dataset from an Instagram scraper) and get the full speech-to-text transcript with timed segments, the spoken hook, language, caption, likes and date; optionally the text shown on screen and an AI summary. No login or cookies.

Through MCP this tool sends one HTTP request to the Actor's server: pass `method`, `path` and `query`. The first request starts a run in the user's account that stays ready for 5 minutes, so follow-up requests answer fast. The answer comes back in the response itself, not in a dataset.
One call is one video. For channels, playlists, profiles or many links at once, use `laptime--video-transcript-scraper`, which runs them as one batch.

- `GET /`: Transcript of one video. Query parameters:
  - `url` (required): Instagram reel or video-post URL.
  - `format`: json (default: the full row), text (plain transcript), timestamped ([mm:ss] lines), srt or vtt.
  - `language`: Preferred caption language (ISO code, e.g. en, es). Default: the video's own language.
  - `speechToText`: auto (default: only when there are no captions), always or never.
  - `maxSpeechMinutes`: Longest video to transcribe with speech-to-text, in minutes (default 60, up to 240). Longer videos come back as too_long (free).
  - `listOnly`: true: only the caption tracks and metadata, no transcript. Free.
  - `summary`: true adds aiSummary and aiKeyPoints (ai-summary event, $0.005).
  - `segments`: false drops the timed segments from the JSON row.
  - `timestamped`: true adds timestampedText ([mm:ss] lines) to the JSON row.
  - `srt`: true adds the SRT subtitle file to the JSON row (field srt).
  - `vtt`: true adds the WebVTT subtitle file to the JSON row (field vtt).
  - `onScreenText`: Also read the on-screen text (captions, titles, stickers) into "onScreenText"; $0.0018 when text is found.

Example call:

```json
{"method": "GET", "path": "/", "query": {"url": "https://www.instagram.com/reel/DehZj9wggt0/", "format": "text"}}
```

Output: One row per reel; status is ok (transcript, charged), lyrics, no_speech, private_or_removed, not_a_video or too_long (all free). Main fields: status, text (full transcript), hook (first 3 seconds), segments ([{start, end, text}] in seconds), language, author, description (caption), likeCount, publishedAt, durationSeconds, onScreenText (with includeOnScreenText), url.

Cost: pay per result, no start fee (Free-plan prices; paid Apify plans pay less): reel transcripts (first 3 minutes of audio included) $3.99 per 1,000, extra minutes after the first 3 $2 per 1,000, on-screen text (only reels where text was found) $1.79 per 1,000, AI summaries $5 per 1,000. Proxies and platform usage are included; listing a profile, songs, music-only, private or removed reels are free. A creator's 100 latest reels: at most $0.40.

### Douyin transcripts (`laptime--douyin-transcript-scraper`)

From $1.99/1K transcripts (first minute included), no start fee, songs and failures free. No login. Paste Douyin (抖音) links, share text, ids, creators or collections: Chinese text, timestamps, SRT, chapters, likes, shares; optional English translation.

Inputs (other fields: `fetch-actor-details`):

- `startUrls`: One per line: video links (douyin.com/video/…, /note/…, any page with ?modal_id=…, iesdouyin.com/share/video/…), v.douyin.com share links or the whole share text copied…
- `translateToEnglish` (default false): Also translate the transcript into English with AI: "translation" (full text), "translatedSegments" (same timestamps) and "translatedSrt" (English subtitles, with SRT…
- `maxVideosPerChannel` (default 10): For creator, collection and sound links: how many videos to transcribe
- `includeCollections` (default true): After a creator's latest posts, transcribe the videos of their public collections, episode by episode, until "Max videos per creator" is reached
- `onlyNew` (default false): Skip videos that an earlier run with the same monitor name already delivered
- `monitorName`: Name of the only-new memory, e.g. "car-tips-daily"; runs with the same name share it
- `includeSrt`: On (default): add the transcript as an SRT subtitle file in "srt" (the 时间轴 column of the "转写 (中文)" view)
- `aiSummary` (default false): Add "aiSummary" (2-4 sentences) and "aiKeyPoints" (3-7 takeaways) to each transcript, written by Claude Haiku
- `aiSummaryLanguage`: ISO code of the summary language: "en" (the prefill) = an English summary of a Chinese video

the input the Store form opens with:

```json
{"startUrls": ["https://www.douyin.com/video/7534679152504376595"], "aiSummaryLanguage": "en"}
```

douyin video to English text:

```json
{"startUrls": ["https://www.douyin.com/video/7534679152504376595"], "translateToEnglish": true, "includeSrt": true, "aiSummary": true, "aiSummaryLanguage": "en"}
```

transcribe a Douyin creator's videos:

```json
{"startUrls": ["https://www.douyin.com/user/MS4wLjABAAAAk9mpFofCPQpsv1I1SVFxdb-A_BWiJnGy1qoDQxLEB4s"], "maxVideosPerChannel": 20}
```

Output: Main fields: status, thumbnailUrl, title, author, platform, language, transcriptSource, durationSeconds, wordCount, text, url.

Cost: pay per result, no start fee (Free-plan prices; paid Apify plans pay less): Transcript (captions) $1.99 per 1,000, Transcript (speech-to-text) $1.99 per 1,000, Speech-to-text minute $1.50 per 1,000, AI summary $5 per 1,000, On-screen text $1.80 per 1,000, English translation $1.50 per 1,000.
