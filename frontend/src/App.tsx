import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useAuthStore } from '@/store/authStore';
import Layout from '@/components/Layout';
import Login from '@/pages/Login';
import Dashboard from '@/pages/Dashboard';

// Create a client
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
    },
  },
});

// Protected Route Component
function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { isAuthenticated } = useAuthStore();

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  return <Layout>{children}</Layout>;
}

// Placeholder Components
function ServersPage() {
  return (
    <div className="card">
      <h1 className="text-2xl font-bold mb-4">Servers</h1>
      <p className="text-gray-600">Server management will be implemented here.</p>
      <p className="text-sm text-gray-500 mt-2">
        This page will allow you to manage target SSH and RDP servers.
      </p>
    </div>
  );
}

function SessionsPage() {
  return (
    <div className="card">
      <h1 className="text-2xl font-bold mb-4">Active Sessions</h1>
      <p className="text-gray-600">Session monitoring will be implemented here.</p>
      <p className="text-sm text-gray-500 mt-2">
        This page will show active SSH/RDP sessions and allow you to view recordings.
      </p>
    </div>
  );
}

function AuditPage() {
  return (
    <div className="card">
      <h1 className="text-2xl font-bold mb-4">Audit Logs</h1>
      <p className="text-gray-600">Audit log viewer will be implemented here.</p>
      <p className="text-sm text-gray-500 mt-2">
        This page will show all system activity and security events.
      </p>
    </div>
  );
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login />} />

          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <Dashboard />
              </ProtectedRoute>
            }
          />

          <Route
            path="/servers"
            element={
              <ProtectedRoute>
                <ServersPage />
              </ProtectedRoute>
            }
          />

          <Route
            path="/sessions"
            element={
              <ProtectedRoute>
                <SessionsPage />
              </ProtectedRoute>
            }
          />

          <Route
            path="/audit"
            element={
              <ProtectedRoute>
                <AuditPage />
              </ProtectedRoute>
            }
          />

          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  );
}
