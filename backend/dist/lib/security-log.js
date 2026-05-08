export function securityLog(event, meta = {}) {
    const line = JSON.stringify({
        ts: new Date().toISOString(),
        level: "security",
        event,
        ...meta,
    });
    console.log(line);
}
//# sourceMappingURL=security-log.js.map