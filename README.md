# dumbDJ

Turn any song into a mood version, or turn several songs into a non-stop mix. Runs on your own computer, free.

**Status:** stage 2 of 6. Upload a song, pick one or more moods, adjust the sliders, preview 30 seconds and export the full song as MP3 or WAV. Multi-song mixing and the DJ editor come in later stages.

## How it works

Four moods are included: Road trip / Party, Romantic, Sad / Late night and Chill / Lo-fi. Pick one, or mix several and set how strongly each one counts. The sliders then move to the blended settings, and you can fine-tune speed, reverb, bass and brightness by hand.

Slowing a song lowers its pitch, like a slowed record. Tick "Keep the original pitch" to change only the tempo.

### Changing or adding moods

Each mood is one file in `backend/app/moods/presets/`. Edit the numbers, or copy a file to add a new mood. The comments at the top of `road_trip.yaml` explain each setting. Restart the app to see changes.

## Quick start (macOS or Linux)

You need Python 3.10 or newer, Node 18 or newer and FFmpeg. On a Mac:

```
brew install python@3.12 node ffmpeg
```

Then:

```
git clone https://github.com/HrishiiMohite/dumbDJ.git
cd dumbDJ
./setup.sh
./run.sh
```

Open http://127.0.0.1:5173 in your browser. Stop the app with Ctrl+C.

Windows support is planned for stage 5.

## Downloading audio from YouTube

Paste a YouTube link into the box under the upload area, tick the box to confirm you own the audio or have permission to use it, and press **Download audio**. dumbDJ saves the best audio stream YouTube offers, without re-encoding it, and adds it to your songs.

- **Quality:** YouTube serves audio as Opus or AAC, already compressed. You get the best of those, but it can never be better than the original upload.
- **One video per link:** playlist and channel links are refused. Videos longer than 60 minutes and live streams are refused (change the limit with `DUMBDJ_YOUTUBE_MAX_MINUTES`).
- **Needs a JavaScript runtime:** Node 22 or newer, Deno or Bun. `setup.sh` warns if none is found.
- **When it stops working:** YouTube changes often. Update the downloader with `backend/.venv/bin/pip install -U yt-dlp`, then restart the app.
- **Your responsibility:** downloading may break YouTube's terms of service, and copyright law applies to the audio. Use this only for audio you own or have permission to use. The author is not responsible for how you use it.

## Your files stay on your machine

Songs you upload are stored in the `data/` folder inside this project. Nothing is sent to any outside service.

## Development

Run the backend tests:

```
cd backend
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest
```

## License

dumbDJ is free software, released under the [GNU General Public License v3.0 or later](LICENSE). Copyright (C) 2026 HrishiMohite.

You can use, change and share it. If you share a changed version, it must also be released under the GPL with its source code. Dependencies and their licenses are listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Please upload only songs you have the right to use.
