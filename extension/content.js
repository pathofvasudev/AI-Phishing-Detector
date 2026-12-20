const url = window.location.href;

function detectPhishing(url) {

    let score = 0;

    const suspiciousWords = [
        "login",
        "verify",
        "bank",
        "secure",
        "update",
        "bonus",
        "free"
    ];

    // Long URL
    if(url.length > 70) {
        score += 2;
    }

    // @ symbol
    if(url.includes("@")) {
        score += 3;
    }

    // IP address
    const ipPattern = /(\d{1,3}\.){3}\d{1,3}/;

    if(ipPattern.test(url)) {
        score += 5;
    }

    // Too many dots
    const dots = (url.match(/\./g) || []).length;

    if(dots > 5) {
        score += 2;
    }

    // Suspicious keywords
    suspiciousWords.forEach(word => {

        if(url.toLowerCase().includes(word)) {
            score += 1;
        }

    });

    return score;
}

const risk = detectPhishing(url);

if(risk >= 5) {

    alert(
        "⚠ WARNING!\n\n" +
        "This website may be phishing.\n" +
        "Risk Score: " + risk
    );

}