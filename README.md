# Math Learning Hub

An expandable, local-first learning library for visual math lessons, designed for learners in grades 5–8.

The first topic, **Permutations & combinations**, contains a 13-minute narrated visual lesson with chapters and English captions, a key-concepts review, and 10 interactive practice questions with worked explanations.

## Run on your computer

Requirements: [Node.js 18 or newer](https://nodejs.org/), and a modern web browser. No npm packages, accounts, API keys, database or internet connection are needed to run the downloaded project.

From the project directory:

```bash
npm start
```

Open **http://localhost:3000** in your browser. Stop the server with Ctrl+C.

If port 3000 is already in use on macOS or Linux:

```bash
PORT=3001 npm start
```

Open http://localhost:3001 instead. On Windows PowerShell, use `$env:PORT=3001; npm start`.

The server listens on the local loopback interface only; it does not publicly host the site. Each browser keeps the video resume position and quiz results on the device using localStorage. No personal data is sent anywhere.

## Project structure

```text
math-learning-hub/
├── package.json
├── server.mjs             # Zero-dependency local static server with MP4 range requests
├── public/
│   ├── index.html         # Reusable learning interface
│   ├── styles.css
│   ├── app.js             # Topic routing, chapters, practice and saved progress
│   ├── quiz-state.js      # Testable practice-state logic
│   ├── fonts/             # Bundled fonts and licenses
│   ├── content/
│   │   ├── topics.json    # The catalog (add a record for each new topic)
│   │   └── permutations-combinations.json
│   └── media/
│       ├── permutations-combinations.mp4
│       ├── permutations-combinations.vtt
│       ├── permutations-combinations.srt
│       └── permutations-poster.png
├── tools/                 # Optional source scripts for the original lesson video
└── tests/
```

## Add a new topic

1. Choose a unique slug, such as `clock-angles`.
2. Add the new MP4, poster image, and optional WebVTT captions under `public/media/`.
3. Copy `public/content/permutations-combinations.json` to `public/content/clock-angles.json`.
4. Edit the new lesson JSON: title, description, duration in seconds, media paths, chapter times (seconds from the start), learning objectives, key ideas, and practice questions. Each question's `answer` is the zero-based index of its correct option.
5. Add a matching record to the array in `public/content/topics.json`. Use the same unique `id` in both JSON files and set `lessonFile` to the new lesson's path.
6. Refresh the browser. The topic will appear automatically in the library and sidebar, and the same lesson/player/quiz layout will work for it.

No new HTML pages or JavaScript routes are necessary for future topics.

## Verification

```bash
npm test
```

This checks that all catalog entries point to valid lesson data and media, verifies the first lesson's answer key, and exercises the local server, MP4 byte-range requests, captions and invalid requests.

## Optional: video authoring source

The complete rendered MP4 is bundled; you do **not** need to regenerate it to use the site.

The `tools/generate_visuals.py` source recreates the visual lesson frames and timeline with Python and Pillow. `tools/assemble_narration.py` builds a narration timeline and optional captions from supplied WAV clips. `tools/voice_manifest.example.json` contains the lesson narration script and expected durations. The original individual voice takes and continuation files are not bundled; the finished narration is in the MP4.

To render the visual lesson:

```bash
python3 -m pip install pillow
python3 tools/generate_visuals.py
cd tools
ffmpeg -f concat -safe 0 -i timeline.ffconcat -vf 'fps=15,format=yuv420p' -c:v libx264 -preset veryfast -crf 18 -an visual.mp4
```

FFmpeg and Python with Pillow are only required if modifying the video source. For narration assembly, supply WAV files that match the durations in the example manifest, copy the example to `voice_manifest.json`, and install NumPy before running `python3 tools/assemble_narration.py`. Generated working files are ignored by Git.

## GitHub

The intended remote repository is https://github.com/shilpa15ks-crypto/math-learning-hub. A GitHub upload requires authenticated access to that repository. The app itself runs locally independently of GitHub.
