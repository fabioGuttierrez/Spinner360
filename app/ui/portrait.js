const statusEl = document.getElementById("portraitStatus");
const videoEl = document.getElementById("portraitVideo");
const prevBtn = document.getElementById("prevBtn");
const nextBtn = document.getElementById("nextBtn");

let playlist = [];
let index = 0;

async function loadPlaylist() {
  statusEl.textContent = "Carregando...";
  const res = await fetch("/api/media/list");
  const data = await res.json();
  if (!Array.isArray(data) || data.length === 0) {
    statusEl.textContent = "Sem videos processados.";
    playlist = [];
    return;
  }
  playlist = data.map((path) => `/videos/${path}`);
  index = 0;
  playCurrent();
}

function playCurrent() {
  if (playlist.length === 0) {
    return;
  }
  videoEl.src = playlist[index];
  videoEl.play().catch(() => {
    statusEl.textContent = "Falha ao reproduzir.";
  });
  statusEl.textContent = `Reproduzindo ${index + 1}/${playlist.length}`;
}

videoEl.addEventListener("ended", () => {
  if (playlist.length === 0) {
    return;
  }
  index = (index + 1) % playlist.length;
  playCurrent();
});

prevBtn.addEventListener("click", () => {
  if (playlist.length === 0) {
    return;
  }
  index = (index - 1 + playlist.length) % playlist.length;
  playCurrent();
});

nextBtn.addEventListener("click", () => {
  if (playlist.length === 0) {
    return;
  }
  index = (index + 1) % playlist.length;
  playCurrent();
});

loadPlaylist();
setInterval(loadPlaylist, 15000);
