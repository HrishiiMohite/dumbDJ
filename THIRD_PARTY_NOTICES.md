# Third-party notices

dumbDJ is licensed under GPL-3.0-or-later. It depends on the packages below. Licenses are written from the projects' published information and **must be checked before each release**.

## Backend (Python)

| Package | License | Used for |
| --- | --- | --- |
| FastAPI | MIT | Local server |
| Uvicorn | BSD-3-Clause | Running the server |
| python-multipart | Apache-2.0 | File uploads |
| PyYAML | MIT | Reading mood presets |
| pedalboard | GPL-3.0 | Audio effects, speed change, MP3 and WAV writing |
| yt-dlp | Unlicense | Downloading audio from YouTube links |
| yt-dlp-ejs | to be confirmed (check its repository) | Solving YouTube's browser checks, installed with `yt-dlp[default]` |

pedalboard includes the Rubber Band library for changing speed and pitch. Its license terms are listed in the [pedalboard project](https://github.com/spotify/pedalboard).

## Web page (JavaScript)

| Package | License |
| --- | --- |
| React and React DOM | MIT |
| Vite | MIT |
| @vitejs/plugin-react | MIT |
| TypeScript | Apache-2.0 |

## Programs you install yourself

| Program | License | Used for |
| --- | --- | --- |
| FFmpeg | LGPL or GPL, depending on the build | Reading song files |

dumbDJ calls FFmpeg as a separate program and does not include it.

## Added in later stages

| Package | License | Needed for |
| --- | --- | --- |
| librosa | to be confirmed | Tempo and key analysis |
| Demucs | MIT | Vocal and instrument separation |

Add each package to the tables above when it is first used.
