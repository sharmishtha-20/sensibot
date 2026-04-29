import { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { Brain, ArrowLeft, Loader2 } from 'lucide-react';
import { Link } from 'react-router-dom';
import { chatAPI, assessmentAPI } from '../utils/api';

const TOTAL_QUESTIONS = 10;

function TypingIndicator() {
  return (
    <div className="flex items-end gap-2 animate-fade-in">
      <div className="w-8 h-8 bg-teal-100 rounded-full flex items-center justify-center flex-shrink-0">
        <Brain size={15} className="text-teal-600" />
      </div>
      <div className="bubble-bot flex items-center gap-1.5 py-3.5 px-4">
        <div className="typing-dot"></div>
        <div className="typing-dot"></div>
        <div className="typing-dot"></div>
      </div>
    </div>
  );
}

export default function ChatPage() {
  const [messages, setMessages]       = useState([]);
  const [options, setOptions]         = useState([]);
  const [sessionId, setSessionId]     = useState(null);
  const [questionIndex, setQIdx]      = useState(0);
  const [isTyping, setIsTyping]       = useState(false);
  const [isComplete, setIsComplete]   = useState(false);
  const [analyzing, setAnalyzing]     = useState(false);
  const [selected, setSelected]       = useState(null);
  const bottomRef = useRef(null);
  const navigate  = useNavigate();

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isTyping, options]);

  useEffect(() => {
    loadFirstQuestion();
  }, []);

  const loadFirstQuestion = async () => {
    setIsTyping(true);
    try {
      await new Promise(r => setTimeout(r, 800));
      const res = await chatAPI.startChat();
      setMessages([{ role: 'bot', content: res.data.message }]);
      setOptions(res.data.options || []);
    } catch {
      setMessages([{ role: 'bot', content: 'Hello! Having trouble connecting. Please refresh.' }]);
    } finally {
      setIsTyping(false);
    }
  };

  const sendMessage = async (text) => {
    if (!text || isTyping) return;

    // Show selected answer as user bubble
    setMessages(prev => [...prev, { role: 'user', content: text }]);
    setOptions([]);   // hide options after selection
    setSelected(text);
    setIsTyping(true);

    try {
      await new Promise(r => setTimeout(r, 700 + Math.random() * 500));

      const res = await chatAPI.sendMessage({
        session_id: sessionId,
        message: text,
        question_index: questionIndex
      });

      const data = res.data;
      if (!sessionId) setSessionId(data.session_id);
      setQIdx(data.question_index);
      setSelected(null);

      setMessages(prev => [...prev, { role: 'bot', content: data.bot_message }]);

      if (data.is_complete) {
        setIsComplete(true);
        setOptions([]);
      } else {
        setOptions(data.options || []);
      }
    } catch {
      setMessages(prev => [...prev, {
        role: 'bot',
        content: 'I had trouble processing that. Please try again.'
      }]);
      setOptions([]);
    } finally {
      setIsTyping(false);
    }
  };

  const handleAnalyze = async () => {
    setAnalyzing(true);
    try {
      const res = await assessmentAPI.analyze(sessionId);
      navigate(`/result/${res.data.assessment_id}`);
    } catch {
      alert('Analysis failed. Please try again.');
      setAnalyzing(false);
    }
  };

  const progress = Math.min((questionIndex / TOTAL_QUESTIONS) * 100, 100);

  return (
    <div className="min-h-screen bg-gradient-to-br from-teal-50 via-white to-emerald-50 flex flex-col">
      {/* Header */}
      <header className="bg-white/90 backdrop-blur border-b border-slate-100 sticky top-0 z-10">
        <div className="max-w-2xl mx-auto px-4 py-4 flex items-center gap-3">
          <Link to="/dashboard" className="text-slate-400 hover:text-slate-600">
            <ArrowLeft size={20} />
          </Link>
          <div className="w-9 h-9 bg-teal-100 rounded-full flex items-center justify-center">
            <Brain size={18} className="text-teal-600" />
          </div>
          <div className="flex-1">
            <div className="flex items-center justify-between">
              <div>
                <p className="font-medium text-slate-700 text-sm">Sensibot</p>
                <p className="text-xs text-emerald-500 font-medium">● Online & Ready</p>
              </div>
              <span className="text-xs text-slate-400">
                {Math.min(questionIndex, TOTAL_QUESTIONS)}/{TOTAL_QUESTIONS} questions
              </span>
            </div>
            <div className="mt-2 h-1 bg-slate-100 rounded-full overflow-hidden">
              <div
                className="h-full bg-gradient-to-r from-teal-400 to-emerald-400 rounded-full transition-all duration-500"
                style={{ width: `${progress}%` }}
              />
            </div>
          </div>
        </div>
      </header>

      {/* Messages */}
      <main className="flex-1 max-w-2xl mx-auto w-full px-4 py-6 space-y-4 overflow-y-auto">
        {messages.map((msg, i) => (
          <div key={i}
            className={`flex items-end gap-2 animate-slide-up 
              ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}>
            {msg.role === 'bot' && (
              <div className="w-8 h-8 bg-teal-100 rounded-full flex items-center justify-center flex-shrink-0">
                <Brain size={15} className="text-teal-600" />
              </div>
            )}
            <div className={msg.role === 'bot' ? 'bubble-bot' : 'bubble-user'}>
              <p className="text-sm leading-relaxed whitespace-pre-line">
                {msg.content}
              </p>
            </div>
          </div>
        ))}

        {isTyping && <TypingIndicator />}

        {/* MCQ Options */}
        {!isTyping && options.length > 0 && (
          <div className="flex flex-col gap-2 animate-slide-up pl-10">
            {options.map((opt, i) => (
              <button
                key={i}
                onClick={() => sendMessage(opt)}
                className="text-left text-sm px-4 py-3 rounded-xl border-2 border-teal-200
                  bg-white hover:bg-teal-50 hover:border-teal-400 text-slate-700
                  transition-all duration-150 active:scale-95 shadow-sm hover:shadow-md"
              >
                {opt}
              </button>
            ))}
          </div>
        )}

        {/* Completion CTA */}
        {isComplete && !isTyping && (
          <div className="flex justify-center animate-slide-up pt-2">
            <button
              onClick={handleAnalyze}
              disabled={analyzing}
              className="btn-primary flex items-center gap-2 shadow-lg"
            >
              {analyzing ? (
                <><Loader2 size={17} className="animate-spin" /> Analyzing your responses...</>
              ) : (
                <><Brain size={17} /> View My Results</>
              )}
            </button>
          </div>
        )}

        <div ref={bottomRef} />
      </main>

      {/* Footer note — no text input needed for MCQ */}
      {!isComplete && (
        <div className="bg-white/90 backdrop-blur border-t border-slate-100 px-4 py-3">
          <p className="text-center text-xs text-slate-400">
            👆 Select an option above to answer • Your responses are private and encrypted
          </p>
        </div>
      )}
    </div>
  );
}