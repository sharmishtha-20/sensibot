import { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Brain, MessageCircleHeart, History, LogOut, BarChart2, ChevronRight, Clock } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';
import { assessmentAPI } from '../utils/api';

function RiskBadge({ level }) {
  const cls = {
    Low: 'badge-low',
    Moderate: 'badge-moderate',
    High: 'badge-high'
  }[level] || 'badge-low';
  const dot = { Low: '🟢', Moderate: '🟡', High: '🔴' }[level] || '🟢';
  return <span className={cls}>{dot} {level}</span>;
}

export default function DashboardPage() {
  const { user, logout }  = useAuth();
  const navigate          = useNavigate();
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    assessmentAPI.getHistory()
      .then(r => setHistory(r.data.assessments || []))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const handleLogout = () => { logout(); navigate('/'); };

  return (
    <div className="min-h-screen bg-gradient-to-br from-teal-50 via-white to-emerald-50">
      {/* Header */}
      <header className="bg-white/80 backdrop-blur border-b border-slate-100 sticky top-0 z-10">
        <div className="max-w-5xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-teal-600 rounded-lg flex items-center justify-center">
              <Brain size={17} className="text-white" />
            </div>
            <span className="font-display font-semibold text-teal-800">Sensibot</span>
          </div>
          <div className="flex items-center gap-4">
            {user?.role === 'admin' && (
              <Link to="/admin" className="text-sm text-teal-600 hover:underline">Admin Panel</Link>
            )}
            <span className="text-sm text-slate-400">Hi, {user?.name} 👋</span>
            <button onClick={handleLogout} className="flex items-center gap-1.5 text-sm text-slate-400 hover:text-slate-600">
              <LogOut size={15} /> Logout
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-5xl mx-auto px-6 py-10">
        {/* Start new session CTA */}
        <div className="glass-card rounded-2xl p-8 mb-8 bg-gradient-to-r from-teal-500 to-emerald-500 border-0 text-white animate-fade-in">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-display font-semibold mb-2">Ready to check in? 🌱</h1>
              <p className="text-teal-100 text-sm max-w-sm">
                Take our 10-question AI assessment to understand your current mental wellbeing.
              </p>
            </div>
            <Link to="/chat"
              className="flex items-center gap-2 bg-white text-teal-700 font-semibold text-sm px-5 py-3 rounded-xl hover:bg-teal-50 transition-all shadow-md whitespace-nowrap">
              <MessageCircleHeart size={18} /> Start Assessment
            </Link>
          </div>
        </div>

        {/* Stats row */}
        <div className="grid grid-cols-3 gap-4 mb-8">
          {[
            { label: 'Total Sessions',   value: history.length, icon: History },
            { label: 'Last Risk Level',  value: history[0]?.risk_level || '—', icon: BarChart2 },
            { label: 'Last Assessment',  value: history[0] ? new Date(history[0].created_at).toLocaleDateString() : '—', icon: Clock },
          ].map(({ label, value, icon: Icon }) => (
            <div key={label} className="glass-card rounded-xl p-5 animate-slide-up">
              <Icon size={18} className="text-teal-500 mb-2" />
              <div className="text-2xl font-display font-semibold text-slate-800">{value}</div>
              <div className="text-xs text-slate-400 mt-0.5">{label}</div>
            </div>
          ))}
        </div>

        {/* History */}
        <div className="glass-card rounded-2xl p-6 animate-slide-up">
          <h2 className="font-display font-semibold text-slate-800 mb-4">Assessment History</h2>
          {loading ? (
            <div className="text-center py-10 text-slate-400 text-sm">Loading...</div>
          ) : history.length === 0 ? (
            <div className="text-center py-10 text-slate-400">
              <MessageCircleHeart size={36} className="mx-auto mb-3 opacity-30" />
              <p className="text-sm">No assessments yet. Start your first one above!</p>
            </div>
          ) : (
            <div className="divide-y divide-slate-100">
              {history.map((item) => (
                <Link key={item.id} to={`/result/${item.id}`}
                  className="flex items-center justify-between py-3.5 hover:bg-slate-50 -mx-2 px-2 rounded-lg transition-colors">
                  <div className="flex items-center gap-3">
                    <div className="w-9 h-9 bg-teal-50 rounded-lg flex items-center justify-center">
                      <Brain size={16} className="text-teal-600" />
                    </div>
                    <div>
                      <div className="text-sm font-medium text-slate-700">
                        Assessment — {new Date(item.created_at).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })}
                      </div>
                      <div className="text-xs text-slate-400">Score: {item.risk_score?.toFixed(0)}/100</div>
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    <RiskBadge level={item.risk_level} />
                    <ChevronRight size={16} className="text-slate-300" />
                  </div>
                </Link>
              ))}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
