let session = null;
let blacklist = [];
let ready = false;
let initError = "not initialized";
let blacklistReady = false;
let blacklistError = "not loaded";
let modelPromise = null;

// AI SCORE IS QUARANTINED: the model's input features and output
// polarity do not match its training contract, so its output must
// not reach live verdicts. It runs only via DIAGNOSTIC_MODEL_RUN.
const AI_STATUS = "disabled_pending_validation";

// GET ONNX RUNTIME
const ortInstance = window.ort;


// =====================
// FEATURE EXTRACTION
// =====================
function extractFeatures(url) {

    const suspiciousWords = [

        "login",
        "verify",
        "bank",
        "secure",
        "update",
        "bonus",
        "free",
        "account"
    ];

    let features = [];

    url = url.toLowerCase();

    // =====================
    // REAL FEATURES
    // =====================

    // LONG URL
    features.push(
        url.length > 70 ? 1 : 0
    );

    // IP ADDRESS
    const ipPattern =
        /(\d{1,3}\.){3}\d{1,3}/;

    features.push(
        ipPattern.test(url)
            ? 1 : 0
    );

    // @ SYMBOL
    features.push(
        url.includes("@")
            ? 1 : 0
    );

    // MANY DOTS
    const dots =
        (url.match(/\./g) || [])
        .length;

    features.push(
        dots > 3 ? 1 : 0
    );

    // SUSPICIOUS WORDS
    let wordScore = 0;

    suspiciousWords.forEach(word => {

        if (url.includes(word)) {

            wordScore++;
        }
    });

    features.push(wordScore);

    // =====================
    // PAD TO 50 FEATURES
    // =====================

    while (features.length < 50) {

        features.push(0);
    }

    console.log(
        "FINAL FEATURES LENGTH:",
        features.length
    );

    return features;
}


// =====================
// BLACKLIST MATCH (HOSTNAME OR SUBDOMAIN)
// =====================
function isBlacklisted(url) {

    let host;

    try {

        host = new URL(url).hostname;

    } catch (e) {

        return false;
    }

    return blacklist.some(item =>
        host === item ||
        host.endsWith("." + item)
    );
}


// =====================
// MESSAGE HANDLER
// =====================
// Not async: must return true synchronously so the
// response channel stays open while the work runs.
chrome.runtime.onMessage.addListener(

(
    msg,
    sender,
    sendResponse
) => {

    // LIVE CHECK: BLACKLIST ONLY, MODEL NEVER RUNS
    // DIAGNOSTIC: MODEL ONLY, NEVER USED FOR A VERDICT
    // e.g. from the service worker console:
    // chrome.runtime.sendMessage({type: "DIAGNOSTIC_MODEL_RUN", url: "https://example.com/"}, console.log)
    let handler;

    if (msg && msg.type === "CHECK_URL") {

        handler = checkUrl;

    } else if (msg && msg.type === "DIAGNOSTIC_MODEL_RUN") {

        handler = runModelDiagnostic;

    } else {

        // IGNORE OTHER MESSAGES
        return;
    }

    handler(msg.url)
        .then(sendResponse)
        .catch(err => sendResponse({

            ok: false,

            error: String(err && err.message || err)
        }));

    return true;
});


async function checkUrl(rawUrl) {

    // WAIT FOR BLACKLIST (FIRST TABS ARRIVE BEFORE IT LOADS)
    await blacklistPromise;

    // BLACKLIST NOT LOADED: EXPLICIT ERROR, NEVER A CLEAN RESULT
    if (!blacklistReady) {

        return {

            ok: false,

            aiStatus: AI_STATUS,

            error: "Blacklist unavailable: " + blacklistError
        };
    }

    if (typeof rawUrl !== "string" || !rawUrl) {

        return {

            ok: false,

            aiStatus: AI_STATUS,

            error: "Invalid URL"
        };
    }

    const blacklistDetected =
        isBlacklisted(rawUrl.toLowerCase());

    console.log(
        "BLACKLIST MATCH:",
        blacklistDetected
    );

    return {

        ok: true,

        aiStatus: AI_STATUS,

        blacklistDetected:
            blacklistDetected
    };
}


