/*
 * 房间互动动画：送花与砸蛋
 * GPL-3.0，作为 townsquare 修改版的一部分发布。
 */
const ALLOWED_REACTIONS = {
  flower: { flying: "🌹", impact: ["🌸", "✨", "💖"] },
  egg: { flying: "🥚", impact: ["💥", "🍳", "✨"] }
};

let toastOffset = 0;

function findSeat(playerId) {
  if (!playerId) return null;
  const seats = Array.from(document.querySelectorAll("[data-player-id]"));
  const seat = seats.find(
    element => element.dataset.playerId === String(playerId)
  );
  return seat ? seat.querySelector(".player") || seat : null;
}

function addToast(text) {
  const toast = document.createElement("div");
  toast.textContent = text;
  const offset = toastOffset;
  toastOffset = (toastOffset + 1) % 4;

  Object.assign(toast.style, {
    position: "fixed",
    left: "50%",
    bottom: `${7 + offset * 6}vh`,
    transform: "translateX(-50%) translateY(12px)",
    zIndex: "100002",
    padding: "9px 16px",
    maxWidth: "88vw",
    borderRadius: "999px",
    background: "rgba(20, 20, 20, 0.9)",
    color: "#fff",
    fontSize: "15px",
    lineHeight: "1.35",
    textAlign: "center",
    pointerEvents: "none",
    boxShadow: "0 6px 20px rgba(0, 0, 0, 0.4)",
    opacity: "0",
    transition: "opacity .2s ease, transform .2s ease"
  });

  document.body.appendChild(toast);
  requestAnimationFrame(() => {
    toast.style.opacity = "1";
    toast.style.transform = "translateX(-50%) translateY(0)";
  });

  window.setTimeout(() => {
    toast.style.opacity = "0";
    toast.style.transform = "translateX(-50%) translateY(12px)";
    window.setTimeout(() => toast.remove(), 220);
  }, 2200);
}

function createImpact(x, y, symbols) {
  symbols.forEach((symbol, index) => {
    const impact = document.createElement("div");
    impact.textContent = symbol;
    Object.assign(impact.style, {
      position: "fixed",
      left: `${x}px`,
      top: `${y}px`,
      zIndex: "100001",
      fontSize: index === 0 ? "64px" : "38px",
      lineHeight: "1",
      pointerEvents: "none",
      transform: "translate(-50%, -50%) scale(.25)",
      opacity: "1",
      filter: "drop-shadow(0 4px 5px rgba(0, 0, 0, .4))"
    });
    document.body.appendChild(impact);

    const angle = (index - 1) * 0.8;
    const dx = Math.cos(angle) * (45 + index * 14);
    const dy = Math.sin(angle) * (45 + index * 14) - 20;

    if (typeof impact.animate !== "function") {
      window.setTimeout(() => impact.remove(), 650);
      return;
    }

    const animation = impact.animate(
      [
        { transform: "translate(-50%, -50%) scale(.25)", opacity: 1 },
        {
          transform:
            `translate(calc(-50% + ${dx}px), calc(-50% + ${dy}px)) scale(1.5)`,
          opacity: 0
        }
      ],
      {
        duration: 650 + index * 90,
        easing: "cubic-bezier(.15,.8,.2,1)",
        fill: "forwards"
      }
    );
    animation.onfinish = () => impact.remove();
  });
}

function runFlight(startX, startY, endX, endY, symbol, type, onFinish) {
  const effect = document.createElement("div");
  effect.textContent = symbol;
  Object.assign(effect.style, {
    position: "fixed",
    left: "0",
    top: "0",
    zIndex: "100000",
    fontSize: "clamp(38px, 7vw, 68px)",
    lineHeight: "1",
    pointerEvents: "none",
    filter: "drop-shadow(0 5px 5px rgba(0, 0, 0, .45))",
    willChange: "transform, opacity"
  });
  document.body.appendChild(effect);

  const middleX = (startX + endX) / 2;
  const distance = Math.hypot(endX - startX, endY - startY);
  const arcHeight = Math.min(170, Math.max(70, distance * 0.28));
  const middleY = Math.min(startY, endY) - arcHeight;
  const turns = type === "egg" ? 720 : 270;

  if (typeof effect.animate !== "function") {
    effect.style.transform =
      `translate3d(${endX}px, ${endY}px, 0) translate(-50%, -50%)`;
    window.setTimeout(() => {
      effect.remove();
      onFinish();
    }, 900);
    return;
  }

  const animation = effect.animate(
    [
      {
        transform:
          `translate3d(${startX}px, ${startY}px, 0) ` +
          "translate(-50%, -50%) scale(.55) rotate(0deg)",
        opacity: 0
      },
      {
        transform:
          `translate3d(${middleX}px, ${middleY}px, 0) ` +
          `translate(-50%, -50%) scale(1.25) rotate(${turns / 2}deg)`,
        opacity: 1,
        offset: 0.52
      },
      {
        transform:
          `translate3d(${endX}px, ${endY}px, 0) ` +
          `translate(-50%, -50%) scale(.95) rotate(${turns}deg)`,
        opacity: 1
      }
    ],
    {
      duration: type === "egg" ? 900 : 1050,
      easing: "cubic-bezier(.18,.72,.22,1)",
      fill: "forwards"
    }
  );

  animation.onfinish = () => {
    effect.remove();
    onFinish();
  };
}

export function playReaction(event, players) {
  const config = event && ALLOWED_REACTIONS[event.type];
  if (!config || !Array.isArray(players)) return;

  const sender = players.find(player => player.id === event.fromPlayerId);
  const target = players.find(player => player.id === event.toPlayerId);
  if (!sender || !target) return;

  const senderName = sender.name || "某位玩家";
  const targetName = target.name || "某位玩家";
  addToast(
    event.type === "flower"
      ? `${senderName} 向 ${targetName} 送了一朵花`
      : `${senderName} 向 ${targetName} 砸了一个鸡蛋`
  );

  const fromElement = findSeat(event.fromPlayerId);
  const toElement = findSeat(event.toPlayerId);
  if (!fromElement || !toElement) return;

  const fromRect = fromElement.getBoundingClientRect();
  const toRect = toElement.getBoundingClientRect();
  const startX = fromRect.left + fromRect.width / 2;
  const startY = fromRect.top + fromRect.height / 2;
  const endX = toRect.left + toRect.width / 2;
  const endY = toRect.top + toRect.height / 2;

  runFlight(
    startX,
    startY,
    endX,
    endY,
    config.flying,
    event.type,
    () => createImpact(endX, endY, config.impact)
  );
}
