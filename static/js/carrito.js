// -----------------------------
// carrito.js
// -----------------------------

let cart = JSON.parse(localStorage.getItem("sweetland_cart")) || [];

function addToCart(productData) {
    const [name, price, id] = productData;
    const existing = cart.find(item => item.id === id);

    if (existing) {
        existing.qty += 1;
    } else {
        cart.push({ id, name, price, qty: 1 });
    }

    localStorage.setItem("sweetland_cart", JSON.stringify(cart));
    updateCartCount();
    showNotification(name);
}

function updateCartCount() {
    const totalItems = cart.reduce((sum, item) => sum + item.qty, 0);
    const cartCountEl = document.getElementById("cart-count");
    if (cartCountEl) cartCountEl.textContent = totalItems;
}

function showNotification(productName) {
    let notification = document.getElementById("cart-notification");
    if (!notification) {
        notification = document.createElement("div");
        notification.id = "cart-notification";
        Object.assign(notification.style, {
            position: "fixed", top: "20px", right: "20px",
            backgroundColor: "#4caf50", color: "#fff",
            padding: "10px 20px", borderRadius: "10px",
            zIndex: "1000", transition: "opacity 0.5s", opacity: "0"
        });
        document.body.appendChild(notification);
    }
    notification.textContent = `¡${productName} fue añadido al carrito!`;
    notification.style.opacity = "1";
    setTimeout(() => { notification.style.opacity = "0"; }, 2000);
}

function renderCart() {
    const cartList = document.getElementById("cart-list");
    const totalDisplay = document.getElementById("total");
    if (!cartList || !totalDisplay) return;

    cartList.innerHTML = "";
    let total = 0;
    cart.forEach(item => {
        const li = document.createElement("li");
        li.textContent = `${item.qty} x ${item.name} - $${item.price * item.qty}`;
        cartList.appendChild(li);
        total += item.price * item.qty;
    });
    totalDisplay.textContent = `$${total}`;
}

function finalizeOrder() {
    if (cart.length === 0) {
        alert("Tu carrito está vacío.");
        return;
    }

    const direccion = document.getElementById("direccion").value.trim();
    const telefono = document.getElementById("telefono").value.trim();

    if (!direccion || !telefono) {
        alert("Por favor completa tu dirección y teléfono.");
        return;
    }

    const productos = cart.map(item => ({ id_producto: item.id, cantidad: item.qty }));

    fetch("/finalizar_pedido", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ productos, direccion, telefono })
    })
    .then(res => res.json())
    .then(data => {
        if (data.error) {
            alert(data.error);
        } else {
            alert(data.mensaje);
            clearCartAndReload();
        }
    })
    .catch(err => console.error("Error:", err));
}

function clearCartAndReload() {
    localStorage.removeItem("sweetland_cart");
    cart = [];
    renderCart();
    updateCartCount();
}

window.addEventListener("load", function () {
    const loader = document.getElementById("loader");
    const contenido = document.getElementById("contenido-carrito");
    if (loader && contenido) {
        contenido.style.display = "none";
        loader.style.display = "block";
        setTimeout(() => {
            loader.style.display = "none";
            contenido.style.display = "block";
            renderCart();
            updateCartCount();
        }, 2000);
    } else {
        renderCart();
        updateCartCount();
    }
});

document.addEventListener("DOMContentLoaded", () => {
    renderCart();
    updateCartCount();
});

// Abrir modal
function openPedidoModal() {
    document.getElementById("pedido-modal").style.display = "block";
}

// Cerrar modal
function closePedidoModal() {
    document.getElementById("pedido-modal").style.display = "none";
}

// Enviar pedido con dirección y teléfono
document.getElementById("pedido-form")?.addEventListener("submit", function(e){
    e.preventDefault();

    const direccion = document.getElementById("direccion").value;
    const telefono = document.getElementById("telefono").value;

    if(cart.length === 0){
        alert("Tu carrito está vacío.");
        return;
    }

    const productos = cart.map(item => ({ id_producto: item.id, cantidad: item.qty }));

    fetch("/finalizar_pedido", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ productos, direccion, telefono })
    })
    .then(res => res.json())
    .then(data => {
        if(data.error){
            alert(data.error);
        } else {
            alert(data.mensaje);
            closePedidoModal();
            clearCartAndReload();
        }
    })
    .catch(err => console.error("Error:", err));
});

// Cerrar modal si se da click fuera de la caja
window.onclick = function(event) {
    const modal = document.getElementById("pedido-modal");
    if(event.target == modal){
        closePedidoModal();
    }
}
