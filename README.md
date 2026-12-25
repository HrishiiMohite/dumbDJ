# dumbDJ

Turn any song into a mood version, or turn several songs into a non-stop mix. Runs on your own computer, free.

**Status:** stage 1 of 6. You can upload songs and see them listed. Mood presets, automatic mixing and the DJ editor come in later stages.

## Quick start (macOS or Linux)

You need Python 3.10 or newer and Node 18 or newer. On a Mac:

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
