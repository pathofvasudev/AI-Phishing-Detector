// =====================
// SHOW LAST RESULT FOR ACTIVE TAB
// =====================
async function showStatus() {

    const status =
        document.getElementById("status");

    try {

        const [tab] =
            await chrome.tabs.query({

            active: true,

            currentWindow: true
        });

        if (!tab) {

            status.textContent =
                "No active tab.";

            return;
        }

        const key = "tab_" + tab.id;

        const stored =
            await chrome.storage.session.get(key);

        const result = stored[key];

        // NOT CHECKED (INTERNAL PAGE OR STILL LOADING)
        if (!result || result.url !== tab.url) {

            status.textContent =
                "This page has not been checked.";

            return;
        }

        const lines = [];

        // NO WARNING IS NOT A SAFE VERDICT
        lines.push(
            result.warning
                ? "⚠ SUSPICIOUS (score " + result.finalScore + ")"
                : "No warning triggered (score " + result.finalScore + "). " +
                  "This does not mean the site is safe."
        );

        lines.push(
            "Heuristic score: " + result.heuristicScore
        );

        // BLACKLIST UNAVAILABLE IS SHOWN, NEVER IMPLIED CLEAN
        if (result.blacklistStatus === "ok") {

            lines.push(
                "Blacklist match: " +
                (result.blacklistDetected ? "yes" : "no")
            );

        } else {

            lines.push(
                "Blacklist UNAVAILABLE - heuristic only (" +
                result.blacklistError + ")"
            );
        }

        // AI IS QUARANTINED: SAY SO, SHOW NO SCORE
        lines.push(
            "AI scoring: DISABLED pending validation " +
            "(not used in this result)"
        );

        status.textContent =
            lines.join("\n");

        status.style.whiteSpace = "pre-line";

    } catch (err) {

        status.textContent =
            "Error: " + err.message;
    }
}

showStatus();
