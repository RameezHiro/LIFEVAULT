import { Navigate, Route, Routes } from 'react-router-dom'
import { AuthProvider } from './context/AuthContext'
import Layout from './components/Layout'
import PrivateRoute from './components/PrivateRoute'
import Landing from './pages/Landing'
import Login from './pages/Login'
import Register from './pages/Register'
import Dashboard from './pages/Dashboard'
import Khat from './pages/Khat'
import Switch from './pages/Switch'
import Access from './pages/Access'
import MlLab from './pages/MlLab'

export default function App() {
  return (
    <AuthProvider>
      <Layout>
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route
            path="/dashboard"
            element={
              <PrivateRoute>
                <Dashboard />
              </PrivateRoute>
            }
          />
          <Route
            path="/khat"
            element={
              <PrivateRoute>
                <Khat />
              </PrivateRoute>
            }
          />
          <Route
            path="/switch"
            element={
              <PrivateRoute>
                <Switch />
              </PrivateRoute>
            }
          />
          <Route
            path="/ml-lab"
            element={
              <PrivateRoute>
                <MlLab />
              </PrivateRoute>
            }
          />
          <Route path="/access/:token" element={<Access />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </Layout>
    </AuthProvider>
  )
}
