import { Link } from 'react-router-dom';
import { Brain, Shield, BarChart2, MessageCircleHeart, ArrowRight, Star } from 'lucide-react';

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-teal-50 via-white to-emerald-50">
      {/* Navbar */}
      <nav className="max-w-6xl mx-auto px-6 py-5 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <div className="w-9 h-9 bg-teal-600 rounded-xl flex items-center justify-center">
            <Brain size={20} className="text-white" />
          </div>
          <span className="font-display text-xl font-semibold text-teal-800">Sensibot</span>
        </div>
        <div className="flex items-center gap-3">
          <Link to="/login"  className="btn-ghost text-sm py-2 px-4">Sign In</Link>
          <Link to="/signup" className="btn-primary text-sm py-2 px-4">Get Started</Link>
        </div>
      </nav>

      {/* Hero */}
      <section className="max-w-4xl mx-auto px-6 pt-20 pb-24 text-center animate-fade-in">
        <div className="inline-flex items-center gap-2 bg-teal-100 text-teal-700 text-xs font-medium px-3 py-1.5 rounded-full mb-6">
          <Star size={12} fill="currentColor" /> Guided Mental Wellness Check-in
        </div>
        <h1 className="text-5xl md:text-6xl font-display font-semibold text-slate-800 leading-tight mb-6">
          Your mind matters.<br />
          <span className="text-teal-600 italic">Let's talk about it.</span>
        </h1>
        <p className="text-lg text-slate-500 max-w-2xl mx-auto mb-10 font-light">
          Sensibot guides you through a compassionate check-in and uses your answers to show
          simple wellbeing indicators and supportive suggestions. It is not a diagnosis or a substitute for professional care.
        </p>
        <div className="flex items-center justify-center gap-4">
          <Link to="/signup" className="btn-primary flex items-center gap-2 text-base">
            Start Your Assessment <ArrowRight size={18} />
          </Link>
          <Link to="/login" className="btn-ghost text-base">Sign In</Link>
        </div>
      </section>

      {/* Features */}
      <section className="max-w-5xl mx-auto px-6 pb-24 grid md:grid-cols-3 gap-6">
        {[
          {
            icon: MessageCircleHeart,
            title: "Compassionate Chatbot",
            desc: "A guided 10-question check-in about mood, sleep, stress, support, and wellbeing.",
            color: "bg-teal-50 text-teal-600"
          },
          {
            icon: Brain,
            title: "Text & Emotion Signals",
            desc: "Lightweight text analysis looks for sentiment cues and selected keywords. These indicators are approximate and are not a clinical assessment.",
            color: "bg-violet-50 text-violet-600"
          },
          {
            icon: BarChart2,
            title: "Risk Assessment",
            desc: "A transparent scoring method combines your selected answers with text-based indicators to summarize possible areas of concern.",
            color: "bg-amber-50 text-amber-600"
          }
        ].map(({ icon: Icon, title, desc, color }) => (
          <div key={title} className="glass-card rounded-2xl p-6 animate-slide-up">
            <div className={`w-12 h-12 ${color} rounded-xl flex items-center justify-center mb-4`}>
              <Icon size={24} />
            </div>
            <h3 className="font-display font-semibold text-slate-800 mb-2">{title}</h3>
            <p className="text-sm text-slate-500 leading-relaxed">{desc}</p>
          </div>
        ))}
      </section>

      {/* Privacy note */}
      <section className="max-w-2xl mx-auto px-6 pb-20 text-center">
        <div className="flex items-center justify-center gap-2 text-slate-400 text-sm">
          <Shield size={15} />
          <span>Your responses are saved to your account to generate and display your assessment. Avoid entering identifying details.</span>
        </div>
      </section>
    </div>
  );
}
