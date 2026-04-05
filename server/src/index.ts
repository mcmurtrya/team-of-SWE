import path from "node:path";
import { fileURLToPath } from "node:url";

import cors from "cors";
import dotenv from "dotenv";
import express from "express";
import { Readable } from "node:stream";

// npm run dev -w server uses cwd=server/; load repo-root .env (same as Python/Vite envDir).
const __dirname = path.dirname(fileURLToPath(import.meta.url));
dotenv.config({ path: path.resolve(__dirname, "..", "..", ".env") });

const PYTHON_API = process.env.PYTHON_API_URL ?? "http://127.0.0.1:8000";
const API_KEY = process.env.API_KEY?.trim().replace(/^\uFEFF/, "");

if (!API_KEY) {
  console.error("[server] FATAL: API_KEY is not set. Copy .env.example to .env and set API_KEY.");
  process.exit(1);
}

const app = express();
app.use(
  cors({
    origin: true,
    allowedHeaders: ["Content-Type", "Authorization", "X-API-Key", "X-Request-Id"],
  }),
);
app.use(express.json({ limit: "1mb" }));

function extractApiKey(req: express.Request): string | undefined {
  const auth = req.headers.authorization;
  if (auth?.toLowerCase().startsWith("bearer ")) {
    return auth.slice(7).trim();
  }
  const x = req.headers["x-api-key"];
  if (typeof x === "string") return x.trim();
  if (Array.isArray(x)) return x[0]?.trim();
  return undefined;
}

function requireApiKey(req: express.Request, res: express.Response, next: express.NextFunction) {
  const provided = extractApiKey(req)?.trim().replace(/^\uFEFF/, "");
  if (provided !== API_KEY) {
    res.status(401).json({ error: "unauthorized", detail: "Invalid or missing API key" });
    return;
  }
  next();
}

app.get("/api/features", requireApiKey, async (_req, res) => {
  try {
    const upstream = await fetch(`${PYTHON_API}/features`, {
      headers: { "X-API-Key": API_KEY },
    });
    const text = await upstream.text();
    const ct = upstream.headers.get("content-type") || "application/json";
    res.status(upstream.status).type(ct).send(text);
  } catch (e) {
    res.status(502).json({
      error: "python_backend_unreachable",
      detail: e instanceof Error ? e.message : String(e),
    });
  }
});

app.get("/api/health", async (_req, res) => {
  try {
    const r = await fetch(`${PYTHON_API}/health`);
    const body = await r.json();
    res.status(r.status).json(body);
  } catch (e) {
    res.status(503).json({
      status: "error",
      detail: e instanceof Error ? e.message : String(e),
    });
  }
});

app.post("/api/chat", requireApiKey, async (req, res) => {
  const message = req.body?.message;
  if (typeof message !== "string" || !message.trim()) {
    res.status(400).json({ error: "message (non-empty string) required" });
    return;
  }

  const forwardRequestId = (): Record<string, string> => {
    const raw = req.headers["x-request-id"];
    const v = typeof raw === "string" ? raw.trim() : "";
    return v ? { "X-Request-Id": v } : {};
  };

  const ridHeaders = forwardRequestId();
  if (ridHeaders["X-Request-Id"]) {
    console.log(`[server] proxy POST /chat X-Request-Id=${ridHeaders["X-Request-Id"]}`);
  }

  let upstream: Response;
  try {
    upstream = await fetch(`${PYTHON_API}/chat`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-API-Key": API_KEY,
        ...ridHeaders,
      },
      body: JSON.stringify({
        message: message.trim(),
        ...(typeof req.body?.thread_id === "string" && req.body.thread_id.trim()
          ? { thread_id: req.body.thread_id.trim() }
          : {}),
      }),
    });
  } catch (e) {
    res.status(502).json({
      error: "python_backend_unreachable",
      detail: e instanceof Error ? e.message : String(e),
    });
    return;
  }

  if (!upstream.ok || !upstream.body) {
    const text = await upstream.text();
    res.status(upstream.status).type("text/plain").send(text);
    return;
  }

  res.setHeader("Content-Type", "text/event-stream");
  res.setHeader("Cache-Control", "no-cache");
  res.setHeader("Connection", "keep-alive");
  res.setHeader("X-Accel-Buffering", "no");
  res.flushHeaders();

  const nodeReadable = Readable.fromWeb(upstream.body as import("stream/web").ReadableStream);
  nodeReadable.on("error", (err) => {
    if (!res.writableEnded) {
      res.destroy(err);
    }
  });
  nodeReadable.pipe(res);
});

app.post("/api/reports/pm-profile", requireApiKey, async (req, res) => {
  try {
    const upstream = await fetch(`${PYTHON_API}/reports/pm-profile`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-API-Key": API_KEY,
      },
      body: JSON.stringify(req.body ?? {}),
    });
    const text = await upstream.text();
    const ct = upstream.headers.get("content-type") || "application/json";
    res.status(upstream.status).type(ct).send(text);
  } catch (e) {
    res.status(502).json({
      error: "python_backend_unreachable",
      detail: e instanceof Error ? e.message : String(e),
    });
  }
});

app.get("/api/threads", requireApiKey, async (req, res) => {
  const lim = typeof req.query.limit === "string" ? req.query.limit : "";
  const qs = lim ? `?limit=${encodeURIComponent(lim)}` : "";
  try {
    const upstream = await fetch(`${PYTHON_API}/threads${qs}`, {
      headers: { "X-API-Key": API_KEY },
    });
    const text = await upstream.text();
    const ct = upstream.headers.get("content-type") || "application/json";
    res.status(upstream.status).type(ct).send(text);
  } catch (e) {
    res.status(502).json({
      error: "python_backend_unreachable",
      detail: e instanceof Error ? e.message : String(e),
    });
  }
});

