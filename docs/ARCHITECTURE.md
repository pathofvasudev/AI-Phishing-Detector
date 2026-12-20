# Architecture and Detection Workflow

This document describes the code in `extension/` as it is now. There is no backend server, no database, and no user account.

## Components

| Component | File | Task |
|---|---|---|
| Service worker | `extension/background.js` | Watch tabs. Calculate the heuristic score. Ask the offscreen document for the list check. Add the scores. Show the notification. Store the result. |
| Offscreen document | `extension/offscreen.html`, `offscreen.js` | Load `blacklist.json`. Answer `CHECK_URL` messages. Hold the (disabled) ONNX model code. |
| Popup | `extension/popup.html`, `popup.js`, `style.css` | Read the stored result for the active tab and show it as text. |
| Domain list | `extension/blacklist.json` | List of 7 domain names. |
| ONNX model | `extension/model/model.onnx` | Dense network, input `[N, 50]`, output `[N, 1]` (sigmoid). Not used for live results. |
| ONNX Runtime Web | `extension/libs/` | `ort.min.js` version 1.16.3 and three `.wasm` files. |
| Content script | `extension/content.js` | Not registered in `manifest.json`. Chrome does not run it. |

Permissions in `manifest.json`: `tabs`, `notifications`, `offscreen`, `storage`. Host permission: `<all_urls>`.

## Detection workflow

1. The tab finishes loading (`chrome.tabs.onUpdated`, status `complete`).
2. The service worker skips URLs that start with `chrome://`, `edge://`, or `about:`.
3. The service worker calculates the heuristic score (see below).
4. The service worker sends `{type: "CHECK_URL", url}` to the offscreen document.
5. The offscreen document finds the host name. It reports a match when the host equals a list entry or ends with `.` plus a list entry.
6. The service worker calculates `finalScore = heuristicScore + 5` if the host matched, or `heuristicScore` if not.
7. The service worker stores the result in `chrome.storage.session` under the key `tab_<tabId>`.
8. If `finalScore >= 5`, the service worker shows the notification "PHISHING WARNING - Suspicious website detected!".
9. The popup reads the stored result. The service worker deletes it when the tab closes.

If the list check fails, the result is marked `blacklistStatus: "unavailable"`. The popup then says "heuristic only".

### Heuristic rules (`extractScore` in `background.js`)

The URL is changed to lower case first.

| Rule | Points |
|---|---|
| Contains an IP-address pattern (`d.d.d.d`) | 2 |
| Length is more than 70 characters | 1 |
| Contains `@` | 2 |
| More than 3 dots | 1 |
| Contains a word from the word list, for each word | 2 |

Word list: `login`, `secure`, `verify`, `bank`, `update-account`, `free-money`, `bonus`, `signin`. A word counts if it is anywhere in the URL.

## AI model: current status

`offscreen.js` builds 50 input values from the URL. Five are real (length, IP, `@`, dots, word count). The other 45 are zeros. The trained model expects 50 features from the PhiUSIIL dataset. Because of this mismatch, the project marks the AI as `disabled_pending_validation`. The model loads only when the message `DIAGNOSTIC_MODEL_RUN` is sent. Its output is never added to the score.

## Training programs (offline)

| File | Method | Output |
|---|---|---|
| `model-training/train_tf_model.py` | TensorFlow dense network (128-64-32-1), 10 epochs | `tf_model/phishing_tf_model.h5`, graphs in `graphsTF/` |
| `model-training/ai_phishing_gui_trainer.py` | scikit-learn ExtraTrees | `model/phishing_model.pkl`, graphs in `graphs/` |

Both programs use the PhiUSIIL dataset (235,795 rows, 56 columns). The project has no script that converts the `.h5` file to ONNX. The origin of `extension/model/model.onnx` is therefore **unverified**.
