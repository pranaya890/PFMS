import { NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { initials } from "../utils/format";

const navItems = [
  { to: "/", label: "Dashboard", end: true },
  { to: "/assets", label: "Assets" },
  { to: "/loans", label: "Loans" },
  { to: "/categories", label: "Categories" },
  { to: "/income", label: "Income" },
  { to: "/expenses", label: "Expenses" },
  { to: "/transfers", label: "Transfers" },
  { to: "/reports", label: "Reports" },
  { to: "/analytics", label: "Analytics" },
  { to: "/verification", label: "Verification" },
  { to: "/audit", label: "Audit Log" },
  { to: "/profile", label: "Profile" },
];

export default function Layout() {
  const { user, logout } = useAuth();

  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-mark">₹</span>
          <span>PFMS</span>
        </div>
        <nav className="nav">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) =>
                `nav-link${isActive ? " active" : ""}`
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-footer">
          {user && (
            <div className="user-chip">
              <NavLink to="/profile" className="user-chip-link">
                <span className="avatar">{initials(user.username)}</span>
                <div className="user-meta">
                  <span className="user-name">{user.username}</span>
                  <span className="user-edit">View / edit profile</span>
                </div>
              </NavLink>
              <button className="link-button" onClick={logout}>
                Sign out
              </button>
            </div>
          )}
        </div>
      </aside>
      <main className="main">
        <div className="content">
          <Outlet />
        </div>
      </main>
    </div>
  );
}