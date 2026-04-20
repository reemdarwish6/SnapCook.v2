import { Outlet, NavLink } from "react-router-dom"
import { useAuth } from "../context/AuthContext"

const NAV = [
  { to: "/",          emoji: "🏠", label: "Home"    },
  { to: "/inventory", emoji: "📦", label: "Pantry"  },
  { to: "/recipes",   emoji: "🍽", label: "Recipes" },
  { to: "/insights",  emoji: "📊", label: "Insights"},
  { to: "/assistant", emoji: "🤖", label: "Ask AI"  },
]

export default function Layout() {
  const { user, logoutUser } = useAuth()
  return (
    <div className="app-shell">
      <header className="top-bar">
        <span className="logo">Snap<span>Cook</span></span>
        <div className="top-bar-right">
          <span className="username">{user && user.username}</span>
          <button onClick={logoutUser} className="btn-ghost">Sign out</button>
        </div>
      </header>
      <main className="page-content">
        <Outlet />
      </main>
      <nav className="bottom-nav" aria-label="Main navigation">
        {NAV.map(function(item) {
          return (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === "/"}
              className={function(p) { return "nav-item" + (p.isActive ? " nav-item--active" : "") }}
            >
              <div className="nav-icon-wrap">
                <span style={{fontSize:"20px"}}>{item.emoji}</span>
              </div>
              <span className="nav-label">{item.label}</span>
            </NavLink>
          )
        })}
      </nav>
    </div>
  )
}
