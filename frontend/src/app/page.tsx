
"use client";

import { useState } from "react";
import {
  LayoutDashboard,
  ArrowLeftRight,
  Wallet,
  History,
  UserRound,
  Bell,
  Send,
  Plus,
  ArrowDownLeft,
  ArrowUpRight,
  CreditCard,
  ShieldCheck
} from "lucide-react";

const navigation = [
  { label: "Overview", icon: LayoutDashboard },
  { label: "Transfers", icon: ArrowLeftRight },
  { label: "Wallets", icon: Wallet },
  { label: "Transactions", icon: History },
  { label: "Profile", icon: UserRound }
];

const currencies = [
  { name: "US Dollar", code: "USD", balance: "5,240.00", symbol: "$" },
  { name: "Nigerian Naira", code: "NGN", balance: "2,450,000.00", symbol: "₦" },
  { name: "Euro", code: "EUR", balance: "1,250.00", symbol: "€" },
  { name: "British Pound", code: "GBP", balance: "850.00", symbol: "£" },
  { name: "Tether", code: "USDT", balance: "500.00", symbol: "$" },
  { name: "USD Coin", code: "USDC", balance: "250.00", symbol: "$" }
];

export default function Home() {
  const [active, setActive] = useState("Overview");

  return (
    <div className="dashboard">
      <aside className="sidebar">
        <div className="logo">remit<span>.</span></div>

        <div className="nav-label">MAIN MENU</div>
        <nav>
          {navigation.map((item) => {
            const Icon = item.icon;
            return (
              <button
                key={item.label}
                className={`nav-item ${active === item.label ? "active" : ""}`}
                onClick={() => setActive(item.label)}
              >
                <Icon size={18} />
                {item.label}
              </button>
            );
          })}
        </nav>

        <div className="nav-label">ACCOUNT</div>
        <div className="nav-item">
          <ShieldCheck size={18} />
          Security
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <div>
            <h1>{active}</h1>
            <div className="muted">Your money. Across borders. Made simple.</div>
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: 20 }}>
            <Bell size={20} color="#718096" />
            <div className="avatar">R</div>
          </div>
        </header>

        {active === "Overview" && (
          <>
            <section className="balance-card">
              <div>
                <p>Total portfolio value · Demo</p>
                <h2>$12,840.50</h2>
                <p>Illustrative balance — not real funds</p>
              </div>
              <button className="primary-button" onClick={() => setActive("Transfers")}>
                <Send size={15} style={{ marginRight: 8, verticalAlign: "middle" }} />
                Send money
              </button>
            </section>

            <div className="section-heading">
              <h2>Your wallets</h2>
              <button className="primary-button" onClick={() => setActive("Wallets")}>
                View wallets
              </button>
            </div>

            <section className="cards">
              {currencies.slice(0, 3).map((wallet) => (
                <div className="card" key={wallet.code}>
                  <h3>{wallet.name}</h3>
                  <strong>{wallet.symbol}{wallet.balance}</strong>
                  <div className="currency">{wallet.code} wallet · Demo</div>
                </div>
              ))}
            </section>

            <div className="content-grid">
              <section className="card">
                <div className="section-heading">
                  <h2>Recent transactions</h2>
                  <button onClick={() => setActive("Transactions")}>View all</button>
                </div>

                {[
                  ["Transfer to John", "Today · Demo transaction", "-$250.00", false],
                  ["Money received", "Yesterday · Demo transaction", "+$500.00", true],
                  ["Wallet deposit", "17 Dec · Demo transaction", "+$1,000.00", true]
                ].map((transaction) => (
                  <div className="transaction" key={transaction[0]}>
                    <div>
                      <div className="transaction-name">{transaction[0]}</div>
                      <div className="transaction-date">{transaction[1]}</div>
                    </div>
                    <div className={`amount ${transaction[3] ? "positive" : "negative"}`}>
                      {transaction[2]}
                    </div>
                  </div>
                ))}
              </section>

              <section className="card">
                <h2>Quick actions</h2>
                <button className="quick-action" onClick={() => setActive("Transfers")}>
                  <span className="action-icon"><Send size={18} /></span>
                  Send money
                </button>
                <button className="quick-action" onClick={() => setActive("Wallets")}>
                  <span className="action-icon"><Plus size={18} /></span>
                  Add money
                </button>
                <button className="quick-action" onClick={() => setActive("Transactions")}>
                  <span className="action-icon"><History size={18} /></span>
                  Transaction history
                </button>
              </section>
            </div>
          </>
        )}

        {active === "Transfers" && (
          <section className="card">
            <h2>International money transfer</h2>
            <p className="muted">Transfer preview only. Payment processing is not connected yet.</p>
            <div style={{ marginTop: 25 }}>
              <label>Recipient country</label>
              <select style={{ display: "block", width: "100%", padding: 13, marginTop: 8 }}>
                <option>Nigeria</option>
                <option>United Kingdom</option>
                <option>United States</option>
                <option>Ghana</option>
                <option>Canada</option>
              </select>
            </div>
            <div style={{ marginTop: 20 }}>
              <label>Amount to send</label>
              <input type="number" placeholder="Enter amount" style={{ display: "block", width: "100%", padding: 13, marginTop: 8 }} />
            </div>
            <button className="primary-button" style={{ marginTop: 25 }}>
              Continue transfer
            </button>
          </section>
        )}

        {active === "Wallets" && (
          <section className="cards">
            {currencies.map((wallet) => (
              <div className="card" key={wallet.code}>
                <h3>{wallet.name}</h3>
                <strong>{wallet.symbol}{wallet.balance}</strong>
                <div className="currency">{wallet.code} · Demo balance</div>
              </div>
            ))}
          </section>
        )}

        {active === "Transactions" && (
          <section className="card">
            <h2>Transaction history</h2>
            <p className="muted">Sample records for interface demonstration.</p>
            <div className="transaction">
              <span><ArrowUpRight size={17} /> Transfer sent</span>
              <strong>-$250.00</strong>
            </div>
            <div className="transaction">
              <span><ArrowDownLeft size={17} /> Money received</span>
              <strong className="positive">+$500.00</strong>
            </div>
            <div className="transaction">
              <span><CreditCard size={17} /> Wallet deposit</span>
              <strong className="positive">+$1,000.00</strong>
            </div>
          </section>
        )}

        {active === "Profile" && (
          <section className="card">
            <h2>Your Remit account</h2>
            <p className="muted">Customer profile and verification will be connected to the backend.</p>
            <div style={{ marginTop: 25 }}>Account status: Demo</div>
            <div style={{ marginTop: 15 }}>Identity verification: Not connected</div>
            <div style={{ marginTop: 15 }}>Security: Backend integration pending</div>
          </section>
        )}
      </main>
    </div>
  );
}
