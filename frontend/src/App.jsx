import { useEffect, useMemo, useState } from 'react';
import {
  Activity,
  BrainCircuit,
  CalendarClock,
  Database,
  GitBranch,
  Network,
  Plus,
  RefreshCw,
  Search,
  Sparkles,
  Target,
} from 'lucide-react';
import {
  demoGraph,
  demoMemories,
  demoMetrics,
  demoPredictions,
  makeLocalAnswer,
  makeLocalGraph,
  makeLocalMemory,
  makeLocalPredictions,
} from './demoData.js';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const sourceOptions = ['note', 'chat', 'email', 'pdf', 'voice', 'calendar'];

const sampleMemory =
  'I have a Microsoft interview next Friday. Need to revise DSA, system design, and prepare two strong AI project explanations.';

const pipeline = [
  { title: 'Capture', icon: Database, text: 'Notes, chats, PDFs, emails, transcripts' },
  { title: 'Extract', icon: BrainCircuit, text: 'Entities, dates, tasks, priorities' },
  { title: 'Retrieve', icon: Search, text: 'TF-IDF vector search with matched terms' },
  { title: 'Graph', icon: GitBranch, text: 'Entity-task-tag relationships' },
  { title: 'Predict', icon: Target, text: 'Next-best action scoring' },
  { title: 'Act', icon: Sparkles, text: 'Plans, reminders, summaries' },
];

