import React, { useEffect, useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import { Coffee, Minus, Plus, ReceiptText, Send, ShoppingBag, Trash2 } from "lucide-react";
import { QRCodeSVG } from "qrcode.react";
import "./styles.css";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

function money(value) {
  return `$${Number(value).toFixed(2)}`;
}

function App() {
  const [menu, setMenu] = useState([]);
  const [cart, setCart] = useState({});
  const [customer, setCustomer] = useState({ customer_name: "", customer_phone: "", note: "" });
  const [orderResult, setOrderResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    fetch(`${API_URL}/menu`)
      .then((response) => response.json())
      .then(setMenu)
      .catch(() => setError("Could not load menu. Start the backend and refresh."));
  }, []);

  const categories = useMemo(() => [...new Set(menu.map((item) => item.category))], [menu]);
  const cartItems = useMemo(
    () =>
      Object.entries(cart)
        .map(([id, quantity]) => {
          const item = menu.find((menuItem) => menuItem.id === Number(id));
          return item ? { ...item, quantity } : null;
        })
        .filter(Boolean),
    [cart, menu],
  );
  const total = cartItems.reduce((sum, item) => sum + item.price * item.quantity, 0);

  function addItem(id) {
    setCart((current) => ({ ...current, [id]: (current[id] || 0) + 1 }));
  }

  function removeItem(id) {
    setCart((current) => {
      const quantity = (current[id] || 0) - 1;
      if (quantity <= 0) {
        const next = { ...current };
        delete next[id];
        return next;
      }
      return { ...current, [id]: quantity };
    });
  }

  async function submitOrder(event) {
    event.preventDefault();
    setError("");
    setLoading(true);
    setOrderResult(null);

    try {
      const response = await fetch(`${API_URL}/orders`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          ...customer,
          items: cartItems.map((item) => ({ menu_item_id: item.id, quantity: item.quantity })),
        }),
      });

      if (!response.ok) {
        const problem = await response.json();
        throw new Error(problem.detail || "Order failed.");
      }

      const data = await response.json();
      setOrderResult(data);
      setCart({});
      setCustomer({ customer_name: "", customer_phone: "", note: "" });
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="shell">
      <section className="menu-pane">
        <header className="topbar">
          <div>
            <p className="eyebrow">Fresh orders</p>
            <h1>Cafe Shop</h1>
          </div>
          <div className="brand-mark" aria-hidden="true">
            <Coffee size={28} />
          </div>
        </header>

        {error && <div className="alert">{error}</div>}

        {categories.map((category) => (
          <section className="category" key={category}>
            <h2>{category}</h2>
            <div className="menu-grid">
              {menu
                .filter((item) => item.category === category)
                .map((item) => (
                  <article className="menu-card" key={item.id}>
                    <img src={item.image_url} alt={item.name} />
                    <div className="menu-card-body">
                      <div>
                        <h3>{item.name}</h3>
                        <p>{item.description}</p>
                      </div>
                      <div className="menu-actions">
                        <strong>{money(item.price)}</strong>
                        <button type="button" onClick={() => addItem(item.id)} aria-label={`Add ${item.name}`}>
                          <Plus size={18} />
                        </button>
                      </div>
                    </div>
                  </article>
                ))}
            </div>
          </section>
        ))}
      </section>

      <aside className="order-pane">
        <div className="order-header">
          <ShoppingBag size={22} />
          <h2>Your Order</h2>
        </div>

        <div className="cart-list">
          {cartItems.length === 0 ? (
            <p className="empty">Choose drinks or food to begin.</p>
          ) : (
            cartItems.map((item) => (
              <div className="cart-row" key={item.id}>
                <div>
                  <strong>{item.name}</strong>
                  <span>{money(item.price * item.quantity)}</span>
                </div>
                <div className="stepper">
                  <button type="button" onClick={() => removeItem(item.id)} aria-label={`Remove ${item.name}`}>
                    {item.quantity === 1 ? <Trash2 size={16} /> : <Minus size={16} />}
                  </button>
                  <span>{item.quantity}</span>
                  <button type="button" onClick={() => addItem(item.id)} aria-label={`Add ${item.name}`}>
                    <Plus size={16} />
                  </button>
                </div>
              </div>
            ))
          )}
        </div>

        <form onSubmit={submitOrder} className="checkout-form">
          <label>
            Name
            <input
              required
              value={customer.customer_name}
              onChange={(event) => setCustomer({ ...customer, customer_name: event.target.value })}
              placeholder="Customer name"
            />
          </label>
          <label>
            Phone
            <input
              required
              value={customer.customer_phone}
              onChange={(event) => setCustomer({ ...customer, customer_phone: event.target.value })}
              placeholder="Phone number"
            />
          </label>
          <label>
            Note
            <textarea
              value={customer.note}
              onChange={(event) => setCustomer({ ...customer, note: event.target.value })}
              placeholder="Less ice, takeaway..."
            />
          </label>

          <div className="total-row">
            <span>Total</span>
            <strong>{money(total)}</strong>
          </div>

          <button className="submit" disabled={!cartItems.length || loading} type="submit">
            <Send size={18} />
            {loading ? "Sending..." : "Place Order"}
          </button>
        </form>

        {orderResult && (
          <section className="payment-panel">
            <div className="order-header">
              <ReceiptText size={20} />
              <h2>Pay With KHQR</h2>
            </div>
            <QRCodeSVG value={orderResult.order.qr_payload} size={190} level="M" includeMargin />
            <p>
              Order #{orderResult.order.id} · {money(orderResult.order.total)}
            </p>
          </section>
        )}
      </aside>
    </main>
  );
}

createRoot(document.getElementById("root")).render(<App />);
