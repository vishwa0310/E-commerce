// /* ===== Shared helpers for every page ===== */
// const Auth = {
//   get access() { return localStorage.getItem("access"); },
//   get refresh() { return localStorage.getItem("refresh"); },
//   save(tokens) {
//     localStorage.setItem("access", tokens.access);
//     if (tokens.refresh) localStorage.setItem("refresh", tokens.refresh);
//   },
//   get user() { try { return JSON.parse(localStorage.getItem("user")); } catch { return null; } },
//   set user(u) { localStorage.setItem("user", JSON.stringify(u)); },
//   clear() { ["access", "refresh", "user"].forEach(k => localStorage.removeItem(k)); },
//   get loggedIn() { return !!this.access; },
// };

// const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
// const money = n => "₹" + Number(n).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
// const PLACEHOLDER = "/static/images/placeholder.svg";

// function errMsg(e) {
//   const d = e && e.data;
//   if (!d) return "Network error. Is the server running?";
//   if (typeof d === "string") return d;
//   if (d.detail) return d.detail;
//   return Object.entries(d).map(([k, v]) => `${k}: ${Array.isArray(v) ? v.join(" ") : v}`).join(" | ");
// }

// async function refreshAccess() {
//   if (!Auth.refresh) return false;
//   try {
//     const res = await fetch("/api/auth/token/refresh/", {
//       method: "POST", headers: { "Content-Type": "application/json" },
//       body: JSON.stringify({ refresh: Auth.refresh }),
//     });
//     if (!res.ok) return false;
//     Auth.save(await res.json());
//     return true;
//   } catch { return false; }
// }

// /* apiFetch("/products/") -> parsed JSON. Throws {status, data} on error. Auto-refreshes expired token once. */
// async function apiFetch(path, options = {}, retry = true) {
//   const headers = { ...(options.headers || {}) };
//   if (!(options.body instanceof FormData)) headers["Content-Type"] = "application/json";
//   if (Auth.access) headers["Authorization"] = "Bearer " + Auth.access;
//   let res;
//   try { res = await fetch("/api" + path, { ...options, headers }); }
//   catch { throw { status: 0, data: null }; }
//   if (res.status === 401 && retry && Auth.refresh) {
//     if (await refreshAccess()) return apiFetch(path, options, false);
//     Auth.clear(); updateNavbar();
//   }
//   const data = res.status === 204 ? null : await res.json().catch(() => null);
//   if (!res.ok) throw { status: res.status, data };
//   return data;
// }

// function toast(msg, type = "success") {
//   let box = document.getElementById("toast-box");
//   if (!box) {
//     box = document.createElement("div");
//     box.id = "toast-box"; box.className = "toast-container position-fixed top-0 end-0 p-3"; box.style.zIndex = 2000;
//     document.body.appendChild(box);
//   }
//   const el = document.createElement("div");
//   el.className = `toast align-items-center text-bg-${type} border-0`;
//   el.innerHTML = `<div class="d-flex"><div class="toast-body">${esc(msg)}</div><button class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button></div>`;
//   box.appendChild(el);
//   const t = new bootstrap.Toast(el, { delay: 3500 });
//   t.show(); el.addEventListener("hidden.bs.toast", () => el.remove());
// }

// function requireLogin() {
//   if (!Auth.loggedIn) { location.href = "/login/?next=" + encodeURIComponent(location.pathname + location.search); return false; }
//   return true;
// }

// async function logout() {
//   try { await apiFetch("/auth/logout/", { method: "POST", body: JSON.stringify({ refresh: Auth.refresh }) }); } catch {}
//   Auth.clear(); location.href = "/";
// }

// async function updateCartBadge() {
//   const b = document.getElementById("cart-badge");
//   if (!b) return;
//   if (!Auth.loggedIn) { b.textContent = "0"; return; }
//   try { const c = await apiFetch("/cart/"); b.textContent = c.count; } catch {}
// }