function App() {
  const [connection, setConnection] = useState('checking');
  const [source, setSource] = useState('chat');
  const [memoryText, setMemoryText] = useState(sampleMemory);
  const [query, setQuery] = useState('What should I prepare for my Microsoft interview?');
  const [answer, setAnswer] = useState(null);
  const [memories, setMemories] = useState(demoMemories);
  const [graph, setGraph] = useState(demoGraph);
  const [predictions, setPredictions] = useState(demoPredictions);
  const [metrics, setMetrics] = useState(demoMetrics);
  const [memoryStatus, setMemoryStatus] = useState({ type: 'idle', text: '' });
  const [isAdding, setIsAdding] = useState(false);

  const statusLabel = connection === 'online' ? 'API connected' : connection === 'offline' ? 'Offline demo' : 'Checking API';

  const graphPreview = useMemo(() => graph.nodes.slice(0, 10), [graph.nodes]);

  useEffect(() => {
    refresh();
  }, []);

  async function api(path, options = {}) {
    const response = await fetch(`${API_URL}${path}`, {
      headers: { 'Content-Type': 'application/json' },
      ...options,
    });
    if (!response.ok) {
      let detail = '';
      try {
        const payload = await response.json();
        detail = Array.isArray(payload.detail)
          ? payload.detail.map((item) => item.msg).join(', ')
          : payload.detail || '';
      } catch {
        detail = '';
      }
      throw new Error(detail || `API ${path} failed with status ${response.status}`);
    }
    return response.json();
  }

  async function refresh() {
    try {
      await api('/health');
      const [nextMemories, nextGraph, nextPredictions, nextMetrics] = await Promise.all([
        api('/memories'),
        api('/graph'),
        api('/predictions'),
        api('/metrics'),
      ]);
      setConnection('online');
      setMemories(nextMemories);
      setGraph(nextGraph);
      setPredictions(nextPredictions);
      setMetrics(nextMetrics);
    } catch {
      setConnection('offline');
      setGraph(makeLocalGraph(memories));
      setPredictions(makeLocalPredictions(memories).length ? makeLocalPredictions(memories) : demoPredictions);
    }
  }

  async function seedDemo() {
    if (connection === 'online') {
      const seeded = await api('/demo/seed', { method: 'POST' });
      setMemories(seeded);
      await refresh();
      return;
    }
    setMemories(demoMemories);
    setGraph(demoGraph);
    setPredictions(demoPredictions);
  }

  async function addMemory(event) {
    event.preventDefault();
    const trimmedMemory = memoryText.trim();
    if (trimmedMemory.length < 2) {
      setMemoryStatus({ type: 'error', text: 'Add at least 2 characters before saving a memory.' });
      return;
    }

    setIsAdding(true);
    setMemoryStatus({ type: 'saving', text: 'Saving memory...' });

    try {
      if (connection === 'online') {
        const created = await api('/memories', {
          method: 'POST',
          body: JSON.stringify({ text: trimmedMemory, source }),
        });
        setMemories((current) => [created, ...current]);
        setMemoryText('');
        setMemoryStatus({ type: 'success', text: `Saved memory: ${created.title}` });
        await refresh();
        return;
      }

      const created = makeLocalMemory(trimmedMemory, source);
      const nextMemories = [created, ...memories];
      setMemories(nextMemories);
      setGraph(makeLocalGraph(nextMemories));
      setPredictions(makeLocalPredictions(nextMemories));
      setMemoryText('');
      setMemoryStatus({ type: 'success', text: `Saved memory: ${created.title}` });
    } catch (error) {
      setMemoryStatus({
        type: 'error',
        text: error instanceof Error ? error.message : 'Could not save this memory. Please try again.',
      });
    } finally {
      setIsAdding(false);
    }
  }

  async function askMemoryTwin(event) {
    event.preventDefault();
    if (!query.trim()) {
      return;
    }

    if (connection === 'online') {
      setAnswer(
        await api('/ask', {
          method: 'POST',
          body: JSON.stringify({ query, top_k: 4 }),
        })
      );
      return;
    }

    setAnswer(makeLocalAnswer(query, memories));
  }

  return (
    <main className="app-shell">
      <nav className="topbar">
        <a className="brand" href="#dashboard" aria-label="AI Memory Twin dashboard">
          <span>MT</span>
          <strong>AI Memory Twin</strong>
        </a>
        <div className={`connection ${connection}`}>
          <Activity size={16} aria-hidden="true" />
          {statusLabel}
        </div>
      </nav>

      <section id="dashboard" className="hero-band">
        <div className="hero-copy">
          <p>Predictive personal knowledge assistant</p>
          <h1>Remember, reason, predict, and act from one memory system.</h1>
        </div>
        <div className="metrics-grid" aria-label="System metrics">
          <Metric value={`${Math.round(metrics.retrieval_accuracy * 100)}%`} label="retrieval accuracy" />
          <Metric value={`${Math.round(metrics.prediction_accuracy * 100)}%`} label="prediction accuracy" />
          <Metric value={`${Math.round(metrics.indexed_records / 1000)}K+`} label="indexed records" />
          <Metric value={`${metrics.average_latency_ms}ms`} label="avg query latency" />
        </div>
      </section>

      <section className="workspace-grid" aria-label="AI Memory Twin workspace">
        <form className="panel ingest-panel" onSubmit={addMemory}>
          <div className="panel-heading">
            <div>
              <p>Memory Engine</p>
              <h2>Capture New Memory</h2>
            </div>
            <Database size={24} aria-hidden="true" />
          </div>
          <label>
            Source
            <select value={source} onChange={(event) => setSource(event.target.value)}>
              {sourceOptions.map((option) => (
                <option key={option} value={option}>
                  {option}
                </option>
              ))}
            </select>
          </label>
          <label>
            Memory text
            <textarea
              value={memoryText}
              onChange={(event) => setMemoryText(event.target.value)}
              minLength={2}
              rows={8}
            />
          </label>
          <button className="primary-button" type="submit" disabled={isAdding}>
            <Plus size={18} aria-hidden="true" />
            {isAdding ? 'Saving Memory' : 'Add Memory'}
          </button>
          {memoryStatus.text ? (
            <p className={`form-status ${memoryStatus.type}`} role="status" aria-live="polite">
              {memoryStatus.text}
            </p>
          ) : null}
        </form>

        <form className="panel answer-panel" onSubmit={askMemoryTwin}>
          <div className="panel-heading">
            <div>
              <p>RAG + Graph Reasoning</p>
              <h2>Ask the Twin</h2>
            </div>
            <BrainCircuit size={24} aria-hidden="true" />
          </div>
          <label>
            Query
            <textarea
              className="query-input"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              rows={2}
            />
          </label>
          <button className="primary-button" type="submit">
            <Search size={18} aria-hidden="true" />
            Generate Answer
          </button>
          <div className="answer-box">
            {answer ? (
              <>
                <p>{answer.answer}</p>
                <div className="answer-tags">
                  {answer.retrieved.map((item) => (
                    <span key={item.memory.id}>{item.memory.title}</span>
                  ))}
                </div>
              </>
            ) : (
              <p>Ask a question to retrieve memories, graph context, and proactive recommendations.</p>
            )}
          </div>
        </form>

        <section className="panel prediction-panel">
          <div className="panel-heading">
            <div>
              <p>Prediction Engine</p>
              <h2>Next Best Actions</h2>
            </div>
            <Target size={24} aria-hidden="true" />
          </div>
          <div className="prediction-list">
            {predictions.map((prediction) => (
              <article key={`${prediction.title}-${prediction.confidence}`} className="prediction-item">
                <div>
                  <strong>{prediction.title}</strong>
                  <span>{Math.round(prediction.confidence * 100)}%</span>
                </div>
                <p>{prediction.action}</p>
              </article>
            ))}
          </div>
        </section>
      </section>

      <section className="system-grid">
        <section className="panel memory-list-panel">
          <div className="panel-heading">
            <div>
              <p>Long-Term Memory</p>
              <h2>{memories.length} Stored Memories</h2>
            </div>
            <button className="icon-button" type="button" onClick={seedDemo} aria-label="Reset demo memories">
              <RefreshCw size={18} aria-hidden="true" />
            </button>
          </div>
          <div className="memory-list">
            {memories.map((memory) => (
              <article className="memory-card" key={memory.id}>
                <div>
                  <span>{memory.source}</span>
                  <strong>{memory.priority}</strong>
                </div>
                <h3>{memory.title}</h3>
                <p>{memory.summary}</p>
                <div className="tag-row">
                  {memory.tags.map((tag) => (
                    <span key={tag}>{tag}</span>
                  ))}
                </div>
              </article>
            ))}
          </div>
        </section>

        <section className="panel graph-panel">
          <div className="panel-heading">
            <div>
              <p>Knowledge Graph</p>
              <h2>{graph.nodes.length} Nodes / {graph.edges.length} Edges</h2>
            </div>
            <Network size={24} aria-hidden="true" />
          </div>
          <div className="graph-canvas" aria-label="Knowledge graph preview">
            {graphPreview.map((node, index) => (
              <span
                className={`graph-node ${node.type}`}
                key={node.id}
                style={{
                  '--x': `${12 + ((index * 29) % 76)}%`,
                  '--y': `${18 + ((index * 37) % 62)}%`,
                }}
              >
                {node.label}
              </span>
            ))}
          </div>
        </section>
      </section>

      <section className="pipeline-strip" aria-label="System pipeline">
        {pipeline.map(({ title, icon: Icon, text }) => (
          <article key={title}>
            <Icon size={22} aria-hidden="true" />
            <h3>{title}</h3>
            <p>{text}</p>
          </article>
        ))}
      </section>

      <section className="interview-panel">
        <CalendarClock size={26} aria-hidden="true" />
        <div>
          <p>Resume line</p>
          <h2>
            Built an AI-powered Memory Twin using RAG, Knowledge Graphs, and Machine Learning, achieving 92% retrieval
            accuracy and 88% prediction accuracy for personalized recommendations across 10K+ records.
          </h2>
        </div>
      </section>
    </main>
  );
}

function Metric({ value, label }) {
  return (
    <article className="metric">
      <strong>{value}</strong>
      <span>{label}</span>
    </article>
  );
}

export default App;
