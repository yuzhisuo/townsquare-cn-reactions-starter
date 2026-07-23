/*
 * Render 单服务部署入口：同时提供 dist 静态文件与 WebSocket。
 */
const fs = require("fs");
const http = require("http");
const path = require("path");
const WebSocket = require("ws");

const PORT = Number(process.env.PORT || 10000);
const DIST_DIR = path.resolve(__dirname, "..", "dist");
const PING_INTERVAL = 30000;
const MAX_MESSAGES_PER_WINDOW = 150;
const RATE_WINDOW_MS = 30000;
const REACTION_COOLDOWN_MS = 2000;
const REACTION_TYPES = new Set(["flower", "egg"]);

const MIME_TYPES = {
  ".css": "text/css; charset=utf-8",
  ".gif": "image/gif",
  ".html": "text/html; charset=utf-8",
  ".ico": "image/x-icon",
  ".jpeg": "image/jpeg",
  ".jpg": "image/jpeg",
  ".js": "application/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".map": "application/json; charset=utf-8",
  ".png": "image/png",
  ".svg": "image/svg+xml",
  ".ttf": "font/ttf",
  ".woff": "font/woff",
  ".woff2": "font/woff2"
};

function sendText(res, status, body, contentType = "text/plain; charset=utf-8") {
  res.writeHead(status, {
    "Content-Type": contentType,
    "Cache-Control": "no-store"
  });
  res.end(body);
}

function safeStaticPath(urlPath) {
  let decoded;
  try {
    decoded = decodeURIComponent(urlPath.split("?")[0]);
  } catch (error) {
    return null;
  }

  const normalized = path.posix.normalize(decoded);
  const relative = normalized.replace(/^\/+/, "");
  const resolved = path.resolve(DIST_DIR, relative);
  if (resolved !== DIST_DIR && !resolved.startsWith(DIST_DIR + path.sep)) {
    return null;
  }
  return resolved;
}

function serveFile(res, filePath) {
  fs.stat(filePath, (statError, stats) => {
    if (statError || !stats.isFile()) {
      const indexPath = path.join(DIST_DIR, "index.html");
      fs.readFile(indexPath, (indexError, indexData) => {
        if (indexError) {
          sendText(res, 503, "前端尚未构建。请先执行 npm run build。");
          return;
        }
        res.writeHead(200, {
          "Content-Type": MIME_TYPES[".html"],
          "Cache-Control": "no-cache"
        });
        res.end(indexData);
      });
      return;
    }

    const extension = path.extname(filePath).toLowerCase();
    res.writeHead(200, {
      "Content-Type": MIME_TYPES[extension] || "application/octet-stream",
      "Cache-Control":
        extension === ".html"
          ? "no-cache"
          : "public, max-age=86400, immutable"
    });

    const stream = fs.createReadStream(filePath);
    stream.on("error", () => {
      if (!res.headersSent) sendText(res, 500, "读取文件失败");
      else res.destroy();
    });
    stream.pipe(res);
  });
}

const server = http.createServer((req, res) => {
  if (req.url === "/healthz") {
    sendText(res, 200, "ok");
    return;
  }
  if (req.url && req.url.startsWith("/ws/")) {
    sendText(res, 426, "请使用 WebSocket 连接");
    return;
  }

  const filePath = safeStaticPath(req.url || "/");
  if (!filePath) {
    sendText(res, 400, "无效路径");
    return;
  }

  serveFile(
    res,
    req.url === "/" || req.url === ""
      ? path.join(DIST_DIR, "index.html")
      : filePath
  );
});

const wss = new WebSocket.Server({ noServer: true });
const channels = new Map();

function sanitizeConnectionPath(req) {
  const requestUrl = new URL(req.url, "http://localhost");
  const parts = requestUrl.pathname.split("/").filter(Boolean);
  if (parts.length !== 3 || parts[0] !== "ws") return null;

  const channel = parts[1].toLowerCase();
  const playerId = parts[2].toLowerCase();
  if (!/^[a-z0-9]{1,10}$/.test(channel)) return null;
  if (playerId !== "host" && !/^[a-z0-9]{1,64}$/.test(playerId)) return null;
  return { channel, playerId };
}

function originAllowed(req) {
  const origin = req.headers.origin;
  if (!origin) return true;
  try {
    const originUrl = new URL(origin);
    const forwardedHost =
      req.headers["x-forwarded-host"] || req.headers.host || "";
    if (
      originUrl.hostname === "localhost" ||
      originUrl.hostname === "127.0.0.1"
    ) {
      return true;
    }
    return originUrl.host === forwardedHost;
  } catch (error) {
    return false;
  }
}

server.on("upgrade", (req, socket, head) => {
  const connection = sanitizeConnectionPath(req);
  if (!connection || !originAllowed(req)) {
    socket.write("HTTP/1.1 403 Forbidden\r\n\r\n");
    socket.destroy();
    return;
  }

  wss.handleUpgrade(req, socket, head, ws => {
    ws.channel = connection.channel;
    ws.playerId = connection.playerId;
    wss.emit("connection", ws, req);
  });
});

