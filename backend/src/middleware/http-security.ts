import { randomUUID } from "node:crypto";
import type { NextFunction, Request, Response } from "express";
import type { RequestHandler } from "express";

/** Railway / reverse proxies: trust X-Forwarded-* for HTTPS and correct client IP (rate limits). */
export function trustProxySetting(app: import("express").Express): void {
  const railway =
    process.env.RAILWAY_ENVIRONMENT !== undefined ||
    process.env.RAILWAY_PROJECT_ID !== undefined ||
    process.env.RAILWAY_PRIVATE_DOMAIN !== undefined;
  const enabled = process.env.TRUST_PROXY === "true" || railway;
  if (enabled) {
    app.set("trust proxy", 1);
  }
}

export function requestIdMiddleware(): RequestHandler {
  return (req: Request, res: Response, next: NextFunction) => {
    const incoming = req.headers["x-request-id"];
    const id =
      typeof incoming === "string" && incoming.length > 0 && incoming.length < 128
        ? incoming
        : randomUUID();
    res.setHeader("X-Request-Id", id);
    (req as Request & { requestId?: string }).requestId = id;
    next();
  };
}
