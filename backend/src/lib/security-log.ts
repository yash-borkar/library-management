/**
 * Structured JSON logs for Railway / log aggregators (no raw passwords, tokens, or session IDs).
 */
export type SecurityEventName =
  | "auth.login.success"
  | "auth.login.failure"
  | "auth.login.mfa_required"
  | "auth.mfa.success"
  | "auth.mfa.failure"
  | "auth.register.success"
  | "auth.logout"
  | "auth.rate_limited";

export function securityLog(
  event: SecurityEventName,
  meta: Record<string, string | number | boolean | undefined> = {},
): void {
  const line = JSON.stringify({
    ts: new Date().toISOString(),
    level: "security",
    event,
    ...meta,
  });
  console.log(line);
}
