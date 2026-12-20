# AI Phishing Detector

AI Phishing Detector is a Chrome extension (Manifest V3, version 2.0). It checks the URL of each page that you open. It shows a warning when the URL looks suspicious.

> **Status.** The live check uses URL rules and a local domain list. The trained neural-network model is in the project, but it is **disabled** for live checks. Its input features and output direction do not match its training. See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Features (verified in the source code)

- Check each tab URL when the page finishes loading.
- Score the URL with five rules: IP address, length over 70 characters, `@` symbol, more than three dots, and suspicious words.
- Compare the host name with a local list of domains (`extension/blacklist.json`).
- Show a Chrome notification when the total score is 5 or more.
- Show the last result for the active tab in the extension popup.
- Run fully in the browser. The extension code makes no network request to a remote server.

## What the extension does not do

- It does not read page content.
- It does not use the AI model for any result.
- It does not say that a site is safe. "No warning" is not a safety verdict.
- `extension/content.js` is not registered in the manifest. Chrome does not run it.

## Requirements

- Google Chrome with Manifest V3 and Offscreen Document support.
- Node.js (only to run the syntax and logic checks).
- Python 3, TensorFlow, pandas, scikit-learn, matplotlib (only to train models). Versions are not pinned in the project.

## Install and run

1. Open `chrome://extensions`.
2. Turn on **Developer mode**.
3. Select **Load unpacked**.
4. Select the `extension` folder.
5. Open a web page. Select the extension icon to see the result.

## Check the code

```powershell
node --check extension/background.js
node tests/heuristic_check.js
```

## Project layout

| Path | Purpose |
|---|---|
| `extension/` | The Chrome extension (source, ONNX Runtime Web, model file). |
| `model-training/` | Two Tkinter training programs. They are not part of the extension. |
| `tests/` | One Node.js check for the scoring rules. |
| `docs/` | Architecture, security, and development notes. |
| `presentation/` | The PowerPoint file and its Markdown outline. |

## Documents

- [Architecture and detection workflow](docs/ARCHITECTURE.md)
- [Security review](docs/SECURITY.md)
- [Development and testing](docs/DEVELOPMENT.md)
