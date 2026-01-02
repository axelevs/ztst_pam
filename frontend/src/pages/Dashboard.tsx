import { useEffect, useState } from 'react';
import { useAuthStore } from '@/store/authStore';
import { api } from '@/api/client';
import { Server, Activity, Shield, Clock } from 'lucide-react';

interface Stats {
  totalServers: number;
  activeSessions: number;
  todaySessions: number;
}

export default function Dashboard() {
  const { user } = useAuthStore();
  const [stats, setStats] = useState<Stats>({
    totalServers: 0,
    activeSessions: 0,
    todaySessions: 0,
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadStats();
  }, []);

  const loadStats = async () => {
    try {
      // Placeholder - will be replaced with actual API calls
      setStats({
        totalServers: 12,
        activeSessions: 3,
        todaySessions: 47,
      });
    } catch (error) {
      console.error('Failed to load stats:', error);
    } finally {
      setLoading(false);
    }
  };

  const StatCard = ({ icon: Icon, title, value, color }: any) => (
    <div className="card">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm font-medium text-gray-600">{title}</p>
          <p className="text-3xl font-bold text-gray-900 mt-2">{value}</p>
        </div>
        <div className={`p-3 rounded-full ${color}`}>
          <Icon className="w-8 h-8 text-white" />
        </div>
      </div>
    </div>
  );

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">
          Welcome back, {user?.full_name || user?.username}!
        </h1>
        <p className="text-gray-600 mt-2">
          Here's an overview of your privileged access management system
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <StatCard
          icon={Server}
          title="Total Servers"
          value={stats.totalServers}
          color="bg-primary-500"
        />
        <StatCard
          icon={Activity}
          title="Active Sessions"
          value={stats.activeSessions}
          color="bg-green-500"
        />
        <StatCard
          icon={Clock}
          title="Today's Sessions"
          value={stats.todaySessions}
          color="bg-purple-500"
        />
      </div>

      {/* Quick Actions */}
      <div className="card">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Quick Actions</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <button className="btn btn-primary justify-center">
            <Server className="w-5 h-5 mr-2" />
            Connect to Server
          </button>
          <button className="btn btn-secondary justify-center">
            <Shield className="w-5 h-5 mr-2" />
            View Audit Logs
          </button>
        </div>
      </div>

      {/* Recent Activity */}
      <div className="card">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Recent Activity</h2>
        <div className="space-y-3">
          {loading ? (
            <p className="text-gray-500">Loading...</p>
          ) : (
            <div className="text-center py-8 text-gray-500">
              <Activity className="w-12 h-12 mx-auto mb-3 text-gray-400" />
              <p>No recent activity</p>
              <p className="text-sm mt-1">Connect to a server to see activity here</p>
            </div>
          )}
        </div>
      </div>

      {/* System Status */}
      <div className="card">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">System Status</h2>
        <div className="space-y-3">
          <StatusItem label="Backend API" status="healthy" />
          <StatusItem label="PostgreSQL" status="healthy" />
          <StatusItem label="Redis" status="healthy" />
          <StatusItem label="SSH Proxy" status="ready" />
          <StatusItem label="RDP Proxy" status="ready" />
        </div>
      </div>
    </div>
  );
}

function StatusItem({ label, status }: { label: string; status: string }) {
  const isHealthy = status === 'healthy' || status === 'ready';

  return (
    <div className="flex items-center justify-between py-2 border-b last:border-b-0">
      <span className="text-gray-700">{label}</span>
      <span
        className={`px-3 py-1 rounded-full text-sm font-medium ${
          isHealthy
            ? 'bg-green-100 text-green-800'
            : 'bg-red-100 text-red-800'
        }`}
      >
        {status}
      </span>
    </div>
  );
}