// function updateNavbar() {
//   const u = Auth.user, on = Auth.loggedIn;
//   document.querySelectorAll(".guest-only").forEach(e => e.classList.toggle("d-none", on));
//   document.querySelectorAll(".user-only").forEach(e => e.classList.toggle("d-none", !on));
//   document.querySelectorAll(".staff-only").forEach(e => e.classList.toggle("d-none", !(on && u && u.is_staff)));
//   const n = document.getElementById("nav-username");
//   if (n && u) n.textContent = u.first_name || u.username;
// }

// /* ---- cart ---- */
// async function addToCart(productId, qty = 1) {
//   if (!requireLogin()) return;
//   try { await apiFetch("/cart/items/", { method: "POST", body: JSON.stringify({ product_id: productId, quantity: qty }) }); toast("Added to cart"); updateCartBadge(); }
//   catch (e) { toast(errMsg(e), "danger"); }
// }

// /* Buy now = go straight to checkout with ONLY this product (cart is not touched) */
// function buyNow(productId, qty = 1) {
//   if (!requireLogin()) return;
//   location.href = `/checkout/?buy=${productId}&qty=${qty}`;
// }

// /* ---- wishlist ---- */
// const wishIds = new Set();
// async function loadWishIds() {
//   if (!Auth.loggedIn) return;
//   try { (await apiFetch("/wishlist/")).forEach(i => wishIds.add(i.product.id)); } catch {}
// }
// async function toggleWish(productId, btn) {
//   if (!requireLogin()) return;
//   try {
//     if (wishIds.has(productId)) { await apiFetch(`/wishlist/${productId}/`, { method: "DELETE" }); wishIds.delete(productId); toast("Removed from wishlist", "secondary"); }
//     else { await apiFetch("/wishlist/", { method: "POST", body: JSON.stringify({ product_id: productId }) }); wishIds.add(productId); toast("Added to wishlist"); }
//     if (btn) btn.innerHTML = wishIds.has(productId) ? '<i class="bi bi-heart-fill text-danger"></i>' : '<i class="bi bi-heart"></i>';
//   } catch (e) { toast(errMsg(e), "danger"); }
// }

// /* ---- product image: 1 image = plain, many images = numbered buttons (1 2 3) ---- */
// function imageBlock(p) {
//   const imgs = (p.gallery && p.gallery.length) ? p.gallery : [p.image || PLACEHOLDER];
//   const link = `/product/?id=${p.id}`;
//   if (imgs.length === 1) {
//     return `<a href="${link}"><img src="${esc(imgs[0])}" class="card-img-top product-img" alt="${esc(p.name)}"></a>`;
//   }
//   const id = "c" + p.id + "-" + Math.random().toString(36).slice(2, 7);
//   return `<div id="${id}" class="carousel slide">
//     <div class="carousel-inner">
//       ${imgs.map((u, i) => `<div class="carousel-item ${i === 0 ? "active" : ""}"><a href="${link}"><img src="${esc(u)}" class="d-block w-100 product-img" alt="${esc(p.name)}"></a></div>`).join("")}
//     </div>
//     <div class="img-pager">
//       ${imgs.map((u, i) => `<button type="button" class="${i === 0 ? "active" : ""}" data-bs-target="#${id}" data-bs-slide-to="${i}">${i + 1}</button>`).join("")}
//     </div>
//   </div>`;
// }

// /* selected number button highlight aaga */
// document.addEventListener("slid.bs.carousel", e => {
//   const pg = e.target.querySelector(".img-pager");
//   if (pg) [...pg.children].forEach((b, i) => b.classList.toggle("active", i === e.to));
// });

