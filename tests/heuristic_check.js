// Checks the CURRENT heuristic and blacklist logic. Run: node tests/heuristic_check.js
// It loads extension/background.js in a stub sandbox. It does not change the extension.
const fs = require("fs"), vm = require("vm"), path = require("path"), assert = require("assert");
const ext = path.join(__dirname, "..", "extension");
const noop = { addListener() {} };
const ctx = {
  console: { log() {}, warn() {}, error() {} },
  chrome: { runtime: { getURL: x => x, getContexts: async () => [1], sendMessage() {}, onMessage: noop },
            tabs: { onUpdated: noop, onRemoved: noop }, offscreen: {}, storage: { session: {} }, notifications: {} },
};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(ext, "background.js"), "utf8") + ";this.score = extractScore;", ctx);

const expected = [                       // [url, heuristic score]  (warning needs total >= 5)
  ["https://www.example.com/", 0],
  ["http://192.168.1.10/login", 4],
  ["https://secure-update-account.example/", 4],
  ["https://example.com/a@b", 2],
  ["http://192.168.1.10/secure-login-bank-verify", 10],
];
for (const [url, want] of expected) assert.strictEqual(ctx.score(url), want, url);

// Same hostname rule as offscreen.js isBlacklisted()
const list = JSON.parse(fs.readFileSync(path.join(ext, "blacklist.json"), "utf8"));
const match = h => list.some(i => h === i || h.endsWith("." + i));
assert(match(list[0]) && match("a." + list[0]) && !match("x" + list[0]) && !match("example.com"));
console.log("heuristic_check: all assertions passed");
