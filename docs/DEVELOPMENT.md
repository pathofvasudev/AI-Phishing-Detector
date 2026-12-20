# Development and Testing

## Extension

No build step exists. Chrome loads the `extension` folder directly. See the install steps in the [README](../README.md).

Configuration variables: none. The project has no `.env` file and no environment variables.

To change the domain list, edit `extension/blacklist.json`. Use a JSON array of host names.

## Model training (optional)

The extension does not need this step.

1. Download the PhiUSIIL Phishing URL dataset as a CSV file. The file is not in Git. Keep it in `datasets/`.
2. Install the Python packages: `tensorflow`, `pandas`, `numpy`, `matplotlib`, `scikit-learn` (and `seaborn`, `joblib` for the ExtraTrees program). The project does not pin versions.
3. Run a training program from the `model-training` folder. Each program creates its output folders in the current directory.

```powershell
cd model-training
python train_tf_model.py
python ai_phishing_gui_trainer.py
```

4. In the window, select **Browse Dataset**, select the CSV file, and start training.

The programs open a Tkinter window. These commands were not run during finalization. They are **unverified**.

## Testing

The project has no test framework. It has one Node.js check.

```powershell
node --check extension/background.js
node --check extension/offscreen.js
node --check extension/popup.js
node tests/heuristic_check.js
```

### Verified results (finalization run)

| Check | Result |
|---|---|
| `node --check` on `background.js`, `content.js`, `offscreen.js`, `popup.js` | Pass (no syntax error) |
| `manifest.json` and `blacklist.json` parse as JSON | Pass |
| `node tests/heuristic_check.js` (5 heuristic cases, 4 host-match cases) | Pass |

### Not tested

- Loading the extension in Chrome, the notification, and the popup in the current build.
- The AI model output.
- Detection rate. No accuracy figure for the live extension exists. The training programs print accuracy on their own dataset split. Those numbers do not describe live detection, because the live extension does not use the model.
- The local file `phishing_testing_urls.xlsx` (14 URLs) was not run through the extension.

## Git

The project folder was not a Git repository when this document was written. `.gitignore` keeps datasets, trained files, graphs, papers, and Word files on the local computer.