// /* ---- product card (home, products, ...) ---- */
// function productCard(p) {
//   const heart = wishIds.has(p.id) ? '<i class="bi bi-heart-fill text-danger"></i>' : '<i class="bi bi-heart"></i>';
//   const dis = p.stock > 0 ? "" : "disabled";
//   return `<div class="col-6 col-md-4 col-lg-3"><div class="card product-card h-100 position-relative">
//     <button class="btn btn-light btn-sm wish-btn" onclick="toggleWish(${p.id}, this)">${heart}</button>
//     ${imageBlock(p)}
//     <div class="card-body d-flex flex-column">
//       <small class="text-muted">${esc(p.category_name || "")}</small>
//       <a class="text-decoration-none text-dark fw-semibold" href="/product/?id=${p.id}">${esc(p.name)}</a>
//       <div class="fs-5 text-primary my-1">${money(p.price)}</div>
//       ${p.stock > 0 ? `<small class="text-success">In stock (${p.stock})</small>` : '<small class="text-danger">Out of stock</small>'}
//       <div class="d-flex gap-2 mt-auto pt-2">
//         <button class="btn btn-outline-primary btn-sm flex-fill" ${dis} onclick="addToCart(${p.id})"><i class="bi bi-cart-plus"></i> Cart</button>
//         <button class="btn btn-success btn-sm flex-fill" ${dis} onclick="buyNow(${p.id})"><i class="bi bi-lightning-charge-fill"></i> Buy now</button>
//       </div>
//     </div></div></div>`;
// }

// /* ---- DEMO payment screen (only when real Razorpay keys are not set, DEBUG mode) ---- */
// function demoPayment(orderId, amountPaise) {
//   return new Promise(resolve => {
//     const id = "demoPayModal";
//     const old = document.getElementById(id);
//     if (old) old.remove();
//     const methods = [
//       ["gpay", "GPay", "#4285F4", "bi-google"],
//       ["phonepe", "PhonePe", "#5f259f", "bi-phone"],
//       ["paytm", "Paytm", "#00baf2", "bi-wallet2"],
//       ["card", "Credit / Debit Card", "#212529", "bi-credit-card-2-front"],
//     ];
//     const el = document.createElement("div");
//     el.className = "modal fade"; el.id = id; el.tabIndex = -1;
//     el.innerHTML = `<div class="modal-dialog modal-dialog-centered"><div class="modal-content">
//       <div class="modal-header"><h5 class="modal-title">Pay ${money(amountPaise / 100)}</h5><button type="button" class="btn-close" data-bs-dismiss="modal"></button></div>
//       <div class="modal-body">
//         <div class="alert alert-warning py-2 small mb-3">DEMO payment. No real money. Do not enter real card details.</div>
//         <div class="list-group">
//           ${methods.map(([k, label, color, icon], i) => `<label class="list-group-item d-flex align-items-center gap-3" style="cursor:pointer">
//             <input class="form-check-input mt-0" type="radio" name="dm" value="${k}" ${i === 0 ? "checked" : ""}>
//             <span class="badge rounded-pill p-2" style="background:${color}"><i class="bi ${icon}"></i></span>
//             <span class="fw-semibold">${label}</span></label>`).join("")}
//         </div>
//       </div>
//       <div class="modal-footer"><button type="button" id="demoPayBtn" class="btn btn-success w-100">Pay now (demo)</button></div>
//     </div></div>`;
//     document.body.appendChild(el);
//     const modal = new bootstrap.Modal(el);
//     let done = false;
//     el.querySelector("#demoPayBtn").onclick = async () => {
//       const method = el.querySelector('input[name="dm"]:checked').value;
//       const btn = el.querySelector("#demoPayBtn"); btn.disabled = true;
//       try {
//         await apiFetch("/payments/demo/", { method: "POST", body: JSON.stringify({ order_id: orderId, method }) });
//         done = true; modal.hide(); toast("Payment successful (demo)!");
//         setTimeout(() => (location.href = "/orders/"), 1200);
//       } catch (e) { toast(errMsg(e), "danger"); btn.disabled = false; }
//     };
//     el.addEventListener("hidden.bs.modal", () => {
//       el.remove();
//       if (!done) toast("Payment cancelled. You can pay later from My Orders.", "warning");
//       resolve();
//     });
//     modal.show();
//   });
// }

