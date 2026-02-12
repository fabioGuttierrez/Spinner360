const form = document.getElementById("eventForm");
const hint = document.getElementById("eventHint");
const list = document.getElementById("eventsList");
const cancelEdit = document.getElementById("cancelEdit");

let editingId = null;
let activeEventId = null;

function setEditing(event) {
  editingId = event.id;
  form.name.value = event.name;
  form.duration_seconds.value = event.duration_seconds;
  form.countdown_seconds.value = event.countdown_seconds;
  form.normal_seconds.value = event.normal_seconds;
  form.slow_seconds.value = event.slow_seconds;
  form.fps.value = event.fps;
  form.quality.value = event.quality;
  form.boomerang.checked = event.boomerang;
  hint.textContent = `Editando evento #${event.id}.`;
}

function clearEditing() {
  editingId = null;
  form.reset();
  hint.textContent = "Preencha os campos e salve.";
}

async function refreshEvents() {
  const res = await fetch("/api/events");
  const data = await res.json();
  try {
    const activeRes = await fetch("/api/events/active");
    if (activeRes.ok) {
      const active = await activeRes.json();
      activeEventId = active.id;
    } else {
      activeEventId = null;
    }
  } catch {
    activeEventId = null;
  }
  if (!Array.isArray(data) || data.length === 0) {
    list.textContent = "Nenhum evento cadastrado.";
    return;
  }
  list.innerHTML = "";
  data.forEach((event) => {
    const item = document.createElement("div");
    item.className = "event-item";
    const info = document.createElement("div");
    const activeLabel = event.id === activeEventId ? " (ativo)" : "";
    info.textContent = `#${event.id} - ${event.name}${activeLabel}`;
    const actions = document.createElement("div");
    actions.className = "event-actions";
    const editBtn = document.createElement("button");
    editBtn.className = "btn";
    editBtn.textContent = "Editar";
    editBtn.addEventListener("click", () => setEditing(event));
    const deleteBtn = document.createElement("button");
    deleteBtn.className = "btn danger";
    deleteBtn.textContent = "Excluir";
    deleteBtn.addEventListener("click", async () => {
      await fetch(`/api/events/${event.id}`, { method: "DELETE" });
      await refreshEvents();
    });
    actions.appendChild(editBtn);
    const activeBtn = document.createElement("button");
    activeBtn.className = "btn";
    activeBtn.textContent = "Ativar";
    activeBtn.addEventListener("click", async () => {
      await fetch(`/api/events/active/${event.id}`, { method: "POST" });
      await refreshEvents();
    });
    actions.appendChild(activeBtn);
    actions.appendChild(deleteBtn);
    item.appendChild(info);
    item.appendChild(actions);
    list.appendChild(item);
  });
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = new FormData(form);
  if (!data.has("preset")) {
    data.append("preset", "default");
  }
  if (!data.has("delay_seconds")) {
    data.append("delay_seconds", "3");
  }
  if (!data.has("frame_x")) {
    data.append("frame_x", "0");
  }
  if (!data.has("frame_y")) {
    data.append("frame_y", "0");
  }
  hint.textContent = "Salvando...";
  const url = editingId ? `/api/events/${editingId}/with-assets` : "/api/events/with-assets";
  const res = await fetch(url, {
    method: "POST",
    body: data,
  });
  if (res.ok) {
    hint.textContent = editingId ? "Evento atualizado." : "Evento salvo.";
    clearEditing();
    await refreshEvents();
    return;
  }
  const payload = await res.json();
  hint.textContent = payload.detail || "Falha ao salvar.";
});

cancelEdit.addEventListener("click", () => {
  clearEditing();
});

refreshEvents();
