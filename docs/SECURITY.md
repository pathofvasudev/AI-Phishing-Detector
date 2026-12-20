# Security Review

This review is static. It reads the source code. It is not a penetration test. It does not prove that the extension is secure.

## 1. Verified security controls

- No secrets found. A search of the project source for key, token, and password patterns found no credential. The only text hit is a chart title in `model-training/ai_phishing_gui_trainer.py`. The project has no `.env` file.
- No remote requests in the extension code. The only `fetch` call loads `blacklist.json` from the extension package.
- No dynamic code. The extension code has no `eval`, `new Function`, or `innerHTML`.
- The popup writes results with `textContent`. Page data is not inserted as HTML.
- The extension page policy is `script-src 'self' 'wasm-unsafe-eval'; object-src 'self'`.
- The host name check uses `new URL(...)`. It matches exact names and true subdomains only. A name such as `x` + a list entry does not match.
- The code does not report a clean result when a check fails. A failed list check shows "UNAVAILABLE" in the popup.
- Results are stored in `chrome.storage.session`. Chrome clears this storage when the browser closes. The service worker removes an entry when its tab closes.

## 2. Verified security issues

| ID | Issue | Evidence |
|---|---|---|
| S-1 | Detection is weak. The five rules find few phishing URLs. A URL with an IP address and the word `login` scores 4. The warning level is 5. | `tests/heuristic_check.js` |
| S-2 | Word rules use substring matching. A real URL that contains `bank` or `secure` gets points. | `background.js`, `extractScore` |
| S-3 | The AI model is disabled. The "AI" part of the product name does not match the live behavior. | `background.js`: `AI_STATUS` |
| S-4 | The permissions are broader than the code needs. `<all_urls>` host permission is declared, but no code uses it. `web_accessible_resources` exposes the model, the runtime, and the list file to all web pages. | `manifest.json` |
| S-5 | The service worker logs each checked URL to the console (`console.log("URL:", url)`). The log stays on the local computer. | `background.js` |
| S-6 | `content.js` contains a second, different rule set and an `alert()` call. It is dead code now. It would change behavior if someone registers it. | `content.js`, `manifest.json` |
| S-7 | The training programs use `StandardScaler` on the full dataset before the split. The scaler is not saved. The saved model cannot be reproduced in the extension. | `train_tf_model.py` |

## 3. Unverified assumptions

- Whether `extension/model/model.onnx` came from `phishing_tf_model.h5`. No export script exists.
- Whether the vendor files in `extension/libs/` are unchanged. They were not compared with official releases.
- Whether ONNX Runtime Web 1.16.3 has known vulnerabilities. No dependency audit was run.
- Behavior on Chrome versions other than the owner's. No version is declared in the manifest.
- Whether the warning notification works in the current build. The two owner screenshots in the project are from an earlier build. They are not used as evidence.
- The dataset license and the origin of the files in `All papers/`.

## 4. Recommended future improvements

- Reduce `host_permissions` and `web_accessible_resources` to the minimum.
- Match words against the host and path parts, not the whole URL.
- Lower the warning level or add rules, then test with a labeled URL set.
- Validate the model: same features and scaling as training, and a checked output direction. Then enable it.
- Add a model export script and pinned training dependencies.
- Delete or register `content.js`. Do not keep two rule sets.
- Remove the URL console log from production builds.
- Audit ONNX Runtime Web 1.16.3 for known vulnerabilities.
- Do not load pickle (`.pkl`) files from untrusted sources. The project keeps one local pickle model that the extension does not use.