// /* ---- Razorpay payment flow (used by checkout + orders pages) ---- */
// async function startPayment(orderId) {
//   let info;
//   try { info = await apiFetch("/payments/create/", { method: "POST", body: JSON.stringify({ order_id: orderId }) }); }
//   catch (e) { toast(errMsg(e), "danger"); return; }
//   if (info.demo) { await demoPayment(info.order_id, info.amount); return; }
//   if (typeof Razorpay === "undefined") { toast("Razorpay script failed to load.", "danger"); return; }

//   let finished = false;
//   const markFailed = () => apiFetch("/payments/failed/", { method: "POST", body: JSON.stringify({ razorpay_order_id: info.razorpay_order_id }) }).catch(() => {});
//   const rzp = new Razorpay({
//     key: info.key, amount: info.amount, currency: info.currency, order_id: info.razorpay_order_id,
//     name: "Vishwa Shop", description: "Order #" + info.order_id,
//     prefill: { name: info.name, email: info.email, contact: info.phone },
//     theme: { color: "#0d6efd" },
//     config: { display: {
//       blocks: {
//         upi: { name: "GPay / PhonePe / UPI", instruments: [{ method: "upi" }] },
//         card: { name: "Credit / Debit Card", instruments: [{ method: "card" }] },
//       },
//       sequence: ["block.upi", "block.card"],
//       preferences: { show_default_blocks: true },
//     } },
//     handler: async function (resp) {
//       finished = true;
//       try {
//         await apiFetch("/payments/verify/", { method: "POST", body: JSON.stringify(resp) });  // server checks signature
//         toast("Payment successful!");
//       } catch (e) { toast(errMsg(e), "danger"); }
//       setTimeout(() => (location.href = "/orders/"), 1200);
//     },
//     modal: { ondismiss: function () {
//       if (finished) return;
//       markFailed(); toast("Payment cancelled. You can pay later from My Orders.", "warning");
//       setTimeout(() => (location.href = "/orders/"), 1500);
//     } },
//   });
//   rzp.on("payment.failed", r => { markFailed(); toast("Payment failed: " + ((r.error && r.error.description) || "try again"), "danger"); });
//   rzp.open();
// }

// document.addEventListener("DOMContentLoaded", () => { updateNavbar(); updateCartBadge(); });



/* ===== Shared helpers for every page ===== */
const Auth = {
  get access() { return localStorage.getItem("access"); },
  get refresh() { return localStorage.getItem("refresh"); },
  save(tokens) {
    localStorage.setItem("access", tokens.access);
    if (tokens.refresh) localStorage.setItem("refresh", tokens.refresh);
  },
  get user() { try { return JSON.parse(localStorage.getItem("user")); } catch { return null; } },
  set user(u) { localStorage.setItem("user", JSON.stringify(u)); },
  clear() { ["access", "refresh", "user"].forEach(k => localStorage.removeItem(k)); },
  get loggedIn() { return !!this.access; },
};

const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const money = n => "₹" + Number(n).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const PLACEHOLDER = "/static/images/placeholder.svg";

function errMsg(e) {
  const d = e && e.data;
  if (!d) return "Network error. Is the server running?";
  if (typeof d === "string") return d;
  if (d.detail) return d.detail;
  return Object.entries(d).map(([k, v]) => `${k}: ${Array.isArray(v) ? v.join(" ") : v}`).join(" | ");
}

async function refreshAccess() {
  if (!Auth.refresh) return false;
  try {
    const res = await fetch("/api/auth/token/refresh/", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh: Auth.refresh }),
    });
    if (!res.ok) return false;
    Auth.save(await res.json());
    return true;
  } catch { return false; }
}

