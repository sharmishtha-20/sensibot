import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { Brain, ArrowLeft, Lightbulb, Heart, AlertTriangle, CheckCircle, BarChart2 } from 'lucide-react';
import { RadarChart, PolarGrid, PolarAngleAxis, Radar, ResponsiveContainer, PieChart, Pie, Cell, Tooltip } from 'recharts';
import { assessmentAPI } from '../utils/api';

const RISK_CONFIG = {
  Low: {
    color: 'text-emerald-600',
    bg: 'bg-emerald-50',
    border: 'border-emerald-200',
    icon: CheckCircle,
    gradient: 'from-emerald-400 to-teal-500',
    emoji: '🌱'
  },
  Moderate: {
    color: 'text-amber-600',
    bg: 'bg-amber-50',
    border: 'border-amber-200',
    icon: AlertTriangle,
    gradient: 'from-amber-400 to-orange-400',
    emoji: '🌤️'
  },
  High: {
    color: 'text-red-600',
    bg: 'bg-red-50',
    border: 'border-red-200',
    icon: AlertTriangle,
    gradient: 'from-red-400 to-rose-500',
    emoji: '⛈️'
  }
};

const EMOTION_COLORS = {
  joy: '#10b981', sadness: '#3b82f6', anger: '#ef4444',
  fear: '#8b5cf6', disgust: '#f59e0b', surprise: '#ec4899', neutral: '#94a3b8'
};

export default function ResultPage() {
  const { assessmentId } = useParams();
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError]   = useState('');

  useEffect(() => {
    assessmentAPI.getResult(assessmentId)
      .then(r => setResult(r.data))
      .catch(() => setError('Could not load your results. Please try again.'))
      .finally(() => setLoading(false));
  }, [assessmentId]);

  if (loading) return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-teal-50 via-white to-emerald-50">
      <div className="text-center">
        <div className="w-12 h-12 border-4 border-teal-200 border-t-teal-600 rounded-full animate-spin mx-auto mb-4" />
        <p className="text-slate-400 text-sm">Loading your results...</p>
      </div>
    </div>
  );

  if (error) return (
    <div className="min-h-screen flex items-center justify-center">
      <div className="text-center text-red-500">{error}</div>
    </div>
  );

  const cfg = RISK_CONFIG[result.risk_level] || RISK_CONFIG.Low;
  const RiskIcon = cfg.icon;

  // Emotion chart data
  const emotionData = Object.entries(result.emotion_distribution || {}).map(([name, value]) => ({ name, value }));

  // Component scores radar
  const radarData = [
    { dimension: 'Sentiment', score: result.component_scores?.sentiment || 0 },
    { dimension: 'Keywords',  score: result.component_scores?.keyword   || 0 },
    { dimension: 'Emotion',   score: result.component_scores?.emotion   || 0 },
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-teal-50 via-white to-emerald-50">
      <header className="bg-white/90 backdrop-blur border-b border-slate-100">
        <div className="max-w-3xl mx-auto px-6 py-4 flex items-center gap-3">
          <Link to="/dashboard" className="text-slate-400 hover:text-slate-600">
            <ArrowLeft size={20} />
          </Link>
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-teal-600 rounded-lg flex items-center justify-center">
              <Brain size={16} className="text-white" />
            </div>
            <span className="font-display font-semibold text-teal-800">Assessment Results</span>
          </div>
        </div>
      </header>

      <main className="max-w-3xl mx-auto px-6 py-10 space-y-6 animate-fade-in">
        {/* Risk level card */}
        <div className={`rounded-2xl p-8 border ${cfg.bg} ${cfg.border}`}>
          <div className="flex items-start justify-between">
            <div>
              <p className="text-sm font-medium text-slate-500 mb-1">Your Risk Level</p>
              <div className={`flex items-center gap-2 text-4xl font-display font-semibold ${cfg.color}`}>
                {cfg.emoji} {result.risk_level}
              </div>
              <p className="text-slate-500 text-sm mt-3 max-w-md leading-relaxed">
                {result.risk_description}
              </p>
            </div>
            {/* Score circle */}
            <div className="flex-shrink-0 text-center">
              <div className={`w-20 h-20 rounded-full bg-gradient-to-br ${cfg.gradient} flex items-center justify-center shadow-lg`}>
                <span className="text-white font-display text-2xl font-bold">
                  {result.risk_score?.toFixed(0)}
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-1">out of 100</p>
            </div>
          </div>
        </div>

        {/* Charts row */}
        <div className="grid md:grid-cols-2 gap-6">
          {/* Risk breakdown radar */}
          <div className="glass-card rounded-2xl p-5">
            <h3 className="font-display font-semibold text-slate-700 mb-4 flex items-center gap-2">
              <BarChart2 size={16} className="text-teal-500" /> Risk Breakdown
            </h3>
            <ResponsiveContainer width="100%" height={180}>
              <RadarChart data={radarData}>
                <PolarGrid stroke="#e2e8f0" />
                <PolarAngleAxis dataKey="dimension" tick={{ fontSize: 11, fill: '#94a3b8' }} />
                <Radar name="Score" dataKey="score" stroke="#14b8a6" fill="#14b8a6" fillOpacity={0.2} strokeWidth={2} />
              </RadarChart>
            </ResponsiveContainer>
          </div>

          {/* Emotion pie chart */}
          {emotionData.length > 0 && (
            <div className="glass-card rounded-2xl p-5">
              <h3 className="font-display font-semibold text-slate-700 mb-4 flex items-center gap-2">
                <Heart size={16} className="text-rose-400" /> Emotion Distribution
              </h3>
              <ResponsiveContainer width="100%" height={160}>
                <PieChart>
                  <Pie data={emotionData} cx="50%" cy="50%" innerRadius={45} outerRadius={70} dataKey="value" paddingAngle={3}>
                    {emotionData.map((entry) => (
                      <Cell key={entry.name} fill={EMOTION_COLORS[entry.name] || '#94a3b8'} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(v, n) => [v, n]} />
                </PieChart>
              </ResponsiveContainer>
              <div className="flex flex-wrap gap-2 mt-2">
                {emotionData.map(e => (
                  <span key={e.name} className="text-xs flex items-center gap-1">
                    <span className="w-2 h-2 rounded-full" style={{ background: EMOTION_COLORS[e.name] || '#94a3b8' }} />
                    {e.name} ({e.value})
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Suggestions */}
        <div className="glass-card rounded-2xl p-6">
          <h3 className="font-display font-semibold text-slate-700 mb-4 flex items-center gap-2">
            <Lightbulb size={16} className="text-amber-500" /> Personalized Suggestions
          </h3>
          <div className="space-y-2.5">
            {(result.suggestions || []).map((s, i) => (
              <div key={i} className="flex items-start gap-3 p-3 bg-slate-50 rounded-xl text-sm text-slate-600">
                <span className="mt-0.5 flex-shrink-0">{s.split(' ')[0]}</span>
                <span>{s.substring(s.indexOf(' ') + 1)}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Actions */}
        <div className="flex gap-3 justify-center">
          <Link to="/chat" className="btn-primary flex items-center gap-2">
            <Brain size={17} /> New Assessment
          </Link>
          <Link to="/dashboard" className="btn-ghost">Back to Dashboard</Link>
        </div>

        <p className="text-center text-xs text-slate-300 pb-4">
          This assessment is for informational purposes only and does not constitute medical advice.
          Please consult a mental health professional for clinical diagnosis.
        </p>
      </main>
    </div>
  );
}
