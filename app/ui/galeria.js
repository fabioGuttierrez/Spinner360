const listEl = document.getElementById("mediaList");
const qrBox = document.getElementById("qrBox");
const qrHint = document.getElementById("qrHint");
const refreshBtn = document.getElementById("refreshBtn");
const latestBtn = document.getElementById("latestBtn");
const recentOnly = document.getElementById("recentOnly");
const reprocessBtn = document.getElementById("reprocessBtn");

let items = [];
let selected = null;

function formatSize(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  if (bytes < 1024 * 1024 * 1024) return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
  return `${(bytes / 1024 / 1024 / 1024).toFixed(1)} GB`;
}

function formatDate(ts) {
  const date = new Date(ts * 1000);
  return date.toLocaleString("pt-BR");
}

function formatAgo(ts) {
  const diff = Math.max(0, Date.now() / 1000 - ts);
  if (diff < 60) return `agora ha pouco`;
  if (diff < 3600) return `ha ${Math.floor(diff / 60)} min`;
  if (diff < 86400) return `ha ${Math.floor(diff / 3600)} h`;
  return `ha ${Math.floor(diff / 86400)} d`;
}

function isRecent(ts, minutes = 10) {
  return Date.now() / 1000 - ts <= minutes * 60;
}

async function loadItems() {
  listEl.textContent = "Carregando...";
  const res = await fetch("/api/media/items");
  const data = await res.json();
  if (!Array.isArray(data) || data.length === 0) {
    listEl.textContent = "Nenhum video processado.";
    items = [];
    return;
  }
  items = data;
  renderList();
  if (!selected && items.length > 0) {
    selectItem(items[0]);
  }
}

function renderList() {
  listEl.innerHTML = "";
  const filtered = recentOnly.checked
    ? items.filter((item) => isRecent(item.updated_at))
    : items;
  if (filtered.length === 0) {
    listEl.textContent = recentOnly.checked
      ? "Nenhum video nos ultimos 10 minutos."
      : "Nenhum video processado.";
    return;
  }
  filtered.forEach((item, idx) => {
    const row = document.createElement("button");
    row.className = "media-row";
    if (selected && selected.name === item.name) {
      row.classList.add("active");
    }
    row.type = "button";
    const badge = idx === 0 ? "<span class=\"media-badge\">mais recente</span>" : "";
    const recent = isRecent(item.updated_at) ? "<span class=\"media-badge alt\">novo</span>" : "";
    const thumbUrl = `/videos/${item.path}#t=0.1`;
    row.innerHTML = `
      <div class="media-thumb-wrap">
        <video class="media-thumb" muted playsinline preload="metadata" src="${thumbUrl}"></video>
      </div>
      <div class="media-card-body">
        <div class="media-title">${item.name} ${badge} ${recent}</div>
        <div class="media-meta">${formatSize(item.size)} - ${formatDate(item.updated_at)} (${formatAgo(item.updated_at)})</div>
      </div>
    `;
    row.addEventListener("click", () => selectItem(item));
    listEl.appendChild(row);
  });
}

async function selectItem(item) {
  selected = item;
  renderList();
  reprocessBtn.disabled = false;
  qrBox.textContent = "Gerando QR...";
  qrHint.textContent = "Gerando link seguro.";
  const res = await fetch("/api/media/token", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ event_id: item.event_id, name: item.name }),
  });
  if (!res.ok) {
    qrBox.textContent = "Falha ao gerar QR.";
    qrHint.textContent = "Tente novamente.";
    return;
  }
  const data = await res.json();
  const base = window.location.origin;
  const qrUrl = `/api/media/qrcode?token=${encodeURIComponent(data.token)}&base=${encodeURIComponent(base)}`;
  const img = document.createElement("img");
  img.alt = "QR Code";
  img.src = `${qrUrl}&t=${Date.now()}`;
  img.className = "qr-image";
  qrBox.innerHTML = "";
  qrBox.appendChild(img);
  qrHint.textContent = "Aponte a camera do celular para baixar.";
}

async function reprocessSelected() {
  if (!selected) return;
  reprocessBtn.disabled = true;
  qrHint.textContent = "Reprocessando video...";
  const res = await fetch("/api/media/reprocess", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ event_id: selected.event_id, name: selected.name }),
  });
  if (!res.ok) {
    const payload = await res.json().catch(() => ({}));
    qrHint.textContent = payload.detail || "Falha ao reprocessar.";
    reprocessBtn.disabled = false;
    return;
  }
  qrHint.textContent = "Reprocessado. Atualizando lista...";
  await loadItems();
  reprocessBtn.disabled = false;
}

refreshBtn.addEventListener("click", loadItems);
latestBtn.addEventListener("click", () => {
  if (items.length > 0) {
    selectItem(items[0]);
  }
});
recentOnly.addEventListener("change", renderList);
reprocessBtn.addEventListener("click", reprocessSelected);
loadItems();