/* apiFetch("/products/") -> parsed JSON. Throws {status, data} on error. Auto-refreshes expired token once. */
async function apiFetch(path, options = {}, retry = true) {
  const headers = { ...(options.headers || {}) };
  if (!(options.body instanceof FormData)) headers["Content-Type"] = "application/json";
  if (Auth.access) headers["Authorization"] = "Bearer " + Auth.access;
  let res;
  try { res = await fetch("/api" + path, { ...options, headers }); }
  catch { throw { status: 0, data: null }; }
  if (res.status === 401 && retry && Auth.refresh) {
    if (await refreshAccess()) return apiFetch(path, options, false);
    Auth.clear(); updateNavbar();
  }
  const data = res.status === 204 ? null : await res.json().catch(() => null);
  if (!res.ok) throw { status: res.status, data };
  return data;
}

function toast(msg, type = "success") {
  let box = document.getElementById("toast-box");
  if (!box) {
    box = document.createElement("div");
    box.id = "toast-box"; box.className = "toast-container position-fixed top-0 end-0 p-3"; box.style.zIndex = 2000;
    document.body.appendChild(box);
  }
  const el = document.createElement("div");
  el.className = `toast align-items-center text-bg-${type} border-0`;
  el.innerHTML = `<div class="d-flex"><div class="toast-body">${esc(msg)}</div><button class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button></div>`;
  box.appendChild(el);
  const t = new bootstrap.Toast(el, { delay: 3500 });
  t.show(); el.addEventListener("hidden.bs.toast", () => el.remove());
}

function requireLogin() {
  if (!Auth.loggedIn) { location.href = "/login/?next=" + encodeURIComponent(location.pathname + location.search); return false; }
  return true;
}

async function logout() {
  try { await apiFetch("/auth/logout/", { method: "POST", body: JSON.stringify({ refresh: Auth.refresh }) }); } catch {}
  Auth.clear(); location.href = "/";
}

async function updateCartBadge() {
  const b = document.getElementById("cart-badge");
  if (!b) return;
  if (!Auth.loggedIn) { b.textContent = "0"; return; }
  try { const c = await apiFetch("/cart/"); b.textContent = c.count; } catch {}
}

function updateNavbar() {
  const u = Auth.user, on = Auth.loggedIn;
  document.querySelectorAll(".guest-only").forEach(e => e.classList.toggle("d-none", on));
  document.querySelectorAll(".user-only").forEach(e => e.classList.toggle("d-none", !on));
  document.querySelectorAll(".staff-only").forEach(e => e.classList.toggle("d-none", !(on && u && u.is_staff)));
  const n = document.getElementById("nav-username");
  if (n && u) n.textContent = u.first_name || u.username;
}

/* ---- cart ---- */
async function addToCart(productId, qty = 1) {
  if (!requireLogin()) return;
  try { await apiFetch("/cart/items/", { method: "POST", body: JSON.stringify({ product_id: productId, quantity: qty }) }); toast("Added to cart"); updateCartBadge(); }
  catch (e) { toast(errMsg(e), "danger"); }
}

/* Buy now = go straight to checkout with ONLY this product (cart is not touched) */
function buyNow(productId, qty = 1) {
  if (!requireLogin()) return;
  location.href = `/checkout/?buy=${productId}&qty=${qty}`;
}

/* ---- wishlist ---- */
const wishIds = new Set();
async function loadWishIds() {
  if (!Auth.loggedIn) return;
  try { (await apiFetch("/wishlist/")).forEach(i => wishIds.add(i.product.id)); } catch {}
}
async function toggleWish(productId, btn) {
  if (!requireLogin()) return;
  try {
    if (wishIds.has(productId)) { await apiFetch(`/wishlist/${productId}/`, { method: "DELETE" }); wishIds.delete(productId); toast("Removed from wishlist", "secondary"); }
    else { await apiFetch("/wishlist/", { method: "POST", body: JSON.stringify({ product_id: productId }) }); wishIds.add(productId); toast("Added to wishlist"); }
    if (btn) btn.innerHTML = wishIds.has(productId) ? '<i class="bi bi-heart-fill text-danger"></i>' : '<i class="bi bi-heart"></i>';
  } catch (e) { toast(errMsg(e), "danger"); }
}

