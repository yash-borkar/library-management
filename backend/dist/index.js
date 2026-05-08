import express from "express";
import helmet from "helmet";
import { apiRouter } from "./routes/api.js";
import { prisma } from "./lib/prisma.js";
import { requestIdMiddleware, trustProxySetting, } from "./middleware/http-security.js";
const app = express();
app.disable("x-powered-by");
trustProxySetting(app);
app.use(requestIdMiddleware());
app.use(helmet({
    crossOriginResourcePolicy: { policy: "cross-origin" },
}));
app.use(express.json({ limit: "1mb" }));
app.get("/health", async (_req, res) => {
    try {
        await prisma.$runCommandRaw({ ping: 1 });
        return res.json({ ok: true, database: "connected" });
    }
    catch {
        return res.status(503).json({ ok: false, database: "unavailable" });
    }
});
app.use("/api", apiRouter);
const port = Number(process.env.PORT) || 4000;
app.listen(port, "0.0.0.0", () => {
    console.log(JSON.stringify({
        ts: new Date().toISOString(),
        level: "info",
        event: "server.listen",
        port,
    }));
});
//# sourceMappingURL=index.js.map