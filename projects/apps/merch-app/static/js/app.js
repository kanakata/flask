(function () {
  const STORAGE_KEY = 'flask_merch_cart_v1';

  function readCart() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      const parsed = raw ? JSON.parse(raw) : [];
      return Array.isArray(parsed) ? parsed : [];
    } catch {
      return [];
    }
  }

  function writeCart(items) {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(items));
    syncBadges(items);
  }

  function formatMoney(amount, currency = 'USD') {
    const num = Number(amount) || 0;
    return `${currency} ${num.toFixed(2)}`;
  }

  function showToast(message) {
    const toast = document.getElementById('toast');
    if (!toast) return;
    toast.textContent = message;
    toast.classList.add('is-visible');
    clearTimeout(showToast._t);
    showToast._t = setTimeout(() => toast.classList.remove('is-visible'), 2200);
  }

  function syncBadges(items = readCart()) {
    const totalQty = items.reduce(
      (sum, item) => sum + (Number(item.qty) || 0),
      0
    );
    document.querySelectorAll('[data-cart-count]').forEach((el) => {
      el.textContent = String(totalQty);
    });
  }

  function addToCart(item) {
    const items = readCart();
    const existing = items.find(
      (x) => String(x.id) === String(item.id) && x.size === item.size
    );
    if (existing) {
      existing.qty += Number(item.qty) || 1;
    } else {
      items.push({
        id: item.id,
        name: item.name,
        price: Number(item.price) || 0,
        size: item.size || 'M',
        qty: Number(item.qty) || 1,
        url: item.url || '#',
      });
    }
    writeCart(items);
    showToast(`Added ${item.name} (${item.size}) to cart`);
  }

  function initFilters() {
    const buttons = document.querySelectorAll('[data-filter]');
    const cards = document.querySelectorAll('[data-category]');
    if (!buttons.length || !cards.length) return;

    buttons.forEach((btn) => {
      btn.addEventListener('click', () => {
        const category = btn.dataset.filter;
        buttons.forEach((b) => b.classList.toggle('is-active', b === btn));
        cards.forEach((card) => {
          const match =
            category === 'all' || card.dataset.category === category;
          card.classList.toggle('hidden', !match);
        });
      });
    });
  }

  function initAddButtons() {
    document.querySelectorAll('[data-add-to-cart]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const form = btn.closest('[data-product-form]');
        const selectedSize =
          form?.querySelector('input[name="size"]:checked')?.value ||
          btn.dataset.size ||
          'M';
        const qtyInput = form?.querySelector('input[name="qty"]');
        const qty = Math.max(1, parseInt(qtyInput?.value || '1', 10) || 1);

        addToCart({
          id: btn.dataset.id,
          name: btn.dataset.name,
          price: btn.dataset.price,
          size: selectedSize,
          qty,
          url: btn.dataset.url,
        });
      });
    });
  }

  function renderCartPage() {
    const tbody = document.getElementById('cart-items');
    const emptyState = document.getElementById('cart-empty');
    const populatedState = document.getElementById('cart-populated');
    const subtotalEl = document.getElementById('cart-subtotal');
    if (!tbody || !emptyState || !populatedState) return;

    const items = readCart();
    if (!items.length) {
      emptyState.classList.remove('hidden');
      populatedState.classList.add('hidden');
      return;
    }

    emptyState.classList.add('hidden');
    populatedState.classList.remove('hidden');

    const currency = document.body.dataset.currency || 'USD';
    tbody.innerHTML = items
      .map(
        (item, idx) => `
          <tr>
            <td><a href="${item.url}"><strong>${item.name}</strong></a></td>
            <td>${item.size}</td>
            <td>${formatMoney(item.price, currency)}</td>
            <td>
              <input class="qty-input" type="number" min="1" max="99" value="${
                item.qty
              }" data-qty-index="${idx}" aria-label="Quantity for ${item.name}">
            </td>
            <td>${formatMoney(item.price * item.qty, currency)}</td>
            <td>
              <button class="btn btn-danger" type="button" data-remove-index="${idx}">Remove</button>
            </td>
          </tr>
        `
      )
      .join('');

    const subtotal = items.reduce((sum, x) => sum + x.price * x.qty, 0);
    if (subtotalEl) subtotalEl.textContent = formatMoney(subtotal, currency);

    tbody.querySelectorAll('[data-qty-index]').forEach((input) => {
      input.addEventListener('change', () => {
        const i = Number(input.dataset.qtyIndex);
        const nextItems = readCart();
        nextItems[i].qty = Math.max(1, parseInt(input.value, 10) || 1);
        writeCart(nextItems);
        renderCartPage();
      });
    });

    tbody.querySelectorAll('[data-remove-index]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const i = Number(btn.dataset.removeIndex);
        const nextItems = readCart().filter((_, idx) => idx !== i);
        writeCart(nextItems);
        renderCartPage();
      });
    });
  }

  function renderCheckoutSummary() {
    const list = document.getElementById('checkout-items');
    const totalEl = document.getElementById('checkout-total');
    const hiddenCart = document.getElementById('cart-payload');
    if (!list || !totalEl) return;

    const items = readCart();
    const currency = document.body.dataset.currency || 'USD';
    const shipping = Number(document.body.dataset.shipping || 0);

    if (!items.length) {
      list.innerHTML = `<li class="muted">Your cart is currently empty.</li>`;
      totalEl.textContent = formatMoney(0, currency);
      return;
    }

    list.innerHTML = items
      .map(
        (item) =>
          `<li>${item.qty} × ${item.name} (${
            item.size
          }) — <strong>${formatMoney(
            item.price * item.qty,
            currency
          )}</strong></li>`
      )
      .join('');

    const subtotal = items.reduce((sum, x) => sum + x.price * x.qty, 0);
    totalEl.textContent = formatMoney(subtotal + shipping, currency);
    if (hiddenCart) hiddenCart.value = JSON.stringify(items);
  }

  document.addEventListener('DOMContentLoaded', () => {
    syncBadges();
    initFilters();
    initAddButtons();
    renderCartPage();
    renderCheckoutSummary();
  });
})();