/* ---- product image: 1 image = plain, many images = numbered buttons (1 2 3) ---- */
function imageBlock(p) {
  const imgs = (p.gallery && p.gallery.length) ? p.gallery : [p.image || PLACEHOLDER];
  const link = `/product/?id=${p.id}`;
  if (imgs.length === 1) {
    return `<a href="${link}"><img src="${esc(imgs[0])}" class="card-img-top product-img" alt="${esc(p.name)}"></a>`;
  }
  const id = "c" + p.id + "-" + Math.random().toString(36).slice(2, 7);
  return `<div id="${id}" class="carousel slide">
    <div class="carousel-inner">
      ${imgs.map((u, i) => `<div class="carousel-item ${i === 0 ? "active" : ""}"><a href="${link}"><img src="${esc(u)}" class="d-block w-100 product-img" alt="${esc(p.name)}"></a></div>`).join("")}
    </div>
    <div class="img-pager">
      ${imgs.map((u, i) => `<button type="button" class="${i === 0 ? "active" : ""}" data-bs-target="#${id}" data-bs-slide-to="${i}">${i + 1}</button>`).join("")}
    </div>
  </div>`;
}

/* selected number button highlight aaga */
document.addEventListener("slid.bs.carousel", e => {
  const pg = e.target.querySelector(".img-pager");
  if (pg) [...pg.children].forEach((b, i) => b.classList.toggle("active", i === e.to));
});

/* ---- product card (home, products, ...) ---- */
function productCard(p) {
  const heart = wishIds.has(p.id) ? '<i class="bi bi-heart-fill text-danger"></i>' : '<i class="bi bi-heart"></i>';
  const dis = p.stock > 0 ? "" : "disabled";
  return `<div class="col-6 col-md-4 col-lg-3"><div class="card product-card h-100 position-relative">
    <button class="btn btn-light btn-sm wish-btn" onclick="toggleWish(${p.id}, this)">${heart}</button>
    ${imageBlock(p)}
    <div class="card-body d-flex flex-column">
      <small class="text-muted">${esc(p.category_name || "")}</small>
      <a class="text-decoration-none text-dark fw-semibold" href="/product/?id=${p.id}">${esc(p.name)}</a>
      <div class="fs-5 text-primary my-1">${money(p.price)}</div>
      ${p.stock > 0 ? `<small class="text-success">In stock (${p.stock})</small>` : '<small class="text-danger">Out of stock</small>'}
      <div class="d-flex gap-2 mt-auto pt-2">
        <button class="btn btn-outline-primary btn-sm flex-fill" ${dis} onclick="addToCart(${p.id})"><i class="bi bi-cart-plus"></i> Cart</button>
        <button class="btn btn-success btn-sm flex-fill" ${dis} onclick="buyNow(${p.id})"><i class="bi bi-lightning-charge-fill"></i> Buy now</button>
      </div>
    </div></div></div>`;
}

/* ---- QR code library (loaded only when the demo payment screen opens) ---- */
function loadQrLib() {
  return new Promise(resolve => {
    if (window.QRCode) return resolve(true);
    const s = document.createElement("script");
    s.src = "https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js";
    s.onload = () => resolve(true);
    s.onerror = () => resolve(false);
    document.head.appendChild(s);
  });
}

