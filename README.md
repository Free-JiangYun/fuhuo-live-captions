# FuHuo Live Captions

[Try the caption replay](https://free-jiangyun.github.io/fuhuo-mail/#captions) · I used Grok chat to draft a station announcement, then tested how FuHuo handles a missing sentence.

A Windows app for following speech in two languages. The caption panel keeps the raw transcript in view while a cleaned transcript and translation arrive.

**What happens if the translator skips “Please mind the gap”?** A fluent first and last sentence can hide a missing warning. This example follows one announcement through a failed response and two possible retry outcomes.

[![Test replay showing three aligned English and Chinese sentences, with the missing warning restored.](preview.png)](demo.mp4)

[Watch the 20-second demo](demo.mp4) · [Download the interactive replay](replay.html) · [Inspect the cases](cases.json)

The screenshot and video show a replay of recorded test outputs. To explore it offline, save `replay.html` with GitHub’s **Download raw file** button and open it in a browser. Switch between **Waiting**, **Retry exhausted** and **Complete retry** to inspect the text sent to the caption panel.

## How a cue moves through the app

1. The Windows client captures system or microphone audio and transcribes it locally. The first line appears before translation finishes.
2. Each cue has an ID. The translation layer can use a local model or an online service. In the online path tested here, the parser checks that each labeled source group has a translation.
3. A complete result fills the matching cue. If a response omits a translation, the client can retry. When retries run out, the display keeps the source and marks the translation as unavailable.

## A regression test with Grok

I asked Grok for synthetic railway announcements that could expose gaps in a bilingual response. The most useful example had two consecutive source labels. A check that only looked for *some* translated text would accept that response.

| Input | Observed result in v0.3.10 |
| --- | --- |
| Two complete pairs | Both translations appear in order |
| Missing middle translation | The entire target stays empty |
| Empty final translation | The entire target stays empty |
| Bold labels and a time | The parser preserves `08:45` |

I ran these four cases through the app’s parser. With one retry allowed, an incomplete reply followed by a complete reply produced all three sentences. Two incomplete replies produced an unsuccessful result and no target text. The test also captured what the overlay sends to its text widget.

## Check the evidence

```sh
python verify.py
```

Python 3.9+ is enough. The independent checker compares the saved observations with the labeled inputs and tests what happens when each position in a complete example is blank. It accepts an alternative JSON file as its first argument.

The test used synthetic text and simulated provider replies. It tests how the client handles gaps. Speech recognition accuracy and translation quality were outside its scope. The Windows application, models and recordings are outside this repository.

[More work by Free-JiangYun](https://github.com/Free-JiangYun)