app.patch("/api/threads/:threadId", requireApiKey, async (req, res) => {
  const threadId = req.params.threadId;
  if (!threadId?.trim()) {
    res.status(400).json({ error: "thread id required" });
    return;
  }
  try {
    const upstream = await fetch(`${PYTHON_API}/threads/${encodeURIComponent(threadId)}`, {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json",
        "X-API-Key": API_KEY,
      },
      body: JSON.stringify(req.body ?? {}),
    });
    const text = await upstream.text();
    const ct = upstream.headers.get("content-type") || "application/json";
    res.status(upstream.status).type(ct).send(text);
  } catch (e) {
    res.status(502).json({
      error: "python_backend_unreachable",
      detail: e instanceof Error ? e.message : String(e),
    });
  }
});

app.delete("/api/threads/:threadId", requireApiKey, async (req, res) => {
  const threadId = req.params.threadId;
  if (!threadId?.trim()) {
    res.status(400).json({ error: "thread id required" });
    return;
  }
  try {
    const upstream = await fetch(`${PYTHON_API}/threads/${encodeURIComponent(threadId)}`, {
      method: "DELETE",
      headers: { "X-API-Key": API_KEY },
    });
    const text = await upstream.text();
    const ct = upstream.headers.get("content-type") || "application/json";
    res.status(upstream.status).type(ct).send(text);
  } catch (e) {
    res.status(502).json({
      error: "python_backend_unreachable",
      detail: e instanceof Error ? e.message : String(e),
    });
  }
});

app.get("/api/threads/:threadId/messages", requireApiKey, async (req, res) => {
  const threadId = req.params.threadId;
  if (!threadId?.trim()) {
    res.status(400).json({ error: "thread id required" });
    return;
  }
  try {
    const upstream = await fetch(`${PYTHON_API}/threads/${encodeURIComponent(threadId)}/messages`, {
      headers: { "X-API-Key": API_KEY },
    });
    const text = await upstream.text();
    const ct = upstream.headers.get("content-type") || "application/json";
    res.status(upstream.status).type(ct).send(text);
  } catch (e) {
    res.status(502).json({
      error: "python_backend_unreachable",
      detail: e instanceof Error ? e.message : String(e),
    });
  }
});

app.get("/api/workspace/tree", requireApiKey, async (_req, res) => {
  try {
    const upstream = await fetch(`${PYTHON_API}/workspace/tree`, {
      headers: { "X-API-Key": API_KEY },
    });
    const text = await upstream.text();
    const ct = upstream.headers.get("content-type") || "application/json";
    res.status(upstream.status).type(ct).send(text);
  } catch (e) {
    res.status(502).json({
      error: "python_backend_unreachable",
      detail: e instanceof Error ? e.message : String(e),
    });
  }
});

app.get("/api/workspace/file", requireApiKey, async (req, res) => {
  const p = req.query.path;
  if (typeof p !== "string" || !p.trim()) {
    res.status(400).json({ error: "path query parameter required" });
    return;
  }
  try {
    const qs = new URLSearchParams({ path: p });
    const upstream = await fetch(`${PYTHON_API}/workspace/file?${qs}`, {
      headers: { "X-API-Key": API_KEY },
    });
    const text = await upstream.text();
    const ct = upstream.headers.get("content-type") || "application/json";
    res.status(upstream.status).type(ct).send(text);
  } catch (e) {
    res.status(502).json({
      error: "python_backend_unreachable",
      detail: e instanceof Error ? e.message : String(e),
    });
  }
});

app.get("/api/cursor/agents", requireApiKey, async (_req, res) => {
  try {
    const upstream = await fetch(`${PYTHON_API}/cursor/agents`, {
      headers: { "X-API-Key": API_KEY },
    });
    const text = await upstream.text();
    const ct = upstream.headers.get("content-type") || "application/json";
    res.status(upstream.status).type(ct).send(text);
  } catch (e) {
    res.status(502).json({
      error: "python_backend_unreachable",
      detail: e instanceof Error ? e.message : String(e),
    });
  }
});

app.post("/api/cursor/agents", requireApiKey, async (req, res) => {
  try {
    const upstream = await fetch(`${PYTHON_API}/cursor/agents`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-API-Key": API_KEY,
      },
      body: JSON.stringify(req.body ?? {}),
    });
    const text = await upstream.text();
    const ct = upstream.headers.get("content-type") || "application/json";
    res.status(upstream.status).type(ct).send(text);
  } catch (e) {
    res.status(502).json({
      error: "python_backend_unreachable",
      detail: e instanceof Error ? e.message : String(e),
    });
  }
});

const port = Number(process.env.PORT ?? 3000);
const server = app.listen(port);

server.once("listening", () => {
  console.log(`[server] http://127.0.0.1:${port}  (python ${PYTHON_API})`);
});

server.on("error", (err: NodeJS.ErrnoException) => {
  if (err.code === "EADDRINUSE") {
    console.error(
      `[server] FATAL: port ${port} is already in use. Stop the other process (e.g. fuser -k ${port}/tcp) or set PORT=3001 in .env`,
    );
    process.exit(1);
  }
  throw err;
});

function shutdown(signal: string) {
  console.log(`[server] received ${signal}, closing HTTP server…`);
  server.close((closeErr) => {
    if (closeErr) {
      console.error("[server] error while closing:", closeErr);
      process.exit(1);
      return;
    }
    console.log("[server] HTTP server closed (port released)");
    process.exit(0);
  });
  setTimeout(() => {
    console.error("[server] close timed out, forcing exit");
    process.exit(1);
  }, 10_000).unref();
}

process.once("SIGINT", () => shutdown("SIGINT"));
process.once("SIGTERM", () => shutdown("SIGTERM"));
