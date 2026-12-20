let creatingOffscreen = null;


// =====================
// CREATE OFFSCREEN
// =====================
// Concurrent callers share one in-flight setup; it is
// cleared when done so a failed attempt can be retried.
function setupOffscreenDocument() {

    if (!creatingOffscreen) {

        creatingOffscreen =
            createOffscreenDocument()
            .finally(() => {

                creatingOffscreen = null;
            });
    }

    return creatingOffscreen;
}

async function createOffscreenDocument() {

    try {

        const offscreenUrl =
            chrome.runtime.getURL(
                "offscreen.html"
            );

        // CHECK EXISTING OFFSCREEN
        const existingContexts =
            await chrome.runtime
            .getContexts({

            contextTypes: [
                "OFFSCREEN_DOCUMENT"
            ],

            documentUrls: [
                offscreenUrl
            ]
        });

        // ALREADY EXISTS
        if (
            existingContexts.length > 0
        ) {

            console.log(
                "Offscreen already exists"
            );

            return;
        }

        // CREATE OFFSCREEN
        await chrome.offscreen
            .createDocument({

            url: "offscreen.html",

            reasons: ["BLOBS"],

            justification:
                "Run ONNX AI phishing detection"
        });

        console.log(
            "Offscreen created"
        );

    } catch (err) {

        console.error(
            "OFFSCREEN ERROR:",
            err
        );
    }
}

// INITIALIZE
setupOffscreenDocument();


// =====================
// LOCAL BLACKLIST
// =====================
let blacklist = [

    "login",
    "secure",
    "verify",
    "bank",
    "update-account",
    "free-money",
    "bonus",
    "signin"
];


// =====================
// HEURISTIC ENGINE
// =====================
function extractScore(url) {

    let score = 0;

    url = url.toLowerCase();

    // IP ADDRESS
    if (
        /(\d{1,3}\.){3}\d{1,3}/
        .test(url)
    ) {

        score += 2;
    }

    // LONG URL
    if (url.length > 70) {

        score += 1;
    }

    // @ SYMBOL
    if (url.includes("@")) {

        score += 2;
    }

    // MANY DOTS
    if (
        (url.match(/\./g) || [])
        .length > 3
    ) {

        score += 1;
    }

    // SUSPICIOUS WORDS
    blacklist.forEach(word => {

        if (url.includes(word)) {

            score += 2;
        }
    });

    return score;
}


// =====================
// TAB MONITOR
// =====================
chrome.tabs.onUpdated.addListener(

async (
    tabId,
    changeInfo,
    tab
) => {

    // WAIT PAGE LOAD
    if (
        changeInfo.status !==
        "complete"
    ) {

        return;
    }

    // INVALID URL
    if (!tab.url) {

        return;
    }

    const url = tab.url;

    // IGNORE INTERNAL PAGES
    if (

        url.startsWith(
            "chrome://"
        ) ||

        url.startsWith(
            "edge://"
        ) ||

        url.startsWith(
            "about:"
        )
    ) {

        return;
    }

    const result =
        await analyzeUrl(url);

    // SAVE FOR POPUP
    try {

        await chrome.storage.session.set({

            ["tab_" + tabId]: result
        });

    } catch (err) {

        console.error(
            "STORAGE ERROR:",
            err
        );
    }

    // WARNING
    if (result.warning) {

        chrome.notifications
        .create({

            type: "basic",

            iconUrl:
                "icon.png",

            title:
                "⚠ PHISHING WARNING",

            message:
                "Suspicious website detected!"
        });
    }
});

chrome.tabs.onRemoved.addListener(tabId => {

    chrome.storage.session
        .remove("tab_" + tabId)
        .catch(() => {});
});


// =====================
// AI STATUS
// =====================
// The model's input features and output polarity do not
// match its training contract. Its output is quarantined:
// it is never requested or used for live verdicts.
const AI_STATUS = "disabled_pending_validation";

const BLACKLIST_POINTS = 5;


// =====================
// BLACKLIST CHECK (OFFSCREEN)
// =====================
// Resolves to the offscreen response, or to
// { ok: false, error } if it is missing or invalid.
function checkBlacklist(url) {

    return new Promise(resolve => {

        chrome.runtime.sendMessage(

            {
                type: "CHECK_URL",

                url: url
            },

            (response) => {

                // HANDLE MESSAGE ERRORS
                if (
                    chrome.runtime
                    .lastError
                ) {

                    resolve({

                        ok: false,

                        error: chrome.runtime
                            .lastError.message
                    });

                    return;
                }

                // EMPTY OR INVALID RESPONSE
                if (
                    !response ||
                    (
                        response.ok &&
                        typeof response.blacklistDetected !== "boolean"
                    )
                ) {

                    resolve({

                        ok: false,

                        error: "No valid blacklist response"
                    });

                    return;
                }

                resolve(response);
            }
        );
    });
}


// =====================
// ANALYZE URL
// =====================
async function analyzeUrl(url) {

    // ENSURE OFFSCREEN EXISTS
    await setupOffscreenDocument();

    console.log("URL:", url);

    // HEURISTIC SCORE
    const heuristicScore =
        extractScore(url);

    console.log(
        "Heuristic Score:",
        heuristicScore
    );

    const response =
        await checkBlacklist(url);

    // BLACKLIST UNAVAILABLE: HEURISTIC ONLY, MARKED AS SUCH
    if (!response.ok) {

        console.warn(
            "Blacklist unavailable:",
            response.error
        );
    }

    const blacklistDetected =
        response.ok ? response.blacklistDetected : null;

    console.log(
        "AI Status:",
        AI_STATUS
    );

    // FINAL SCORE: HEURISTIC + BLACKLIST ONLY
    // (AI output is never part of this sum)
    const finalScore =
        heuristicScore +
        (blacklistDetected ? BLACKLIST_POINTS : 0);

    console.log(
        "Final Score:",
        finalScore
    );

    return {

        url: url,

        heuristicScore: heuristicScore,

        blacklistStatus:
            response.ok ? "ok" : "unavailable",

        blacklistError:
            response.ok ? null : response.error,

        blacklistDetected: blacklistDetected,

        aiStatus: AI_STATUS,

        finalScore: finalScore,

        warning: finalScore >= 5,

        checkedAt: Date.now()
    };
}