/* ---- DEMO payment screen (only when real Razorpay keys are not set, DEBUG mode) ---- */
function demoPayment(orderId, amountPaise) {
  return new Promise(async resolve => {
    const id = "demoPayModal";
    const old = document.getElementById(id);
    if (old) old.remove();

    /* key, label, brand colour, icon, QR colour, app name */
    const methods = [
      { k: "gpay",    label: "GPay",                icon: "bi-google",              color: "#4285F4", qr: "#1a73e8", app: "Google Pay" },
      { k: "phonepe", label: "PhonePe",             icon: "bi-phone",               color: "#5f259f", qr: "#5f259f", app: "PhonePe" },
      { k: "paytm",   label: "Paytm",               icon: "bi-wallet2",             color: "#00baf2", qr: "#002e6e", app: "Paytm" },
      { k: "card",    label: "Credit / Debit Card", icon: "bi-credit-card-2-front", color: "#212529", qr: null,      app: "Card" },
    ];
    const amount = money(amountPaise / 100);

    const el = document.createElement("div");
    el.className = "modal fade"; el.id = id; el.tabIndex = -1;
    el.innerHTML = `<div class="modal-dialog modal-dialog-centered"><div class="modal-content">
      <div class="modal-header"><h5 class="modal-title">Pay ${amount}</h5><button type="button" class="btn-close" data-bs-dismiss="modal"></button></div>
      <div class="modal-body">
        <div id="demoNote" class="alert alert-warning py-2 small mb-3">DEMO payment. No real money. Do not enter real card details.</div>
        <div class="list-group mb-3">
          ${methods.map((m, i) => `<label class="list-group-item d-flex align-items-center gap-3" style="cursor:pointer">
            <input class="form-check-input mt-0" type="radio" name="dm" value="${m.k}" ${i === 0 ? "checked" : ""}>
            <span class="badge rounded-pill p-2" style="background:${m.color}"><i class="bi ${m.icon}"></i></span>
            <span class="fw-semibold">${m.label}</span></label>`).join("")}
        </div>
        <div id="demoQrBox" class="text-center border rounded p-3 bg-light"></div>
      </div>
      <div class="modal-footer"><button type="button" id="demoPayBtn" class="btn btn-success w-100">Pay now (demo)</button></div>
    </div></div>`;
    document.body.appendChild(el);

    const qrBox = el.querySelector("#demoQrBox");
    const payBtn = el.querySelector("#demoPayBtn");
    const qrReady = await loadQrLib();

    /* QR photos uploaded by the shop owner in Django admin (Payment QR codes) */
    let qrPhotos = {};
    try { qrPhotos = await apiFetch("/payments/qr/"); } catch (e) {}

    /* show the uploaded QR photo (if any), else a generated demo QR, for GPay / PhonePe / Paytm */
    function showMethod(key) {
      const m = methods.find(x => x.k === key);
      const note = el.querySelector("#demoNote");
      qrBox.innerHTML = "";
      if (!m.qr) {
        note.textContent = "DEMO payment. No real money. Do not enter real card details.";
        qrBox.innerHTML = '<i class="bi bi-credit-card-2-front fs-1"></i><div class="small text-muted mt-2">Card payment (demo). No card details needed.</div>';
        payBtn.textContent = "Pay now (demo)";
        return;
      }
      const photo = qrPhotos[m.k];
      const holder = document.createElement("div");
      holder.className = "d-inline-block bg-white p-2 rounded border";
      qrBox.appendChild(holder);
      if (photo) {
        note.textContent = `Scan this QR with ${m.app} and pay ${amount}. Then click "I have paid". (Payment is not verified automatically.)`;
        holder.innerHTML = `<img src="${esc(photo.url)}" alt="${esc(m.app)} QR" style="width:230px;max-width:100%;height:auto">`;
      } else {
        note.textContent = "DEMO payment. No real money. Do not enter real card details.";
        /* demo text only: not a real UPI link, so no real payment can happen by scanning */
        const text = `DEMO PAYMENT | Vishwa Shop | Order #${orderId} | ${amount} | via ${m.app}`;
        if (qrReady && window.QRCode) {
          new QRCode(holder, { text, width: 190, height: 190, colorDark: m.qr, colorLight: "#ffffff", correctLevel: QRCode.CorrectLevel.M });
        } else {
          holder.innerHTML = '<div class="text-danger small p-3">QR could not load. Check internet.</div>';
        }
      }
      const cap = document.createElement("div");
      cap.className = "mt-2";
      cap.innerHTML = `<div class="fw-semibold">Scan with ${m.app}</div>`
        + (photo && photo.upi_id ? `<div class="small">UPI ID: <strong>${esc(photo.upi_id)}</strong></div>` : "")
        + `<div class="small text-muted">Amount: ${amount}</div>`;
      qrBox.appendChild(cap);
      payBtn.textContent = "I have paid (demo)";
    }
    el.querySelectorAll('input[name="dm"]').forEach(r => r.addEventListener("change", () => showMethod(r.value)));
    showMethod("gpay");

    const modal = new bootstrap.Modal(el);
    let done = false;
    payBtn.onclick = async () => {
      const method = el.querySelector('input[name="dm"]:checked').value;
      payBtn.disabled = true;
      try {
        await apiFetch("/payments/demo/", { method: "POST", body: JSON.stringify({ order_id: orderId, method }) });
        done = true; modal.hide(); toast("Payment successful (demo)!");
        setTimeout(() => (location.href = "/orders/"), 1200);
      } catch (e) { toast(errMsg(e), "danger"); payBtn.disabled = false; }
    };
    el.addEventListener("hidden.bs.modal", () => {
      el.remove();
      if (!done) toast("Payment cancelled. You can pay later from My Orders.", "warning");
      resolve();
    });
    modal.show();
  });
}

