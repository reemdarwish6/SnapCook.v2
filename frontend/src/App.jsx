import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom"
import { Toaster } from "react-hot-toast"
import { AuthProvider, useAuth } from "./context/AuthContext"
import Login from "./pages/Login"
import Register from "./pages/Register"
import Layout from "./components/Layout"
import Dashboard from "./pages/Dashboard"
import Inventory from "./pages/Inventory"
import Recipes from "./pages/Recipes"
import Insights from "./pages/Insights"
import Assistant from "./pages/Assistant"

function PrivateRoute({ children }) {
  const { user, loading } = useAuth()
  if (loading) return <div style={{padding:40}}>Loading...</div>
  return user ? children : <Navigate to="/login" replace />
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Toaster position="top-right" />
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/" element={<PrivateRoute><Layout /></PrivateRoute>}>
            <Route index element={<Dashboard />} />
            <Route path="inventory" element={<Inventory />} />
            <Route path="recipes" element={<Recipes />} />
            <Route path="insights" element={<Insights />} />
            <Route path="assistant" element={<Assistant />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}
