import http from "node:http";

const PORT = 8989;

const server = http.createServer(async (req, res) => {
    res.setHeader("Access-Control-Allow-Origin", "*");
    res.setHeader("Access-Control-Allow-Methods", "GET, POST, PUT, PATCH, DELETE, OPTIONS");
    res.setHeader("Access-Control-Allow-Headers", "Content-Type, Authorization, x-goog-api-key");
    res.setHeader(
        "Access-Control-Allow-Headers",
        "Content-Type, Authorization, x-goog-api-key, x-target-cookie"
    );

    if (req.method === "OPTIONS") {
        res.writeHead(204);
        return res.end();
    }

    const incomingUrl = new URL(req.url, `http://localhost:${PORT}`);
    if (incomingUrl.pathname !== "/redirect") {
        res.writeHead(404, { "Content-Type": "application/json" });
        return res.end(JSON.stringify({ error: "Use /redirect?url=..." }));
    }

    const targetUrlParam = incomingUrl.searchParams.get("url");
    if (!targetUrlParam) {
        res.writeHead(400, { "Content-Type": "application/json" });
        return res.end(JSON.stringify({ error: "Missing 'url' query param" }));
    }

    try {
        const targetUrl = new URL(targetUrlParam);
        for (const [key, value] of incomingUrl.searchParams.entries()) {
            if (key !== "url") {
                targetUrl.searchParams.set(key, value);
            }
        }
        const chunks = [];
        for await (const chunk of req) {
            chunks.push(chunk);
        }
        const rawBody = Buffer.concat(chunks);
        const forwardHeaders = {};
        for (const [key, value] of Object.entries(req.headers)) {
            if (!["host", "connection", "content-length"].includes(key.toLowerCase()) && value) {
                forwardHeaders[key] = value;
            }
        }
        const upstreamRes = await fetch(targetUrl.toString(), {
            method: req.method,
            headers: forwardHeaders,
            body: ["GET", "HEAD"].includes(req.method) ? undefined : rawBody,
        });

        const responseText = await upstreamRes.text();
        const contentType = upstreamRes.headers.get("content-type") || "application/json; charset=utf-8";

        res.writeHead(upstreamRes.status, { "Content-Type": contentType });
        res.end(responseText);
    } catch (err) {
        res.writeHead(502, { "Content-Type": "application/json" });
        res.end(JSON.stringify({ error: "Proxy request failed", detail: err.message }));
    }
});

server.listen(PORT, "127.0.0.1", () => {
    console.log(`Local proxy running at http://localhost:${PORT}`);
});