function getChannel(channel) {
  if (!channels.has(channel)) channels.set(channel, new Set());
  return channels.get(channel);
}

function broadcast(channel, payload, exclude = null) {
  const clients = channels.get(channel);
  if (!clients) return;
  const data =
    typeof payload === "string" || Buffer.isBuffer(payload)
      ? payload
      : JSON.stringify(payload);

  clients.forEach(client => {
    if (
      client !== exclude &&
      client.readyState === WebSocket.OPEN
    ) {
      client.send(data);
    }
  });
}

function sendDirect(channel, sender, routingTable) {
  if (!routingTable || typeof routingTable !== "object") return;
  const clients = channels.get(channel);
  if (!clients) return;

  clients.forEach(client => {
    const message = routingTable[client.playerId];
    if (
      client !== sender &&
      message &&
      client.readyState === WebSocket.OPEN
    ) {
      client.send(JSON.stringify(message));
    }
  });
}

function rateLimitPassed(ws) {
  const now = Date.now();
  if (!ws.rateWindowStartedAt || now - ws.rateWindowStartedAt >= RATE_WINDOW_MS) {
    ws.rateWindowStartedAt = now;
    ws.messageCount = 0;
  }
  ws.messageCount += 1;
  return ws.messageCount <= MAX_MESSAGES_PER_WINDOW;
}

function handleReaction(ws, payload) {
  if (ws.playerId === "host") return;
  if (!payload || !REACTION_TYPES.has(payload.type)) return;

  const now = Date.now();
  if (now - ws.lastReactionAt < REACTION_COOLDOWN_MS) return;

  const toPlayerId =
    typeof payload.toPlayerId === "string"
      ? payload.toPlayerId.toLowerCase()
      : "";

  if (
    !/^[a-z0-9]{1,64}$/.test(toPlayerId) ||
    toPlayerId === ws.playerId
  ) {
    return;
  }

  const clients = channels.get(ws.channel);
  const targetIsOnline =
    clients &&
    Array.from(clients).some(
      client =>
        client.readyState === WebSocket.OPEN &&
        client.playerId === toPlayerId
    );

  if (!targetIsOnline) return;
  ws.lastReactionAt = now;

  broadcast(ws.channel, [
    "reaction",
    {
      id: `${now}-${Math.random().toString(36).slice(2, 10)}`,
      fromPlayerId: ws.playerId,
      toPlayerId,
      type: payload.type,
      createdAt: now
    }
  ]);
}

wss.on("connection", ws => {
  const channelClients = getChannel(ws.channel);

  if (
    ws.playerId === "host" &&
    Array.from(channelClients).some(
      client =>
        client.playerId === "host" &&
        client.readyState === WebSocket.OPEN
    )
  ) {
    ws.close(1000, `房间“${ws.channel}”已经存在说书人`);
    return;
  }

  ws.isAlive = true;
  ws.pingStartedAt = Date.now();
  ws.latency = 0;
  ws.rateWindowStartedAt = Date.now();
  ws.messageCount = 0;
  ws.lastReactionAt = 0;
  channelClients.add(ws);

  ws.on("pong", () => {
    ws.isAlive = true;
    ws.latency = Math.round((Date.now() - ws.pingStartedAt) / 2);
  });

  ws.on("message", rawData => {
    if (!rateLimitPassed(ws)) {
      ws.close(1008, "消息发送过于频繁，请刷新页面后重试");
      return;
    }

    let command;
    let payload;
    try {
      [command, payload] = JSON.parse(rawData.toString());
    } catch (error) {
      return;
    }

    switch (command) {
      case "ping":
        channelClients.forEach(client => {
          if (
            client !== ws &&
            client.readyState === WebSocket.OPEN &&
            (ws.playerId === "host" || client.playerId === "host")
          ) {
            const message = JSON.stringify(["ping", payload]).replace(
              /latency/,
              String((client.latency || 0) + (ws.latency || 0))
            );
            client.send(message);
          }
        });
        break;
      case "direct":
        sendDirect(ws.channel, ws, payload);
        break;
      case "reaction":
        handleReaction(ws, payload);
        break;
      default:
        broadcast(ws.channel, rawData, ws);
        break;
    }
  });

  ws.on("close", () => {
    const clients = channels.get(ws.channel);
    if (!clients) return;
    clients.delete(ws);
    if (clients.size === 0) channels.delete(ws.channel);
  });

  ws.on("error", error => {
    console.error(`[ws] ${ws.channel}/${ws.playerId}:`, error.message);
  });
});

const heartbeatTimer = setInterval(() => {
  wss.clients.forEach(ws => {
    if (ws.isAlive === false) {
      ws.terminate();
      return;
    }
    ws.isAlive = false;
    ws.pingStartedAt = Date.now();
    ws.ping();
  });
}, PING_INTERVAL);

server.on("close", () => clearInterval(heartbeatTimer));
server.listen(PORT, "0.0.0.0", () => {
  console.log(`Clocktower server listening on port ${PORT}`);
  console.log(`Static directory: ${DIST_DIR}`);
});
