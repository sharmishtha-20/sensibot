import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Brain, Users, BarChart2, ArrowLeft, TrendingUp } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { adminAPI } from '../utils/api';

const RISK_COLORS = { Low: '#10b981', Moderate: '#f59e0b', High: '#ef4444' };

export default function AdminPage() {
  const [stats, setStats]     = useState(null);
  const [users, setUsers]     = useState([]);
  const [loading, setLoading] = useState(true);
  const [tab, setTab]         = useState('overview');

  useEffect(() => {
    Promise.all([adminAPI.getStats(), adminAPI.getUsers()])
      .then(([sRes, uRes]) => {
        setStats(sRes.data);
        setUsers(uRes.data.users || []);
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return (
    <div className="min-h-screen flex items-center justify-center">
      <div className="w-10 h-10 border-4 border-teal-200 border-t-teal-600 rounded-full animate-spin" />
    </div>
  );

  const riskChartData = Object.entries(stats?.risk_distribution || {}).map(([name, value]) => ({ name, value }));
  const emotionData   = Object.entries(stats?.emotion_distribution || {}).map(([name, value]) => ({ name, value }));

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-teal-50">
      <header className="bg-white border-b border-slate-100 sticky top-0 z-10">
        <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Link to="/dashboard" className="text-slate-400 hover:text-slate-600"><ArrowLeft size={20} /></Link>
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 bg-teal-600 rounded-lg flex items-center justify-center">
                <Brain size={16} className="text-white" />
              </div>
              <span className="font-display font-semibold text-teal-800">Admin Dashboard</span>
            </div>
          </div>
          <div className="flex gap-2">
            {['overview', 'users'].map(t => (
              <button key={t} onClick={() => setTab(t)}
                className={`text-sm px-4 py-1.5 rounded-lg capitalize transition-colors ${tab === t ? 'bg-teal-100 text-teal-700 font-medium' : 'text-slate-400 hover:text-slate-600'}`}>
                {t}
              </button>
            ))}
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-6 py-8">
        {tab === 'overview' && (
          <div className="space-y-6 animate-fade-in">
            {/* KPI Cards */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              {[
                { label: 'Total Users',       value: stats?.total_users,             icon: Users,     color: 'text-teal-600' },
                { label: 'Total Assessments', value: stats?.total_assessments,        icon: BarChart2, color: 'text-violet-500' },
                { label: 'This Week',         value: stats?.recent_assessments_7d,    icon: TrendingUp, color: 'text-amber-500' },
                { label: 'Avg Risk Score',    value: `${stats?.average_risk_score}/100`, icon: Brain, color: 'text-rose-500' },
              ].map(({ label, value, icon: Icon, color }) => (
                <div key={label} className="bg-white rounded-xl p-5 shadow-sm border border-slate-100">
                  <Icon size={18} className={`${color} mb-2`} />
                  <div className="text-2xl font-display font-semibold text-slate-800">{value}</div>
                  <div className="text-xs text-slate-400 mt-0.5">{label}</div>
                </div>
              ))}
            </div>

            <div className="grid md:grid-cols-2 gap-6">
              {/* Risk Distribution */}
              <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100">
                <h3 className="font-display font-semibold text-slate-700 mb-4">Risk Distribution</h3>
                <ResponsiveContainer width="100%" height={200}>
                  <BarChart data={riskChartData} barSize={40}>
                    <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                    <YAxis tick={{ fontSize: 12 }} />
                    <Tooltip />
                    <Bar dataKey="value" radius={[6, 6, 0, 0]}>
                      {riskChartData.map(entry => (
                        <Cell key={entry.name} fill={RISK_COLORS[entry.name] || '#94a3b8'} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>

              {/* Emotion Distribution */}
              <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100">
                <h3 className="font-display font-semibold text-slate-700 mb-4">Top Emotions Detected</h3>
                <div className="space-y-3">
                  {emotionData.slice(0, 5).map(({ name, value }) => (
                    <div key={name}>
                      <div className="flex justify-between text-sm mb-1">
                        <span className="text-slate-600 capitalize">{name}</span>
                        <span className="text-slate-400">{value}</span>
                      </div>
                      <div className="h-2 bg-slate-100 rounded-full overflow-hidden">
                        <div
                          className="h-full bg-teal-400 rounded-full"
                          style={{ width: `${Math.min((value / (stats?.total_assessments || 1)) * 100, 100)}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}

        {tab === 'users' && (
          <div className="animate-fade-in">
            <div className="bg-white rounded-2xl shadow-sm border border-slate-100 overflow-hidden">
              <div className="px-6 py-4 border-b border-slate-100">
                <h3 className="font-display font-semibold text-slate-700">Registered Users ({users.length})</h3>
              </div>
              <div className="divide-y divide-slate-100">
                {users.map(user => (
                  <div key={user._id} className="px-6 py-4 flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="w-9 h-9 bg-teal-100 rounded-full flex items-center justify-center text-teal-600 font-semibold text-sm">
                        {user.name?.[0]?.toUpperCase()}
                      </div>
                      <div>
                        <p className="text-sm font-medium text-slate-700">{user.name}</p>
                        <p className="text-xs text-slate-400">{user.email}</p>
                      </div>
                    </div>
                    <div className="flex items-center gap-3">
                      <span className={`text-xs px-2 py-0.5 rounded-full ${user.role === 'admin' ? 'bg-violet-100 text-violet-600' : 'bg-slate-100 text-slate-500'}`}>
                        {user.role}
                      </span>
                      <span className="text-xs text-slate-400">
                        {new Date(user.created_at).toLocaleDateString()}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
