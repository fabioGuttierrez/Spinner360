let stream;

const scanBtn = document.getElementById("scanBtn");
const connectBtn = document.getElementById("connectBtn");
const wifiBtn = document.getElementById("wifiBtn");
const validateBtn = document.getElementById("validateBtn");
const startBtn = document.getElementById("startBtn");
const stopBtn = document.getElementById("stopBtn");
const deviceList = document.getElementById("deviceList");
const connectHint = document.getElementById("connectHint");
const recordHint = document.getElementById("recordHint");
const recordMeter = document.getElementById("recordMeter");
const mediaHint = document.getElementById("mediaHint");
const streamBox = document.getElementById("streamBox");
const goproStatus = document.getElementById("goproStatus");
const reconnectStream = document.getElementById("reconnectStream");
const openPortrait = document.getElementById("openPortrait");

function setHint(el, text) {
  el.textContent = text;
}

async function apiGet(path) {
  const res = await fetch(path, { method: "GET" });
  return res.json();
}

async function apiPost(path, payload) {
  const res = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: payload ? JSON.stringify(payload) : null,
  });
  return res.json();
}

scanBtn.addEventListener("click", async () => {
  setHint(connectHint, "Escaneando...");
  const data = await apiPost("/api/gopro/scan");
  deviceList.innerHTML = "";
  (data.devices || []).forEach((device) => {
    const opt = document.createElement("option");
    opt.value = device;
    opt.textContent = device;
    deviceList.appendChild(opt);
  });
  setHint(connectHint, data.ok ? "GoPro encontrada." : "Nenhuma GoPro detectada.");
});

async function loadWifiNetworks() {
  setHint(connectHint, "Buscando redes Wi-Fi...");
  const res = await fetch("/api/wifi/scan");
  const data = await res.json();
  if (!data.ok) {
    setHint(connectHint, "Falha ao listar redes.");
    return;
  }
  deviceList.innerHTML = "";
  data.networks.forEach((network) => {
    const opt = document.createElement("option");
    opt.value = network;
    opt.textContent = network;
    deviceList.appendChild(opt);
  });
  setHint(connectHint, "Redes Wi-Fi carregadas.");
}

connectBtn.addEventListener("click", async () => {
  const ssid = document.getElementById("ssid").value;
  const password = document.getElementById("password").value;
  setHint(connectHint, "Conectando...");
  const data = await apiPost("/api/gopro/connect", { ssid, password });
  setHint(connectHint, data.message || "Conexao enviada.");
});

wifiBtn.addEventListener("click", async () => {
  const ssid = document.getElementById("ssid").value;
  const password = document.getElementById("password").value;
  setHint(connectHint, "Conectando Wi-Fi...");
  const res = await fetch("/api/wifi/connect", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ ssid, password }),
  });
  if (!res.ok) {
    const payload = await res.json();
    setHint(connectHint, payload.detail || "Falha ao conectar.");
    return;
  }
  const payload = await res.json();
  setHint(connectHint, payload.message || "Wi-Fi conectado.");
});

validateBtn.addEventListener("click", async () => {
  const data = await apiGet("/api/gopro/status");
  const statusText = data.connected ? "GoPro conectada" : "GoPro desconectada";
  setHint(connectHint, statusText);
});

startBtn.addEventListener("click", async () => {
  const data = await apiPost("/api/gopro/record/start");
  if (data.ok) {
    recordMeter.style.width = "100%";
    setHint(recordHint, "Gravando...");
  } else {
    setHint(recordHint, "Falha ao iniciar.");
  }
});

stopBtn.addEventListener("click", async () => {
  const data = await apiPost("/api/gopro/record/stop");
  if (data.ok) {
    recordMeter.style.width = "0%";
    setHint(recordHint, "Parado.");
  } else {
    setHint(recordHint, "Falha ao parar.");
  }
});

function connectStream() {
  if (stream) {
    stream.close();
  }
  stream = new EventSource("/api/status/stream");
  stream.onmessage = (event) => {
    const payload = JSON.parse(event.data);
    streamBox.textContent = JSON.stringify(payload, null, 2);
    const gopro = payload.gopro;
    const statusText = gopro.connected ? "conectada" : "desconectada";
    goproStatus.textContent = `GoPro: ${gopro.model} (${statusText})`;
    if (payload.media) {
      const fileInfo = payload.media.file_path ? ` (${payload.media.file_path})` : "";
      mediaHint.textContent = `Video: ${payload.media.status} - ${payload.media.message}${fileInfo}`;
    }
  };
  stream.onerror = () => {
    streamBox.textContent = "Stream desconectado. Clique em reconectar.";
  };
}

reconnectStream.addEventListener("click", connectStream);
openPortrait.addEventListener("click", () => {
  window.open("/ui/portrait.html", "portrait", "width=420,height=860");
});

connectStream();
loadWifiNetworks();