/* ---- Razorpay payment flow (used by checkout + orders pages) ---- */
async function startPayment(orderId) {
  let info;
  try { info = await apiFetch("/payments/create/", { method: "POST", body: JSON.stringify({ order_id: orderId }) }); }
  catch (e) { toast(errMsg(e), "danger"); return; }
  if (info.demo) { await demoPayment(info.order_id, info.amount); return; }
  if (typeof Razorpay === "undefined") { toast("Razorpay script failed to load.", "danger"); return; }

  let finished = false;
  const markFailed = () => apiFetch("/payments/failed/", { method: "POST", body: JSON.stringify({ razorpay_order_id: info.razorpay_order_id }) }).catch(() => {});
  const rzp = new Razorpay({
    key: info.key, amount: info.amount, currency: info.currency, order_id: info.razorpay_order_id,
    name: "Vishwa Shop", description: "Order #" + info.order_id,
    prefill: { name: info.name, email: info.email, contact: info.phone },
    theme: { color: "#0d6efd" },
    config: { display: {
      blocks: {
        upi: { name: "GPay / PhonePe / UPI", instruments: [{ method: "upi" }] },
        card: { name: "Credit / Debit Card", instruments: [{ method: "card" }] },
      },
      sequence: ["block.upi", "block.card"],
      preferences: { show_default_blocks: true },
    } },
    handler: async function (resp) {
      finished = true;
      try {
        await apiFetch("/payments/verify/", { method: "POST", body: JSON.stringify(resp) });  // server checks signature
        toast("Payment successful!");
      } catch (e) { toast(errMsg(e), "danger"); }
      setTimeout(() => (location.href = "/orders/"), 1200);
    },
    modal: { ondismiss: function () {
      if (finished) return;
      markFailed(); toast("Payment cancelled. You can pay later from My Orders.", "warning");
      setTimeout(() => (location.href = "/orders/"), 1500);
    } },
  });
  rzp.on("payment.failed", r => { markFailed(); toast("Payment failed: " + ((r.error && r.error.description) || "try again"), "danger"); });
  rzp.open();
}

document.addEventListener("DOMContentLoaded", () => { updateNavbar(); updateCartBadge(); });