// =====================
// MODEL DIAGNOSTIC (NOT A VERDICT)
// =====================
async function runModelDiagnostic(rawUrl) {

    // LOAD MODEL ON FIRST DIAGNOSTIC REQUEST ONLY
    if (!modelPromise) {

        modelPromise = initModel();
    }

    await modelPromise;

    // MODEL NOT READY: EXPLICIT ERROR, NEVER A SAFE SCORE
    if (!ready || !session) {

        console.log(
            "AI NOT READY"
        );

        return {

            ok: false,

            error: "AI model unavailable: " + initError
        };
    }

    if (typeof rawUrl !== "string" || !rawUrl) {

        return {

            ok: false,

            error: "Invalid URL"
        };
    }

    try {

        const url =
            rawUrl.toLowerCase();

        console.log(
            "CHECKING URL:",
            url
        );

        // EXTRACT FEATURES
        const features =
            extractFeatures(url);

        console.log(
            "FEATURES:",
            features
        );

        // CREATE TENSOR
        const tensor =
            new ortInstance.Tensor(

            "float32",

            Float32Array.from(
                features
            ),

            [1, features.length]
        );

        // GET MODEL INPUT NAME
        const inputName =
            session.inputNames[0];

        console.log(
            "MODEL INPUT NAME:",
            inputName
        );

        // CREATE FEEDS
        const feeds = {};

        feeds[inputName] =
            tensor;

        // RUN MODEL
        const results =
            await session.run(
                feeds
            );

        console.log(
            "MODEL RESULTS:",
            results
        );

        // GET OUTPUT NAME
        const outputName =
            session.outputNames[0];

        console.log(
            "MODEL OUTPUT NAME:",
            outputName
        );

        // GET AI SCORE
        const output =
            results[outputName];

        const aiScore =
            output && output.data
                ? Number(output.data[0])
                : NaN;

        console.log(
            "AI SCORE:",
            aiScore
        );

        // INVALID MODEL OUTPUT: EXPLICIT ERROR
        if (
            !Number.isFinite(aiScore) ||
            aiScore < 0 ||
            aiScore > 1
        ) {

            return {

                ok: false,

                error: "Invalid model output: " + aiScore
            };
        }

        // RAW OUTPUT ONLY: NO THRESHOLD, NO SCORE, NO VERDICT
        return {

            ok: true,

            diagnostic: true,

            validated: false,

            aiStatus: AI_STATUS,

            rawModelOutput: aiScore,

            note: "Diagnostic only. Input features and output polarity are unvalidated; not used in any verdict."
        };

    } catch (err) {

        console.error(
            "RUN ERROR:",
            err
        );

        return {

            ok: false,

            error: "Inference failed: " + (err && err.message || err)
        };
    }
}


// =====================
// INIT MODEL
// =====================
async function initModel() {

    try {

        // CHECK ONNX RUNTIME
        if (!ortInstance) {

            console.error(
                "ONNX Runtime NOT Loaded"
            );

            initError = "ONNX Runtime not loaded";

            return;
        }

        console.log(
            "ONNX Runtime Loaded"
        );

        // FIX WASM PATHS
        ortInstance.env.wasm.wasmPaths = {

            "ort-wasm.wasm":
                chrome.runtime.getURL(
                    "libs/ort-wasm.wasm"
                ),

            "ort-wasm-simd.wasm":
                chrome.runtime.getURL(
                    "libs/ort-wasm-simd.wasm"
                ),

            "ort-wasm-threaded.wasm":
                chrome.runtime.getURL(
                    "libs/ort-wasm-threaded.wasm"
                )
        };

        // SAFE THREADS
        ortInstance.env.wasm.numThreads = 1;

        // LOAD MODEL
        session =
            await ortInstance
            .InferenceSession.create(

            chrome.runtime.getURL(
                "model/model.onnx"
            ),

            {
                executionProviders: [
                    "wasm"
                ]
            }
        );

        console.log(
            "MODEL LOADED"
        );

        console.log(
            "INPUT NAMES:",
            session.inputNames
        );

        console.log(
            "OUTPUT NAMES:",
            session.outputNames
        );

        ready = true;

        console.log(
            "AI READY"
        );

    } catch (err) {

        console.error(
            "INIT ERROR:",
            err
        );

        initError = String(err && err.message || err);
    }
}


// =====================
// LOAD BLACKLIST (INDEPENDENT OF THE MODEL)
// =====================
async function loadBlacklist() {

    try {

        const response =
            await fetch(

            chrome.runtime.getURL(
                "blacklist.json"
            )
        );

        const list =
            await response.json();

        if (!Array.isArray(list)) {

            throw new Error("blacklist.json is not an array");
        }

        blacklist = list;

        blacklistReady = true;

        console.log(
            "BLACKLIST LOADED"
        );

    } catch (err) {

        console.error(
            "BLACKLIST ERROR:",
            err
        );

        blacklistError = String(err && err.message || err);
    }
}


// =====================
// START
// =====================
// The model is NOT loaded here; see runModelDiagnostic.
const blacklistPromise = loadBlacklist();