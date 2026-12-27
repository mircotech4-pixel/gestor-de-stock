// Interfaz del gestor de stock: consume la API REST con fetch.
const STATUS_LABELS = {
  vencido: "Vencido",
  por_vencer: "Por vencer",
  stock_bajo: "Stock bajo",
  ok: "OK",
};

const form = document.getElementById("product-form");
const list = document.getElementById("product-list");
const emptyMsg = document.getElementById("empty");
const errorMsg = document.getElementById("form-error");
const search = document.getElementById("search");
const cancelBtn = document.getElementById("cancel-btn");
const formTitle = document.getElementById("form-title");

let currentFilter = "";

async function api(url, options = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (res.status === 204) return null;
  const data = await res.json();
  if (!res.ok) throw data;
  return data;
}

function formatDate(iso) {
  if (!iso) return "—";
  const [y, m, d] = iso.split("-");
  return `${d}/${m}/${y}`;
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

async function loadSummary() {
  const s = await api("/api/summary");
  for (const key of ["total", "vencido", "por_vencer", "stock_bajo"]) {
    document.getElementById(`c-${key}`).textContent = s[key];
  }
}

async function loadProducts() {
  const params = new URLSearchParams();
  if (search.value.trim()) params.set("q", search.value.trim());
  if (currentFilter) params.set("status", currentFilter);
  const products = await api(`/api/products?${params}`);

  list.innerHTML = products
    .map(
      (p) => `
      <tr>
        <td>${escapeHtml(p.name)}</td>
        <td>${escapeHtml(p.category)}</td>
        <td>${p.quantity} <small>(mín. ${p.min_stock})</small></td>
        <td>${formatDate(p.expiry_date)}</td>
        <td><span class="badge ${p.status}">${STATUS_LABELS[p.status]}</span></td>
        <td>
          <button class="link" data-edit="${p.id}">Editar</button>
          <button class="link delete" data-delete="${p.id}">Borrar</button>
        </td>
      </tr>`
    )
    .join("");
  emptyMsg.hidden = products.length > 0;
}

function refresh() {
  return Promise.all([loadSummary(), loadProducts()]);
}

function resetForm() {
  form.reset();
  document.getElementById("product-id").value = "";
  document.getElementById("min_stock").value = 5;
  formTitle.textContent = "Agregar producto";
  cancelBtn.hidden = true;
  errorMsg.textContent = "";
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const id = document.getElementById("product-id").value;
  const payload = {};
  for (const field of ["name", "category", "quantity", "min_stock", "expiry_date"]) {
    payload[field] = document.getElementById(field).value;
  }
  try {
    await api(id ? `/api/products/${id}` : "/api/products", {
      method: id ? "PUT" : "POST",
      body: JSON.stringify(payload),
    });
    resetForm();
    refresh();
  } catch (err) {
    errorMsg.textContent = err.errors
      ? Object.entries(err.errors).map(([k, v]) => `${k}: ${v}`).join(" · ")
      : "No se pudo guardar el producto.";
  }
});

cancelBtn.addEventListener("click", resetForm);

list.addEventListener("click", async (e) => {
  const editId = e.target.dataset.edit;
  const deleteId = e.target.dataset.delete;
  if (editId) {
    const p = await api(`/api/products/${editId}`);
    document.getElementById("product-id").value = p.id;
    for (const field of ["name", "category", "quantity", "min_stock"]) {
      document.getElementById(field).value = p[field];
    }
    document.getElementById("expiry_date").value = p.expiry_date || "";
    formTitle.textContent = `Editando: ${p.name}`;
    cancelBtn.hidden = false;
    window.scrollTo({ top: 0, behavior: "smooth" });
  }
  if (deleteId) {
    await api(`/api/products/${deleteId}`, { method: "DELETE" });
    refresh();
  }
});

document.getElementById("summary").addEventListener("click", (e) => {
  const card = e.target.closest(".card");
  if (!card) return;
  currentFilter = card.dataset.filter;
  document.querySelectorAll(".card").forEach((c) => c.classList.toggle("active", c === card));
  loadProducts();
});

let searchTimer;
search.addEventListener("input", () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(loadProducts, 250);
});

refresh();
