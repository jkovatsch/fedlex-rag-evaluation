import React, { useState, useRef, useEffect, useMemo } from 'react';
import DOMPurify from 'dompurify';

const API = 'http://localhost:8000';

const PURIFY_CFG = { ALLOWED_TAGS: ['b', 'i', 'sub', 'sup'], ALLOWED_ATTR: [] };
const safe = (html) => ({ __html: DOMPurify.sanitize(html || '', PURIFY_CFG) });

function App() {
  const [eli, setEli] = useState('');
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [showResults, setShowResults] = useState(false);
  const [searching, setSearching] = useState(false);
  const searchRef = useRef(null);
  const [activeTab, setActiveTab] = useState('agent');
  const [infoSubTab, setInfoSubTab] = useState('overview');
  const [loading, setLoading] = useState(false);
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const [sidebarMode, setSidebarMode] = useState('terminal'); // 'terminal' | 'document'
  const [chatListOpen, setChatListOpen] = useState(false);
  const [editingChatId, setEditingChatId] = useState(null);
  const [editingChatTitle, setEditingChatTitle] = useState('');
  const [sidebarWidth, setSidebarWidth] = useState(() => {
    try { return parseInt(localStorage.getItem('ansv_sidebar_w')) || 450; } catch { return 450; }
  });
  const sidebarDrag = useRef(null);
  const [docData, setDocData] = useState(null);
  const [docLoading, setDocLoading] = useState(false);
  const [articlePreview, setArticlePreview] = useState(null);
  const [articleLoading, setArticleLoading] = useState(false);
  const [articleError, setArticleError] = useState(null);
  const [treeData, setTreeData] = useState(null);
  const [treeLoading, setTreeLoading] = useState(false);
  const [lawTitle, setLawTitle] = useState('');
  const INITIAL_TERMINAL = [
    '> ansV Stateless Tool API bereit...',
    '> JOLux-Tools: SPARQL → Metadaten, Historie',
    '> AKN-Tools: XML → Dokumentenstruktur, Volltext',
    '> Suche ein Gesetz mit Name, Abkürzung oder SR-Nr...',
  ];
  const [terminalOutput, setTerminalOutput] = useState(() => {
    try {
      const s = localStorage.getItem('ansv_terminal');
      if (!s) return INITIAL_TERMINAL;
      const parsed = JSON.parse(s);
      if (!Array.isArray(parsed)) return INITIAL_TERMINAL;
      // Limit on load to prevent memory issues
      return parsed.length > 500 ? parsed.slice(-500) : parsed;
    } catch { return INITIAL_TERMINAL; }
  });
  const terminalEndRef = useRef(null);

  // Agent chat state — multi-chat
  const DEFAULT_MSG = { role: 'system', text: 'Willkommen beim juristischen Agenten. Stelle eine Rechtsfrage zum Schweizer Bundesrecht — ich durchlaufe automatisch alle Analyse-Phasen und liefere einen juristischen Syllogismus.' };
  const mkChat = () => ({ id: Date.now().toString(), title: 'Neuer Chat', messages: [DEFAULT_MSG], createdAt: Date.now() });
  const [agentFrage, setAgentFrage] = useState('');
  const [agentLoading, setAgentLoading] = useState(false);
  const agentAbortRef = useRef(null);
  const [chats, setChats] = useState(() => {
    try {
      const s = localStorage.getItem('ansv_chats');
      if (s) {
        const parsed = JSON.parse(s);
        if (Array.isArray(parsed) && parsed.length > 0) return parsed;
      }
      // Migrate from old single-chat format
      const old = localStorage.getItem('ansv_chat');
      if (old) {
        const msgs = JSON.parse(old);
        if (Array.isArray(msgs) && msgs.length > 0) {
          localStorage.removeItem('ansv_chat');
          const firstQ = msgs.find(m => m.role === 'user');
          const title = firstQ ? (firstQ.text.length > 50 ? firstQ.text.slice(0, 50) + '…' : firstQ.text) : 'Chat';
          return [{ id: '1', title, messages: msgs, createdAt: Date.now() }];
        }
      }
      return [mkChat()];
    } catch { return [mkChat()]; }
  });
  const [currentChatId, setCurrentChatId] = useState(() => {
    try {
      const s = localStorage.getItem('ansv_chats');
      if (s) {
        const parsed = JSON.parse(s);
        if (Array.isArray(parsed) && parsed.length > 0) return parsed[0].id;
      }
    } catch {}
    return null;
  });
  const currentChat = chats.find(c => c.id === currentChatId) || chats[0];
  const chatMessages = currentChat?.messages || [DEFAULT_MSG];
  const setChatMessages = (updater) => {
    setChats(prev => prev.map(c => c.id !== (currentChatId || prev[0]?.id) ? c : {
      ...c, messages: typeof updater === 'function' ? updater(c.messages) : updater
    }));
  };
  const chatEndRef = useRef(null);

  useEffect(() => {
    terminalEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [terminalOutput]);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [chatMessages, agentLoading]);

  // Persist to localStorage
  useEffect(() => {
    try { localStorage.setItem('ansv_terminal', JSON.stringify(terminalOutput)); } catch {}
  }, [terminalOutput]);
  useEffect(() => {
    try { localStorage.setItem('ansv_chats', JSON.stringify(chats)); } catch {}
  }, [chats]);
  // Keep currentChatId in sync
  useEffect(() => {
    if (chats.length > 0 && !chats.find(c => c.id === currentChatId)) {
      setCurrentChatId(chats[0].id);
    }
  }, [chats, currentChatId]);

  // Close search dropdown on outside click
  useEffect(() => {
    const handler = (e) => {
      if (searchRef.current && !searchRef.current.contains(e.target)) setShowResults(false);
    };
    document.addEventListener('mousedown', handler);
    return () => document.removeEventListener('mousedown', handler);
  }, []);

  // Sidebar resize drag
  useEffect(() => {
    const onMove = (e) => {
      if (!sidebarDrag.current) return;
      const w = window.innerWidth - e.clientX;
      setSidebarWidth(Math.max(250, Math.min(800, w)));
    };
    const onUp = () => {
      if (sidebarDrag.current) {
        sidebarDrag.current = false;
        document.body.style.cursor = '';
        document.body.style.userSelect = '';
        try { localStorage.setItem('ansv_sidebar_w', String(Math.max(250, Math.min(800, sidebarWidth)))); } catch {}
      }
    };
    window.addEventListener('mousemove', onMove);
    window.addEventListener('mouseup', onUp);
    return () => { window.removeEventListener('mousemove', onMove); window.removeEventListener('mouseup', onUp); };
  }, [sidebarWidth]);

  const log = (msg) => setTerminalOutput((prev) => {
    const next = [...prev, `> ${msg}`];
    return next.length > 500 ? next.slice(-500) : next;
  });

  const call = async (path) => {
    setLoading(true);
    setError(null);
    setData(null);
    log(`GET ${path}`);
    try {
      const res = await fetch(`${API}${path}`);
      if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
      const json = await res.json();
      setData(json);
      log('OK');
      return json;
    } catch (e) {
      setError(e.message);
      log(`FEHLER: ${e.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = async () => {
    if (!searchQuery.trim()) return;
    setSearching(true);
    log(`Suche: "${searchQuery}"`);
    try {
      const res = await fetch(`${API}/api/jolux/search?q=${encodeURIComponent(searchQuery)}`);
      const json = await res.json();
      setSearchResults(json.results || []);
      setShowResults(true);
      log(`${json.total} Treffer`);
    } catch (e) {
      log(`Suchfehler: ${e.message}`);
    } finally {
      setSearching(false);
    }
  };

  const selectLaw = async (result) => {
    setEli(result.eli);
    setLawTitle(result.title || '');
    setSearchQuery(`${result.abbreviation || ''} ${result.title}`.trim());
    setShowResults(false);
    log(`Ausgewählt: ${result.eli}`);
    // Auto-load overview + relations tree
    const overview = await call(`/api/law/overview?eli=${encodeURIComponent(result.eli)}`);
    loadRelationsTree(result.eli);
    // Auto-load document for sidebar
    if (overview?.xml_url) {
      loadDocument(result.eli, overview.xml_url);
    }
  };

  const loadRelationsTree = async (lawEli) => {
    setTreeLoading(true);
    log('Lade Beziehungsbaum...');
    try {
      const res = await fetch(`${API}/api/jolux/relations-tree?eli=${encodeURIComponent(lawEli)}`);
      if (!res.ok) throw new Error(`${res.status}`);
      const json = await res.json();
      setTreeData(json);
      log(`Baum: ${json.modified_by?.length || 0} Änderungen, ${json.cites?.length || 0} Verweise`);
    } catch (e) {
      log(`Baum-Fehler: ${e.message}`);
    } finally {
      setTreeLoading(false);
    }
  };

  const loadDocument = async (lawEli, xmlUrl) => {
    setDocLoading(true);
    log('Lade Dokument...');
    try {
      const res = await fetch(`${API}/api/akn/document?eli=${encodeURIComponent(lawEli)}&xml_url=${encodeURIComponent(xmlUrl)}`);
      if (!res.ok) throw new Error(`${res.status}`);
      const json = await res.json();
      setDocData(json);
      setSidebarMode('document');
      log('Dokument geladen');
    } catch (e) {
      log(`Dokument-Fehler: ${e.message}`);
    } finally {
      setDocLoading(false);
    }
  };

  const loadArticlePreview = async (quelleEli, eid) => {
    if (!quelleEli) return;
    setArticleLoading(true);
    setArticlePreview(null);
    setArticleError(null);
    setSidebarMode('document');

    // Normalize: strip article suffix and ensure full ELI URL
    let lawEli = quelleEli;
    let articleEid = eid || '';
    const artInEli = lawEli.match(/^(.+)\/(art_.+)$/);
    if (artInEli) {
      lawEli = artInEli[1];
      if (!articleEid) articleEid = artInEli[2];
    }
    // Ensure full URL (LLM sometimes returns short form like "eli/cc/2017/762")
    if (lawEli && !lawEli.startsWith('http')) {
      lawEli = `https://fedlex.data.admin.ch/${lawEli.replace(/^\/+/, '')}`;
    }
    // Strip paragraph/sub-element suffix: art_11_para_2 → art_11 (XML uses art_11/para_2)
    articleEid = articleEid.replace(/^(art_\d+[a-z]?)(?:_para_.*|_abs_.*|_list_.*|_item_.*)$/, '$1');
    const artLabel = articleEid.replace(/^art_(\d+)([a-z]?).*$/, (_, n, s) => `Art. ${n}${s}`);
    if (!articleEid) {
      log(`Kein Artikel-eId für ${lawEli}`);
      setArticleLoading(false);
      return;
    }

    log(`Lade ${artLabel}...`);
    try {
      const metaRes = await fetch(`${API}/api/jolux/metadata?eli=${encodeURIComponent(lawEli)}`);
      if (!metaRes.ok) throw new Error(`Gesetz nicht gefunden`);
      const meta = await metaRes.json();
      if (!meta.xml_url) throw new Error('Keine XML-URL gefunden');
      const artRes = await fetch(`${API}/api/akn/article?eli=${encodeURIComponent(lawEli)}&xml_url=${encodeURIComponent(meta.xml_url)}&eid=${encodeURIComponent(articleEid)}`);
      if (!artRes.ok) {
        const displayTitle = meta.abbreviation || (meta.sr_number ? `SR ${meta.sr_number}` : meta.title || lawEli);
        setArticleError({ artLabel, lawTitle: displayTitle, message: `${artLabel} existiert nicht in diesem Gesetz.` });
        log(`${artLabel} nicht gefunden`);
        return;
      }
      const article = await artRes.json();
      const displayTitle = meta.abbreviation || (meta.sr_number ? `SR ${meta.sr_number}` : meta.title || lawEli);
      setArticlePreview({ ...article, eli: lawEli, lawTitle: displayTitle });
      log(`${artLabel} geladen`);
    } catch (e) {
      setArticleError({ artLabel, lawTitle: '', message: e.message });
      log(`Fehler: ${e.message}`);
    } finally {
      setArticleLoading(false);
    }
  };

  const noEli = !eli;
  const handleOverview = () => { if (eli) call(`/api/law/overview?eli=${encodeURIComponent(eli)}`); };
  const handleMetadata = () => { if (eli) call(`/api/jolux/metadata?eli=${encodeURIComponent(eli)}`); };
  const handleImpacts = () => { if (eli) call(`/api/jolux/impacts?eli=${encodeURIComponent(eli)}`); };
  const handleCitations = () => { if (eli) call(`/api/jolux/citations?eli=${encodeURIComponent(eli)}`); };
  const handleSubdivisions = () => { if (eli) call(`/api/jolux/subdivisions?eli=${encodeURIComponent(eli)}`); };
  const handleExplore = () => { if (eli) call(`/api/jolux/explore?uri=${encodeURIComponent(eli)}`); };
  const handleConsultations = () => { if (eli) call(`/api/jolux/consultations?eli=${encodeURIComponent(eli)}`); };
  const handleDrafts = () => { if (eli) call(`/api/jolux/drafts?eli=${encodeURIComponent(eli)}`); };
  const handleOcDetails = () => { if (eli) call(`/api/jolux/oc-details?eli=${encodeURIComponent(eli)}`); };
  const handleTreaty = () => { if (eli) call(`/api/jolux/treaty?eli=${encodeURIComponent(eli)}`); };

  const handleStructure = async () => {
    const meta = await call(`/api/jolux/metadata?eli=${encodeURIComponent(eli)}`);
    if (meta?.xml_url) call(`/api/akn/structure?eli=${encodeURIComponent(eli)}&xml_url=${encodeURIComponent(meta.xml_url)}`);
    else log('Keine XML-URL gefunden');
  };

  const handleReferences = async () => {
    const meta = await call(`/api/jolux/metadata?eli=${encodeURIComponent(eli)}`);
    if (meta?.xml_url) call(`/api/akn/references?eli=${encodeURIComponent(eli)}&xml_url=${encodeURIComponent(meta.xml_url)}`);
    else log('Keine XML-URL gefunden');
  };

  const handleCopy = () => {
    const text = terminalOutput.join('\n') + (data ? '\n' + JSON.stringify(data, null, 2) : '');
    navigator.clipboard.writeText(text);
  };

  const AGENT_LABELS = {
    planner: '📋 Planner',
    norm_finder: '🔍 Norm-Finder',
    rule_extractor: '📖 Rule Extractor',
    context_agent: '🕰️ Context Agent',
    scope_agent: '🔬 Scope Agent',
    synthesizer: '⚖️ Synthesizer',
    evaluator: '✅ Evaluator',
  };

  const handleAgentQuery = async () => {
    const frage = agentFrage.trim();
    if (!frage) return;
    // Auto-title: use first user message (truncated) as chat title
    const isFirstUserMsg = chatMessages.every(m => m.role !== 'user');
    if (isFirstUserMsg) {
      const title = frage.length > 50 ? frage.slice(0, 50) + '…' : frage;
      setChats(prev => prev.map(c => c.id !== currentChat.id ? c : { ...c, title }));
    }
    setChatMessages((prev) => [...prev, { role: 'user', text: frage }]);
    setAgentFrage('');
    setAgentLoading(true);
    log(`AGENT ▶ "${frage}"`);
    const controller = new AbortController();
    agentAbortRef.current = controller;
    // Keepalive-Timeout: resets on every received event (5 min idle = abort)
    let timeout = null;
    const IDLE_MS = 300000; // 5 min without any event
    const resetTimeout = () => {
      if (timeout) clearTimeout(timeout);
      timeout = setTimeout(() => controller.abort(), IDLE_MS);
    };
    resetTimeout();
    try {
      const res = await fetch(`${API}/api/agent/query/stream`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ frage }),
        signal: controller.signal,
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: res.statusText }));
        throw new Error(err.detail || `${res.status}`);
      }
      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';
      let finalResult = null;

      const processLine = (line) => {
        if (!line.startsWith('data: ')) return;
        resetTimeout(); // event received → reset idle timer
        let event;
        try {
          event = JSON.parse(line.slice(6));
        } catch {
          log(`    ⚠️ Malformed SSE event (ignored)`);
          return;
        }

        if (event.type === 'loop_start') {
          const label = event.loop === 1 ? 'Initial' : `Re-Loop ${event.loop - 1}`;
          log(`──── 🔄 ${label} (Durchlauf ${event.loop}/${event.max_loops}) ────`);
        } else if (event.type === 'step_start') {
          const lbl = AGENT_LABELS[event.agent] || event.agent;
          log(`  ▶ ${lbl} ...`);
          if (event.prompt_preview) {
            log(`    📝 Prompt (${event.prompt_chars} chars): ${event.prompt_preview}`);
          }
        } else if (event.type === 'tool_call') {
          log(`    🔧 ${event.agent}→${event.tool}(${event.args_preview})  [#${event.call_number}]`);
        } else if (event.type === 'tool_result') {
          if (event.cached) {
            log(`    📦 CACHE ${event.tool}: ${event.result_chars} chars`);
          } else {
            log(`    ← ${event.tool}: ${event.result_chars} chars  ${event.result_preview}`);
          }
        } else if (event.type === 'step_done') {
          const lbl = AGENT_LABELS[event.agent] || event.agent;
          log(`  ✓ ${lbl}  ${event.duration_s}s  tools=${event.tool_calls}`);
          if (event.output_preview) {
            log(`    📤 Output (${event.output_chars} chars): ${event.output_preview}`);
          }
        } else if (event.type === 'result') {
          finalResult = event;
          const cacheInfo = event.cache_entries ? `, 📦${event.cache_entries} cached` : '';
          log(`──── ${event.passed ? '✅ Bestanden' : '❌ Nicht bestanden'} (${event.loops} Loops, ${event.total_tool_calls} Tools, ${event.total_duration_s}s${cacheInfo}) ────`);
        } else if (event.type === 'error') {
          log(`  ⚠️ Pipeline-Fehler: ${event.message}`);
          finalResult = null; // will be handled below as "kein Ergebnis"
        }
      };

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });

        // Process complete SSE lines
        const lines = buffer.split('\n');
        buffer = lines.pop(); // keep incomplete last line

        for (const line of lines) {
          processLine(line);
        }
      }

      // Flush remaining buffer after stream closes
      if (buffer.trim()) {
        processLine(buffer.trim());
      }

      if (finalResult) {
        setChatMessages((prev) => [...prev, { role: 'assistant', data: finalResult }]);
      } else {
        setChatMessages((prev) => [...prev, { role: 'error', text: 'Pipeline hat kein Ergebnis geliefert. Möglicherweise Timeout bei der Gemini-API.' }]);
        log('AGENT FEHLER: Kein Ergebnis empfangen');
      }
    } catch (e) {
      const msg = e.name === 'AbortError' ? 'Timeout: Pipeline war 5 Minuten inaktiv (kein Event empfangen).' : (e.message || 'Unbekannter Fehler');
      setChatMessages((prev) => [...prev, { role: 'error', text: msg }]);
      log(`AGENT FEHLER: ${msg}`);
    } finally {
      clearTimeout(timeout);
      agentAbortRef.current = null;
      setAgentLoading(false);
    }
  };

  const tabs = [
    { id: 'agent', label: 'Agent', icon: '⚖️' },
    { id: 'info', label: 'Info', icon: '📊' },
  ];

  return (
    <div className="flex h-screen bg-slate-900 text-slate-300 font-sans overflow-hidden">
      {/* Main panel */}
      <div className="flex-1 flex flex-col">
        <header className="bg-slate-800 border-b border-slate-700 px-6 py-4 flex items-center gap-4">
          <h1 className="text-xl font-bold text-blue-400 shrink-0">Fedlex ansV</h1>
          {eli && (
            <div className="text-xs text-slate-500 font-mono shrink-0 max-w-48 truncate" title={eli}>
              ✅ {eli.split('/').slice(-3).join('/')}
            </div>
          )}
        </header>

        <div className="flex border-b border-slate-700 bg-slate-800">
          {tabs.map((t) => (
            <button
              key={t.id}
              onClick={() => setActiveTab(t.id)}
              className={`px-4 py-2 text-sm ${activeTab === t.id ? 'border-b-2 border-blue-500 text-blue-400' : 'text-slate-400 hover:text-slate-200'}`}
            >
              {t.icon} {t.label}
            </button>
          ))}
        </div>

        <main className="flex-1 p-6 overflow-auto">
          {error && <div className="bg-red-900/50 border border-red-700 rounded p-3 mb-4 text-red-300 text-sm">{error}</div>}

          {activeTab === 'info' && (
            <div className="space-y-4">
              {/* Search bar */}
              <div ref={searchRef} className="relative">
                <div className="flex gap-2">
                  <input
                    className="flex-1 bg-slate-900 border border-slate-600 rounded px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-blue-500"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
                    onFocus={() => searchResults.length > 0 && setShowResults(true)}
                    placeholder="Gesetz suchen... (z.B. Energiegesetz, EnG, 730.0)"
                  />
                  <button
                    onClick={handleSearch}
                    disabled={searching}
                    className="bg-blue-600 hover:bg-blue-500 text-white px-4 py-2 rounded text-sm font-bold shrink-0"
                  >
                    {searching ? '...' : '🔍 Suchen'}
                  </button>
                </div>
                {showResults && searchResults.length > 0 && (
                  <div className="absolute top-full left-0 right-0 mt-1 bg-slate-800 border border-slate-600 rounded shadow-lg max-h-80 overflow-y-auto z-50">
                    {searchResults.map((r, i) => (
                      <button
                        key={i}
                        onClick={() => selectLaw(r)}
                        className="w-full text-left px-4 py-3 hover:bg-slate-700 border-b border-slate-700 last:border-b-0"
                      >
                        <div className="flex items-center gap-2">
                          {r.abbreviation && <span className="bg-blue-900 text-blue-300 px-2 py-0.5 rounded text-xs font-bold">{r.abbreviation}</span>}
                          {r.sr_number && <span className="text-slate-400 text-xs font-mono">SR {r.sr_number}</span>}
                        </div>
                        <div className="text-sm mt-1 text-slate-200 truncate">{r.title}</div>
                        <div className="text-xs text-slate-500 font-mono truncate mt-0.5">{r.eli}</div>
                      </button>
                    ))}
                  </div>
                )}
              </div>

              {/* Sub-tabs */}
              <div className="flex gap-1 border-b border-slate-700 pb-0">
                {[{id:'overview',label:'Übersicht',icon:'📊'},{id:'jolux',label:'JOLux',icon:'🔍'},{id:'akn',label:'AKN',icon:'📄'}].map(st => (
                  <button key={st.id} onClick={() => setInfoSubTab(st.id)}
                    className={`px-3 py-1.5 text-xs rounded-t ${infoSubTab === st.id ? 'bg-slate-700 text-slate-200 font-bold' : 'text-slate-400 hover:text-slate-200'}`}
                  >{st.icon} {st.label}</button>
                ))}
              </div>

          {infoSubTab === 'overview' && (
            <div className="space-y-4">
              <h2 className="text-lg font-bold text-emerald-400">Gesetz Übersicht</h2>
              {noEli && <p className="text-slate-400 text-sm">Suche oben ein Gesetz (z.B. «Energiegesetz», «EnG» oder «730.0»).</p>}
              {eli && (
                <button onClick={handleOverview} disabled={loading} className="bg-emerald-600 hover:bg-emerald-500 text-white px-4 py-2 rounded text-sm">
                  Übersicht laden
                </button>
              )}
              {data && (
                <div className="bg-slate-800 rounded border border-slate-700 p-4 text-sm space-y-4">
                  {/* Header */}
                  <div>
                    <h3 className="text-base font-bold text-slate-100">{lawTitle || data.title}</h3>
                    <div className="flex flex-wrap items-center gap-2 mt-1">
                      {data.sr_number && <span className="bg-blue-900 text-blue-300 px-2 py-0.5 rounded text-xs font-mono font-bold">SR {data.sr_number}</span>}
                      {data.in_force_status && (
                        <span className={`px-2 py-0.5 rounded text-xs font-bold ${
                          data.in_force_status.includes('Kraft') ? 'bg-emerald-900 text-emerald-300' : 'bg-amber-900 text-amber-300'
                        }`}>{data.in_force_status}</span>
                      )}
                      {data.type_document && <span className="bg-slate-700 text-slate-300 px-2 py-0.5 rounded text-xs">{data.type_document}</span>}
                      {data.genre && <span className="bg-slate-700 text-slate-300 px-2 py-0.5 rounded text-xs">{data.genre}</span>}
                      {data.family_type && <span className="bg-indigo-900 text-indigo-300 px-2 py-0.5 rounded text-xs">{data.family_type}</span>}
                    </div>
                  </div>

                  {/* Dates grid */}
                  {(data.date_entry_in_force || data.date_document || data.publication_date) && (
                    <div className="grid grid-cols-2 sm:grid-cols-3 gap-2 pt-3 border-t border-slate-700">
                      <DateField label="Inkrafttreten" value={data.date_entry_in_force} />
                      <DateField label="Dokumentdatum" value={data.date_document} />
                      <DateField label="Publikation" value={data.publication_date} />
                      <DateField label="Anwendbar ab" value={data.date_applicability} />
                      <DateField label="Anwendbar bis" value={data.date_end_applicability} />
                      <DateField label="Ausserkraft" value={data.date_no_longer_in_force} />
                    </div>
                  )}

                  {/* Details */}
                  {(data.taxonomy || data.responsible || data.historical_type_document) && (
                    <div className="pt-3 border-t border-slate-700 space-y-1">
                      {data.taxonomy && <p><span className="text-slate-500">Rechtsgebiet:</span> <span className="text-slate-300">{data.taxonomy}</span></p>}
                      {data.responsible && <p><span className="text-slate-500">Zuständig:</span> <span className="text-slate-300">{data.responsible}</span></p>}
                      {data.historical_type_document && <p><span className="text-slate-500">Hist. Typ:</span> <span className="text-slate-300">{data.historical_type_document}</span></p>}
                    </div>
                  )}

                  {/* Links */}
                  <div className="pt-3 border-t border-slate-700 space-y-1">
                    {data.basic_act && <p><span className="text-slate-500">Grundakt:</span> <span className="font-mono text-xs text-slate-400">{data.basic_act}</span></p>}
                    {data.xml_url && <p><span className="text-slate-500">XML:</span> <a href={data.xml_url} target="_blank" rel="noreferrer" className="text-blue-400 underline text-xs font-mono">{data.xml_url}</a></p>}
                  </div>

                  {/* Structure summary */}
                  {data.structure_summary && (
                    <div className="pt-3 border-t border-slate-700">
                      <p className="text-slate-500">Struktur: <span className="text-slate-300">{data.structure_summary.total_nodes} Knoten</span></p>
                      <div className="flex flex-wrap gap-2 mt-1">
                        {Object.entries(data.structure_summary.tag_counts).map(([tag, cnt]) => (
                          <span key={tag} className="bg-slate-700 px-2 py-0.5 rounded text-xs">{tag}: {cnt}</span>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}

              {/* Beziehungsbaum */}
              {treeLoading && <p className="text-slate-400 text-sm">Lade Beziehungsbaum...</p>}
              {treeData && !treeLoading && (
                <div className="bg-slate-800 rounded border border-slate-700 p-4 text-sm">
                  <h3 className="text-base font-bold text-emerald-400 mb-3">Beziehungsbaum</h3>
                  {/* Root: aktuelles Gesetz mit Einordnung */}
                  <div className="mb-3">
                    <div className="flex items-center gap-2">
                      <span className="text-lg">📕</span>
                      <span className="font-bold text-slate-200">{treeData.law.title}</span>
                      {treeData.law.sr_number && <span className="text-slate-400 font-mono text-xs">SR {treeData.law.sr_number}</span>}
                    </div>
                    {/* Badges: Sammlung + Normenhierarchie + Dokumenttyp */}
                    {treeData.context && (
                      <div className="flex flex-wrap items-center gap-1.5 mt-1.5 ml-7">
                        {treeData.context.collection && (
                          <span className={`px-2 py-0.5 rounded text-xs font-bold ${
                            ({cc:'bg-blue-900 text-blue-300', oc:'bg-amber-900 text-amber-300', fga:'bg-purple-900 text-purple-300', treaty:'bg-teal-900 text-teal-300'})[treeData.context.collection] || 'bg-slate-700 text-slate-300'
                          }`}>
                            {{cc:'SR', oc:'AS', fga:'BBl', treaty:'Vertrag'}[treeData.context.collection] || treeData.context.collection.toUpperCase()}
                          </span>
                        )}
                        {treeData.context.type_category && (
                          <span className="bg-indigo-900/60 text-indigo-300 px-2 py-0.5 rounded text-[10px]">{treeData.context.type_category}</span>
                        )}
                        {treeData.law.type && <span className="bg-slate-700 text-slate-300 px-2 py-0.5 rounded text-xs">{treeData.law.type}</span>}
                      </div>
                    )}
                    {/* Taxonomie-Breadcrumb */}
                    {treeData.context?.taxonomy_path?.length > 0 && (
                      <div className="flex items-center gap-1 mt-1.5 ml-7 text-[10px] text-slate-500">
                        {treeData.context.taxonomy_path.map((p, i) => (
                          <React.Fragment key={i}>
                            {i > 0 && <span className="text-slate-600">›</span>}
                            <span className="hover:text-slate-300" title={p.label}>{p.notation} {p.label}</span>
                          </React.Fragment>
                        ))}
                        <span className="text-slate-600">›</span>
                        <span className="text-emerald-400 font-bold">{treeData.law.sr_number}</span>
                      </div>
                    )}
                  </div>

                  {/* Grundakt */}
                  {treeData.basic_act && (
                    <TreeBranch icon="📜" label="Grundakt" defaultOpen>
                      <TreeLeaf icon="📄" title={treeData.basic_act.title || treeData.basic_act.eli} subtitle={treeData.basic_act.eli.split('/').slice(-3).join('/')} />
                    </TreeBranch>
                  )}

                  {/* Untergeordnete Erlasse */}
                  {treeData.context?.child_laws?.length > 0 && (
                    <TreeBranch icon="⬇️" label={`Untergeordnete Erlasse (${treeData.context.child_laws.length})`} defaultOpen={treeData.context.child_laws.length <= 8}>
                      {treeData.context.child_laws.map((c, i) => (
                        <TreeLeaf key={i} icon="📑"
                          title={c.title || `SR ${c.sr_number}`}
                          subtitle={[c.sr_number ? `SR ${c.sr_number}` : '', c.type].filter(Boolean).join(' · ')}
                          onClick={c.eli ? () => { setSearchQuery(c.title || c.sr_number); setEli(c.eli); call(`/api/law/overview?eli=${encodeURIComponent(c.eli)}`); loadRelationsTree(c.eli); } : undefined}
                        />
                      ))}
                    </TreeBranch>
                  )}

                  {/* Verwandte Erlasse */}
                  {treeData.context?.sibling_laws?.length > 0 && (
                    <TreeBranch icon="↔️" label={`Verwandte Erlasse (${treeData.context.sibling_laws.length})`} defaultOpen={false}>
                      {treeData.context.sibling_laws.map((s, i) => (
                        <TreeLeaf key={i} icon="📎"
                          title={s.title || `SR ${s.sr_number}`}
                          subtitle={[s.sr_number ? `SR ${s.sr_number}` : '', s.type].filter(Boolean).join(' · ')}
                          onClick={s.eli ? () => { setSearchQuery(s.title || s.sr_number); setEli(s.eli); call(`/api/law/overview?eli=${encodeURIComponent(s.eli)}`); loadRelationsTree(s.eli); } : undefined}
                        />
                      ))}
                    </TreeBranch>
                  )}

                  {/* Geändert durch */}
                  {treeData.modified_by.length > 0 && (
                    <TreeBranch icon="🔄" label={`Geändert durch (${treeData.modified_by.length})`} defaultOpen={treeData.modified_by.length <= 10}>
                      {treeData.modified_by.map((m, i) => (
                        <TreeLeaf key={i} icon="📝" title={m.title} subtitle={m.date} />
                      ))}
                    </TreeBranch>
                  )}

                  {/* Verweist auf */}
                  {treeData.cites.length > 0 && (
                    <TreeBranch icon="➡️" label={`Verweist auf (${treeData.cites.length})`} defaultOpen={treeData.cites.length <= 10}>
                      {treeData.cites.map((c, i) => (
                        <TreeLeaf key={i} icon="📎" title={c.title} subtitle={c.sr_number ? `SR ${c.sr_number}` : ''}
                          onClick={() => { setSearchQuery(c.title); setEli(c.eli); call(`/api/law/overview?eli=${encodeURIComponent(c.eli)}`); loadRelationsTree(c.eli); }} />
                      ))}
                    </TreeBranch>
                  )}

                  {/* Verwiesen von */}
                  {treeData.cited_by.length > 0 && (
                    <TreeBranch icon="⬅️" label={`Verwiesen von (${treeData.cited_by.length})`} defaultOpen={treeData.cited_by.length <= 10}>
                      {treeData.cited_by.map((c, i) => (
                        <TreeLeaf key={i} icon="📎" title={c.title} subtitle={c.sr_number ? `SR ${c.sr_number}` : ''}
                          onClick={() => { setSearchQuery(c.title); setEli(c.eli); call(`/api/law/overview?eli=${encodeURIComponent(c.eli)}`); loadRelationsTree(c.eli); }} />
                      ))}
                    </TreeBranch>
                  )}

                  {/* Amtliche Sammlung */}
                  {treeData.oc_details && (
                    <TreeBranch icon="📰" label="Amtliche Sammlung" defaultOpen>
                      <TreeLeaf icon="🗓️"
                        title={`AS ${treeData.oc_details.publication_date || '?'}/${treeData.oc_details.sequence_in_year || '?'}`}
                        subtitle={treeData.oc_details.family_type || treeData.oc_details.act?.split('/').slice(-3).join('/')}
                      />
                    </TreeBranch>
                  )}

                  {/* Entwürfe */}
                  {treeData.drafts?.length > 0 && (
                    <TreeBranch icon="📋" label={`Entwürfe (${treeData.drafts.length})`} defaultOpen={treeData.drafts.length <= 5}>
                      {treeData.drafts.map((d, i) => (
                        <TreeLeaf key={i} icon="📑"
                          title={d.parliament_id ? `Parl. ${d.parliament_id}` : `Entwurf ${d.draft_id || i + 1}`}
                          subtitle={[d.process_type, d.uri?.split('/').slice(-3).join('/')].filter(Boolean).join(' · ')}
                        />
                      ))}
                    </TreeBranch>
                  )}

                  {/* Vernehmlassungen */}
                  {treeData.consultations?.length > 0 && (
                    <TreeBranch icon="💬" label={`Vernehmlassungen (${treeData.consultations.length})`} defaultOpen={treeData.consultations.length <= 5}>
                      {treeData.consultations.map((c, i) => (
                        <TreeLeaf key={i} icon="🗣️"
                          title={[c.status, c.institution].filter(Boolean).join(' — ') || 'Vernehmlassung'}
                          subtitle={[c.start_date, c.end_date].filter(Boolean).join(' – ')}
                        />
                      ))}
                    </TreeBranch>
                  )}

                  {/* Staatsvertrag */}
                  {treeData.treaty && (
                    <TreeBranch icon="🌍" label="Staatsvertrag" defaultOpen>
                      <TreeLeaf icon="🤝"
                        title={treeData.treaty.title || 'Vertrag'}
                        subtitle={[
                          treeData.treaty.bilateral === 'true' || treeData.treaty.bilateral === '1' ? 'Bilateral' : treeData.treaty.bilateral === 'false' || treeData.treaty.bilateral === '0' ? 'Multilateral' : '',
                          treeData.treaty.type,
                          treeData.treaty.signature_date,
                          treeData.treaty.party_country,
                        ].filter(Boolean).join(' · ')}
                      />
                    </TreeBranch>
                  )}

                  {treeData.modified_by.length === 0 && treeData.cites.length === 0 && treeData.cited_by.length === 0 && !treeData.basic_act
                    && !treeData.oc_details && !(treeData.drafts?.length) && !(treeData.consultations?.length) && !treeData.treaty
                    && !(treeData.context?.child_laws?.length) && !(treeData.context?.sibling_laws?.length) && (
                    <p className="text-slate-500 text-xs ml-6">Keine Beziehungen gefunden.</p>
                  )}
                </div>
              )}
            </div>
          )}

          {infoSubTab === 'jolux' && (
            <div className="space-y-4">
              <h2 className="text-lg font-bold text-blue-400">JOLux Tools (SPARQL)</h2>
              <div className="flex flex-wrap gap-2">
                <button onClick={handleMetadata} disabled={loading || noEli} className="bg-blue-600 hover:bg-blue-500 disabled:opacity-40 text-white px-3 py-1.5 rounded text-sm">Metadaten</button>
                <button onClick={handleImpacts} disabled={loading || noEli} className="bg-blue-600 hover:bg-blue-500 disabled:opacity-40 text-white px-3 py-1.5 rounded text-sm">Änderungen</button>
                <button onClick={handleCitations} disabled={loading || noEli} className="bg-blue-600 hover:bg-blue-500 disabled:opacity-40 text-white px-3 py-1.5 rounded text-sm">Zitationen</button>
                <button onClick={handleSubdivisions} disabled={loading || noEli} className="bg-blue-600 hover:bg-blue-500 disabled:opacity-40 text-white px-3 py-1.5 rounded text-sm">Gliederung</button>
                <button onClick={handleConsultations} disabled={loading || noEli} className="bg-teal-600 hover:bg-teal-500 disabled:opacity-40 text-white px-3 py-1.5 rounded text-sm">Vernehmlassungen</button>
                <button onClick={handleDrafts} disabled={loading || noEli} className="bg-teal-600 hover:bg-teal-500 disabled:opacity-40 text-white px-3 py-1.5 rounded text-sm">Entwürfe</button>
                <button onClick={handleOcDetails} disabled={loading || noEli} className="bg-teal-600 hover:bg-teal-500 disabled:opacity-40 text-white px-3 py-1.5 rounded text-sm">Amtl. Sammlung</button>
                <button onClick={handleTreaty} disabled={loading || noEli} className="bg-teal-600 hover:bg-teal-500 disabled:opacity-40 text-white px-3 py-1.5 rounded text-sm">Staatsvertrag</button>
                <button onClick={handleExplore} disabled={loading || noEli} className="bg-indigo-600 hover:bg-indigo-500 disabled:opacity-40 text-white px-3 py-1.5 rounded text-sm">Explore Triples</button>
              </div>
              {loading && <p className="text-slate-400 text-sm">Lade...</p>}
              {data && <JoluxResultView data={data} />}
            </div>
          )}

          {infoSubTab === 'akn' && (
            <div className="space-y-4">
              <h2 className="text-lg font-bold text-purple-400">AKN Tools (XML)</h2>
              <div className="flex flex-wrap gap-2">
                <button onClick={handleStructure} disabled={loading} className="bg-purple-600 hover:bg-purple-500 text-white px-3 py-1.5 rounded text-sm">Dokumentenstruktur</button>
                <button onClick={handleReferences} disabled={loading} className="bg-purple-600 hover:bg-purple-500 text-white px-3 py-1.5 rounded text-sm">Inline-Referenzen</button>
              </div>
              {data && <pre className="bg-slate-800 rounded border border-slate-700 p-4 text-xs overflow-auto max-h-[60vh]">{JSON.stringify(data, null, 2)}</pre>}
            </div>
          )}
            </div>
          )}

          {activeTab === 'agent' && (
            <div className="flex flex-col h-[calc(100vh-8rem)]">
              {/* Chat messages */}
              <div className="flex-1 overflow-auto space-y-3 pb-4">
                {chatMessages.map((msg, i) => (
                  <ChatBubble key={i} msg={msg} onQuelleClick={loadArticlePreview} />
                ))}

                {agentLoading && (
                  <div className="flex gap-3 items-start">
                    <div className="shrink-0 w-8 h-8 rounded-full bg-amber-900 flex items-center justify-center text-sm">⚖️</div>
                    <div className="bg-slate-800 border border-amber-700/40 rounded-lg px-4 py-3 text-sm text-amber-300 animate-pulse max-w-2xl">
                      <div className="flex items-center gap-2">
                        <span className="inline-block w-2 h-2 bg-amber-400 rounded-full animate-ping" />
                        Pipeline läuft... Planner → Norm-Finder → Rule Extractor → Context → Scope → Synthesizer → Evaluator
                      </div>
                      <p className="text-xs text-slate-500 mt-1">Kann 30–120 Sekunden dauern</p>
                    </div>
                  </div>
                )}

                <div ref={chatEndRef} />
              </div>

              {/* Input bar */}
              <div className="border-t border-slate-700 pt-3 bg-slate-900">
                <div className="flex gap-2">
                  <input
                    className="flex-1 bg-slate-800 border border-slate-600 rounded-lg px-4 py-2.5 text-sm text-slate-200 focus:outline-none focus:border-amber-500 placeholder-slate-500"
                    value={agentFrage}
                    onChange={(e) => setAgentFrage(e.target.value)}
                    onKeyDown={(e) => e.key === 'Enter' && !e.shiftKey && handleAgentQuery()}
                    placeholder="Rechtsfrage eingeben... (z.B. Voraussetzungen Einspeisevergütung nach EnG?)"
                    disabled={agentLoading}
                  />
                  <button
                    onClick={agentLoading ? () => { agentAbortRef.current?.abort(); log('AGENT ⏹ Abgebrochen'); } : handleAgentQuery}
                    disabled={!agentLoading && !agentFrage.trim()}
                    className={`${agentLoading ? 'bg-red-600 hover:bg-red-500' : 'bg-amber-600 hover:bg-amber-500'} disabled:opacity-40 text-white px-5 py-2.5 rounded-lg text-sm font-bold shrink-0`}
                  >
                    {agentLoading ? '⏹' : '↑'}
                  </button>
                </div>
                <div className="flex items-center justify-center gap-3 mt-1.5">
                  <p className="text-[10px] text-slate-600">Multi-Agent-Pipeline: Planner → Norm-Finder → Rule Extractor → Context → Scope → Synthesizer → Evaluator · max 3 Critique-Loops</p>
                </div>
              </div>
            </div>
          )}
        </main>
      </div>

      {/* Resize handle */}
      <div
        onMouseDown={() => { sidebarDrag.current = true; document.body.style.cursor = 'col-resize'; document.body.style.userSelect = 'none'; }}
        className="w-1 hover:w-1.5 bg-slate-700 hover:bg-blue-500 cursor-col-resize shrink-0 transition-colors"
      />

      {/* Sidebar: Terminal / Document toggle */}
      <div style={{ width: sidebarWidth }} className="bg-slate-800 border-l border-slate-700 flex flex-col shrink-0">
        {/* Collapsible chat list */}
        <div className="border-b border-slate-700">
          <div
            onClick={() => setChatListOpen(prev => !prev)}
            className="flex items-center justify-between px-3 py-2 bg-slate-900 hover:bg-slate-800 text-xs font-bold text-amber-400 cursor-pointer select-none"
          >
            <span>{chatListOpen ? '▾' : '▸'} Chats ({chats.length})</span>
            <button
              onClick={(e) => { e.stopPropagation(); const c = mkChat(); setChats(prev => [c, ...prev]); setCurrentChatId(c.id); setChatListOpen(true); }}
              className="bg-amber-600 hover:bg-amber-500 text-white px-2 py-0.5 rounded text-[10px] font-bold"
              title="Neuer Chat"
            >＋ Neu</button>
          </div>
          {chatListOpen && (
            <div className="max-h-48 overflow-y-auto bg-slate-900">
              {chats.map(c => (
                <div
                  key={c.id}
                  className={`flex items-center gap-1.5 px-3 py-1.5 text-xs cursor-pointer group ${
                    c.id === currentChat?.id ? 'bg-slate-700 text-amber-300' : 'text-slate-400 hover:bg-slate-800 hover:text-slate-200'
                  }`}
                  onClick={() => setCurrentChatId(c.id)}
                >
                  {editingChatId === c.id ? (
                    <input
                      autoFocus
                      className="flex-1 min-w-0 bg-slate-800 border border-amber-500 rounded px-1 py-0.5 text-xs text-slate-200 focus:outline-none"
                      value={editingChatTitle}
                      onChange={(e) => setEditingChatTitle(e.target.value)}
                      onKeyDown={(e) => {
                        if (e.key === 'Enter') {
                          const t = editingChatTitle.trim();
                          if (t) setChats(prev => prev.map(ch => ch.id === c.id ? { ...ch, title: t } : ch));
                          setEditingChatId(null);
                        } else if (e.key === 'Escape') {
                          setEditingChatId(null);
                        }
                      }}
                      onBlur={() => {
                        const t = editingChatTitle.trim();
                        if (t) setChats(prev => prev.map(ch => ch.id === c.id ? { ...ch, title: t } : ch));
                        setEditingChatId(null);
                      }}
                      onClick={(e) => e.stopPropagation()}
                    />
                  ) : (
                    <span
                      className="truncate flex-1"
                      onDoubleClick={(e) => { e.stopPropagation(); setEditingChatId(c.id); setEditingChatTitle(c.title); }}
                      title="Doppelklick zum Umbenennen"
                    >{c.title}</span>
                  )}
                  <span className="text-[10px] text-slate-600 shrink-0">{c.messages.filter(m => m.role === 'user').length} Q</span>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      if (chats.length <= 1) { const nc = mkChat(); setChats([nc]); setCurrentChatId(nc.id); return; }
                      setChats(prev => prev.filter(ch => ch.id !== c.id));
                    }}
                    className="text-slate-600 hover:text-red-400 opacity-0 group-hover:opacity-100 shrink-0"
                    title="Chat löschen"
                  >✕</button>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Toggle buttons */}
        <div className="flex border-b border-slate-700 bg-slate-900">
          <button
            onClick={() => setSidebarMode('terminal')}
            className={`flex-1 px-3 py-2 text-xs font-bold ${sidebarMode === 'terminal' ? 'bg-slate-800 text-emerald-400 border-b-2 border-emerald-500' : 'text-slate-400 hover:text-slate-200'}`}
          >
            💻 Terminal
          </button>
          <button
            onClick={() => setSidebarMode('document')}
            className={`flex-1 px-3 py-2 text-xs font-bold ${sidebarMode === 'document' ? 'bg-slate-800 text-amber-400 border-b-2 border-amber-500' : 'text-slate-400 hover:text-slate-200'}`}
          >
            📖 Dokument {docLoading && '...'}
          </button>
        </div>

        {/* Terminal view */}
        {sidebarMode === 'terminal' && (
          <div className="bg-black flex-1 flex flex-col overflow-hidden font-mono text-[10px]">
            <div className="bg-slate-900 px-3 py-1.5 flex justify-between items-center border-b border-slate-700">
              <span className="text-slate-400 text-xs">Terminal</span>
              <div className="flex gap-1">
                <button onClick={() => { setTerminalOutput(INITIAL_TERMINAL); }} className="bg-slate-700 hover:bg-slate-600 px-2 py-0.5 rounded text-white text-xs">🗑️ Clear</button>
                <button onClick={handleCopy} className="bg-slate-700 hover:bg-slate-600 px-2 py-0.5 rounded text-white text-xs">📋 Copy</button>
              </div>
            </div>
            <div className="p-2 overflow-y-auto text-emerald-400 whitespace-pre-wrap flex-1">
              {terminalOutput.map((l, i) => (<div key={i}>{l}</div>))}
              <div ref={terminalEndRef} />
            </div>
          </div>
        )}

        {/* Document view */}
        {sidebarMode === 'document' && (
          <div className="flex-1 flex flex-col overflow-hidden">
            {/* Article preview mode */}
            {articlePreview && !articleLoading && (
              <div className="flex-1 overflow-y-auto p-4">
                <button onClick={() => { setArticlePreview(null); setArticleError(null); }}
                  className="text-xs text-slate-500 hover:text-slate-300 mb-3 flex items-center gap-1">
                  ← {docData ? 'Zurück zum Dokument' : 'Schliessen'}
                </button>
                <div className="bg-slate-900 rounded border border-amber-700/40 p-4 space-y-2">
                  <div className="text-[10px] text-amber-400 font-bold uppercase tracking-wide">
                    {articlePreview.lawTitle}
                  </div>
                  {articlePreview.heading ? (
                    <div className="text-sm font-bold text-slate-200" dangerouslySetInnerHTML={safe(articlePreview.heading)} />
                  ) : (
                    <div className="text-sm font-bold text-slate-200">
                      {articlePreview.eId
                        ? articlePreview.eId.replace(/^art_(\d+)([a-z]?).*$/, (_, n, s) => `Art. ${n}${s}`)
                        : articlePreview.tag || 'Artikel'}
                    </div>
                  )}
                  {articlePreview.paragraphs?.length > 0 ? (
                    <div className="space-y-1.5">
                      {articlePreview.paragraphs.map((p, i) => (
                        <p key={i} className="text-slate-300 text-xs leading-relaxed pl-2 border-l-2 border-transparent hover:border-blue-800"
                          dangerouslySetInnerHTML={safe(p.text)} />
                      ))}
                    </div>
                  ) : (
                    <div className="text-slate-300 text-sm leading-relaxed pl-2 border-l-2 border-amber-700/40"
                      dangerouslySetInnerHTML={safe(articlePreview.full_text)} />
                  )}
                  {articlePreview.footnotes?.length > 0 && (
                    <div className="mt-2 pt-2 border-t border-slate-700">
                      {articlePreview.footnotes.map((fn, i) => (
                        <p key={i} className="text-slate-500 text-[10px] italic leading-relaxed">
                          {fn.marker && <span className="text-slate-400 not-italic mr-1">{fn.marker}</span>}
                          <span dangerouslySetInnerHTML={safe(fn.text)} />
                        </p>
                      ))}
                    </div>
                  )}
                  {articlePreview.references?.length > 0 && (
                    <div className="mt-2 pt-2 border-t border-slate-700">
                      <div className="text-[10px] text-slate-500 font-bold uppercase mb-1">Verweise</div>
                      <div className="flex flex-wrap gap-1">
                        {articlePreview.references.map((ref, i) => (
                          <span key={i} className="bg-slate-700 text-slate-400 px-1.5 py-0.5 rounded text-[10px]">
                            {ref.text || ref.target?.split('/').slice(-2).join('/')}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            )}
            {/* Loading state for article */}
            {articleLoading && (
              <div className="flex-1 flex items-center justify-center text-amber-300 text-sm animate-pulse">
                Lade Artikel...
              </div>
            )}
            {/* Article not found error */}
            {articleError && !articleLoading && !articlePreview && (
              <div className="flex-1 flex items-center justify-center p-6">
                <div className="bg-slate-900 border border-red-800/40 rounded p-4 text-center max-w-xs space-y-2">
                  <div className="text-red-400 text-2xl">⚠</div>
                  <div className="text-slate-300 text-sm font-bold">{articleError.artLabel}</div>
                  {articleError.lawTitle && <div className="text-slate-500 text-[10px] uppercase tracking-wide">{articleError.lawTitle}</div>}
                  <p className="text-slate-400 text-xs">{articleError.message}</p>
                  <p className="text-slate-600 text-[10px]">Möglicherweise eine fehlerhafte Quellenangabe des LLM.</p>
                  <button onClick={() => setArticleError(null)} className="text-xs text-slate-500 hover:text-slate-300 mt-1">Schliessen</button>
                </div>
              </div>
            )}
            {/* Full document (when no article selected) */}
            {!articlePreview && !articleLoading && !articleError && (
              <>
                {!docData && !docLoading && (
                  <div className="flex-1 flex items-center justify-center text-slate-500 text-sm p-6 text-center">
                    Suche ein Gesetz um das Dokument hier anzuzeigen.
                  </div>
                )}
                {docLoading && (
                  <div className="flex-1 flex items-center justify-center text-slate-400 text-sm">
                    Lade Dokument...
                  </div>
                )}
                {docData && !docLoading && (
                  <div className="flex-1 overflow-y-auto p-4 text-sm leading-relaxed">
                    {docData.top_articles?.map((art, i) => (
                      <ArticleBlock key={`top-${i}`} article={art} />
                    ))}
                    {docData.sections?.map((sec, i) => (
                      <SectionBlock key={i} section={sec} depth={0} />
                    ))}
                  </div>
                )}
              </>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

/* Collapsible tree branch */
function TreeBranch({ icon, label, defaultOpen = true, children }) {
  const [open, setOpen] = useState(defaultOpen);
  return (
    <div className="ml-5 border-l border-slate-600 pl-3 mb-1">
      <button onClick={() => setOpen(!open)} className="flex items-center gap-1.5 text-slate-300 hover:text-white py-1 text-left">
        <span className="text-[10px] text-slate-500 w-3">{open ? '▼' : '▶'}</span>
        <span>{icon} {label}</span>
      </button>
      {open && <div className="ml-1">{children}</div>}
    </div>
  );
}

/* Single tree leaf item */
function TreeLeaf({ icon, title, subtitle, onClick }) {
  const Wrapper = onClick ? 'button' : 'div';
  return (
    <Wrapper
      onClick={onClick}
      className={`flex items-start gap-1.5 ml-5 pl-3 border-l border-slate-700 py-1 text-left ${
        onClick ? 'hover:bg-slate-700/50 cursor-pointer rounded-r w-full' : ''
      }`}
    >
      <span className="shrink-0">{icon}</span>
      <div className="min-w-0">
        <div className="text-slate-300 text-xs truncate">{title}</div>
        {subtitle && <div className="text-slate-500 text-[10px] font-mono truncate">{subtitle}</div>}
      </div>
    </Wrapper>
  );
}

/* Renders a section (chapter/section/part) recursively */
function SectionBlock({ section, depth }) {
  const headingSizes = ['text-base font-bold text-amber-400', 'text-sm font-bold text-amber-300', 'text-sm font-semibold text-amber-200'];
  const hClass = headingSizes[Math.min(depth, headingSizes.length - 1)];

  return (
    <div className={`${depth > 0 ? 'ml-3 pl-3 border-l border-slate-700' : ''} mb-4`}>
      {section.heading && (
        <div className={`${hClass} mb-2 mt-3`}>{section.heading}</div>
      )}
      {section.articles?.map((art, i) => (
        <ArticleBlock key={i} article={art} />
      ))}
      {section.children?.map((child, i) => (
        <SectionBlock key={i} section={child} depth={depth + 1} />
      ))}
    </div>
  );
}

/* Renders a single article with its paragraphs */
function ArticleBlock({ article }) {
  return (
    <div className="mb-3 group">
      {article.heading && (
        <div className="text-xs font-bold text-slate-300 mb-1" dangerouslySetInnerHTML={safe(article.heading)} />
      )}
      {article.paragraphs?.map((p, i) => (
        <p key={i} className="text-slate-400 text-xs leading-relaxed mb-1 pl-2 border-l-2 border-transparent group-hover:border-blue-800"
           dangerouslySetInnerHTML={safe(p.text)} />
      ))}
      {article.footnotes?.length > 0 && (
        <div className="mt-1 pl-2 border-l-2 border-slate-700">
          {article.footnotes.map((fn, i) => (
            <p key={i} className="text-slate-500 text-[10px] italic leading-relaxed">
              {fn.marker && <span className="text-slate-400 not-italic mr-1">{fn.marker}</span>}
              <span dangerouslySetInnerHTML={safe(fn.text)} />
            </p>
          ))}
        </div>
      )}
    </div>
  );
}

/* Small date field for metadata grid */
function DateField({ label, value }) {
  if (!value) return null;
  return (
    <div>
      <div className="text-slate-500 text-[10px] uppercase tracking-wider">{label}</div>
      <div className="text-slate-300 text-xs font-mono">{value}</div>
    </div>
  );
}

/* Smart renderer for JOLux API results */
function JoluxResultView({ data }) {
  // Impacts
  if (data.impacts) {
    const impacts = data.impacts;
    if (impacts.length === 0) return <EmptyResult text="Keine Änderungen gefunden." />;
    return (
      <div className="bg-slate-800 rounded border border-slate-700 p-4 text-sm space-y-1">
        <h3 className="font-bold text-blue-300 mb-2">Änderungen ({impacts.length})</h3>
        <div className="max-h-[55vh] overflow-auto space-y-2">
          {impacts.map((imp, i) => (
            <div key={i} className="flex items-start gap-3 py-2 border-b border-slate-700 last:border-b-0">
              <div className="shrink-0 text-xs font-mono text-slate-500 w-24">{imp.date || '—'}</div>
              <div className="min-w-0 flex-1">
                <div className="text-slate-300 text-xs">{imp.source_title || imp.source_act}</div>
                {imp.type && <span className="bg-slate-700 text-slate-400 px-1.5 py-0.5 rounded text-[10px] mr-1">{imp.type.split('/').pop()}</span>}
                {imp.comment && <span className="text-slate-500 text-[10px] italic ml-1">{imp.comment}</span>}
                {imp.consolidated_by && <div className="text-slate-500 text-[10px] font-mono truncate">Konsolidiert: {imp.consolidated_by}</div>}
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  // Citations
  if (data.citations) {
    const cits = data.citations;
    if (cits.length === 0) return <EmptyResult text="Keine Zitationen gefunden." />;
    return (
      <div className="bg-slate-800 rounded border border-slate-700 p-4 text-sm">
        <h3 className="font-bold text-blue-300 mb-2">Zitationen ({cits.length})</h3>
        <div className="max-h-[55vh] overflow-auto space-y-2">
          {cits.map((c, i) => (
            <div key={i} className="py-2 border-b border-slate-700 last:border-b-0">
              <div className="flex items-center gap-2">
                <span className="text-slate-500 text-xs font-mono truncate">{c.from_subdivision?.split('/').slice(-2).join('/') || '?'}</span>
                <span className="text-blue-400">→</span>
                <span className="text-slate-300 text-xs font-mono truncate">{c.to_subdivision?.split('/').slice(-2).join('/') || '?'}</span>
              </div>
              {c.description && <div className="text-slate-500 text-[10px] mt-0.5">{c.description}</div>}
            </div>
          ))}
        </div>
      </div>
    );
  }

  // Subdivisions
  if (data.subdivisions) {
    const subs = data.subdivisions;
    if (subs.length === 0) return <EmptyResult text="Keine Gliederungseinheiten gefunden." />;
    return (
      <div className="bg-slate-800 rounded border border-slate-700 p-4 text-sm">
        <h3 className="font-bold text-blue-300 mb-2">Gliederung ({subs.length})</h3>
        <div className="max-h-[55vh] overflow-auto">
          <table className="w-full text-xs">
            <thead><tr className="text-slate-500 border-b border-slate-700">
              <th className="text-left py-1 pr-2">Suffix</th>
              <th className="text-left py-1 pr-2">Typ</th>
              <th className="text-left py-1">URI</th>
            </tr></thead>
            <tbody>
              {subs.map((s, i) => (
                <tr key={i} className="border-b border-slate-700/50">
                  <td className="py-1 pr-2 font-mono text-slate-300">{s.suffix}</td>
                  <td className="py-1 pr-2 text-slate-400">{s.type || '—'}</td>
                  <td className="py-1 text-slate-500 font-mono truncate max-w-xs">{s.uri}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    );
  }

  // Consultations
  if (data.consultations) {
    const cons = data.consultations;
    if (cons.length === 0) return <EmptyResult text="Keine Vernehmlassungen gefunden." />;
    return (
      <div className="bg-slate-800 rounded border border-slate-700 p-4 text-sm">
        <h3 className="font-bold text-teal-300 mb-2">Vernehmlassungen ({cons.length})</h3>
        <div className="max-h-[55vh] overflow-auto space-y-3">
          {cons.map((c, i) => (
            <div key={i} className="bg-slate-900 rounded p-3 border border-slate-700">
              <div className="flex items-center gap-2 mb-1">
                {c.status && <span className="bg-teal-900 text-teal-300 px-2 py-0.5 rounded text-[10px] font-bold">{c.status.split('/').pop()}</span>}
                {c.start_date && <span className="text-slate-400 text-[10px] font-mono">{c.start_date}</span>}
                {c.end_date && <><span className="text-slate-600 text-[10px]">–</span><span className="text-slate-400 text-[10px] font-mono">{c.end_date}</span></>}
              </div>
              {c.institution && <div className="text-slate-400 text-[10px]">Zuständig: {c.institution.split('/').pop()}</div>}
              {c.opinion_of && <div className="text-slate-400 text-[10px]">Stellungnahme: {c.opinion_of.split('/').pop()}</div>}
              <div className="text-slate-500 text-[10px] font-mono mt-1 truncate">{c.consultation}</div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  // Drafts
  if (data.drafts) {
    const drafts = data.drafts;
    if (drafts.length === 0) return <EmptyResult text="Keine Entwürfe gefunden." />;
    return (
      <div className="bg-slate-800 rounded border border-slate-700 p-4 text-sm">
        <h3 className="font-bold text-teal-300 mb-2">Entwürfe ({drafts.length})</h3>
        <div className="max-h-[55vh] overflow-auto space-y-3">
          {drafts.map((d, i) => (
            <div key={i} className="bg-slate-900 rounded p-3 border border-slate-700">
              <div className="flex flex-wrap items-center gap-2 mb-1">
                {d.draft_id && <span className="bg-slate-700 text-slate-300 px-2 py-0.5 rounded text-xs font-mono">{d.draft_id}</span>}
                {d.parliament_draft_id && <span className="bg-amber-900 text-amber-300 px-2 py-0.5 rounded text-xs font-mono">Parl: {d.parliament_draft_id}</span>}
                {d.process_type && <span className="text-slate-400 text-[10px]">{d.process_type.split('/').pop()}</span>}
              </div>
              {d.resulting_legal_resource && <div className="text-slate-400 text-[10px]">Ergebnis: <span className="font-mono">{d.resulting_legal_resource}</span></div>}
              {d.legislative_task && <div className="text-slate-500 text-[10px] font-mono truncate">Task: {d.legislative_task}</div>}
              <div className="text-slate-500 text-[10px] font-mono mt-1 truncate">{d.draft}</div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  // OC Details
  if (data.oc_details) {
    const oc = data.oc_details;
    if (!oc) return <EmptyResult text="Keine AS/OC-Daten gefunden." />;
    return (
      <div className="bg-slate-800 rounded border border-slate-700 p-4 text-sm">
        <h3 className="font-bold text-teal-300 mb-2">Amtliche Sammlung (AS/OC)</h3>
        <div className="space-y-1">
          {oc.publication_date && <p><span className="text-slate-500">Publikationsdatum:</span> <span className="text-slate-300 font-mono">{oc.publication_date}</span></p>}
          {oc.sequence_in_year && <p><span className="text-slate-500">Laufnummer im Jahr:</span> <span className="text-slate-300">{oc.sequence_in_year}</span></p>}
          {oc.completeness && <p><span className="text-slate-500">Vollständigkeit:</span> <span className="text-slate-300">{oc.completeness.split('/').pop()}</span></p>}
          {oc.user_format && <p><span className="text-slate-500">Format:</span> <span className="text-slate-300">{oc.user_format.split('/').pop()}</span></p>}
          {oc.family_type && <p><span className="text-slate-500">Familientyp:</span> <span className="text-slate-300">{oc.family_type.split('/').pop()}</span></p>}
          {oc.publication_process && <p><span className="text-slate-500">Prozess:</span> <span className="text-slate-300">{oc.publication_process.split('/').pop()}</span></p>}
          {oc.act && <p className="text-slate-500 text-[10px] font-mono pt-1 truncate">{oc.act}</p>}
        </div>
      </div>
    );
  }

  // Treaty
  if (data.treaty) {
    const t = data.treaty;
    if (!t) return <EmptyResult text="Kein Staatsvertrag." />;
    return (
      <div className="bg-slate-800 rounded border border-slate-700 p-4 text-sm">
        <h3 className="font-bold text-teal-300 mb-2">Staatsvertrag</h3>
        <div className="space-y-1">
          {t.title && <p className="text-slate-200 font-bold">{t.title}</p>}
          <div className="flex flex-wrap gap-2 mt-1">
            {t.bilateral && <span className={`px-2 py-0.5 rounded text-xs font-bold ${t.bilateral === 'true' || t.bilateral === '1' ? 'bg-blue-900 text-blue-300' : 'bg-purple-900 text-purple-300'}`}>{t.bilateral === 'true' || t.bilateral === '1' ? 'Bilateral' : 'Multilateral'}</span>}
            {t.type && <span className="bg-slate-700 text-slate-300 px-2 py-0.5 rounded text-xs">{t.type.split('/').pop()}</span>}
            {t.subject && <span className="bg-slate-700 text-slate-300 px-2 py-0.5 rounded text-xs">{t.subject.split('/').pop()}</span>}
          </div>
          {t.signature_date && <p><span className="text-slate-500">Unterzeichnung:</span> <span className="text-slate-300 font-mono">{t.signature_date}</span></p>}
          {t.signature_place && <p><span className="text-slate-500">Ort:</span> <span className="text-slate-300">{t.signature_place}</span></p>}
          {t.party_country && <p><span className="text-slate-500">Vertragspartei:</span> <span className="text-slate-300">{t.party_country.split('/').pop()}</span></p>}
          {t.approbation_act && <p><span className="text-slate-500">Genehmigungserlass:</span> <span className="text-slate-300 font-mono text-xs">{t.approbation_act}</span></p>}
        </div>
      </div>
    );
  }

  // Metadata (single object with title/sr_number/xml_url etc.)
  if (data.title && data.sr_number && data.xml_url !== undefined) {
    return (
      <div className="bg-slate-800 rounded border border-slate-700 p-4 text-sm space-y-3">
        <h3 className="font-bold text-blue-300">Metadaten</h3>
        <div>
          <span className="text-slate-200 font-bold">{data.title}</span>
          <div className="flex flex-wrap gap-2 mt-1">
            {data.sr_number && <span className="bg-blue-900 text-blue-300 px-2 py-0.5 rounded text-xs font-mono">SR {data.sr_number}</span>}
            {data.in_force_status && <span className="bg-emerald-900 text-emerald-300 px-2 py-0.5 rounded text-xs">{data.in_force_status}</span>}
            {data.type_document && <span className="bg-slate-700 text-slate-300 px-2 py-0.5 rounded text-xs">{data.type_document}</span>}
          </div>
        </div>
        {(data.date_entry_in_force || data.date_document) && (
          <div className="grid grid-cols-3 gap-2 pt-2 border-t border-slate-700">
            <DateField label="Inkrafttreten" value={data.date_entry_in_force} />
            <DateField label="Dokumentdatum" value={data.date_document} />
            <DateField label="Publikation" value={data.publication_date} />
          </div>
        )}
        {data.taxonomy && <p><span className="text-slate-500">Rechtsgebiet:</span> <span className="text-slate-300">{data.taxonomy}</span></p>}
        {data.responsible && <p><span className="text-slate-500">Zuständig:</span> <span className="text-slate-300">{data.responsible}</span></p>}
      </div>
    );
  }

  // Fallback: raw JSON for explore/unknown shapes
  return <pre className="bg-slate-800 rounded border border-slate-700 p-4 text-xs overflow-auto max-h-[60vh]">{JSON.stringify(data, null, 2)}</pre>;
}

/* Empty result placeholder */
function EmptyResult({ text }) {
  return (
    <div className="bg-slate-800 rounded border border-slate-700 p-6 text-center text-slate-500 text-sm">
      {text}
    </div>
  );
}

/* Chat bubble for agent conversation */
function ChatBubble({ msg, onQuelleClick }) {
  if (msg.role === 'system') {
    return (
      <div className="flex justify-center">
        <div className="bg-slate-800/50 border border-slate-700/50 rounded-lg px-4 py-2 text-xs text-slate-500 max-w-lg text-center">
          {msg.text}
        </div>
      </div>
    );
  }

  if (msg.role === 'user') {
    return (
      <div className="flex gap-3 items-start justify-end">
        <div className="bg-blue-900/40 border border-blue-800/50 rounded-lg px-4 py-2.5 text-sm text-slate-200 max-w-2xl">
          {msg.text}
        </div>
        <div className="shrink-0 w-8 h-8 rounded-full bg-blue-900 flex items-center justify-center text-sm">👤</div>
      </div>
    );
  }

  if (msg.role === 'error') {
    return (
      <div className="flex gap-3 items-start">
        <div className="shrink-0 w-8 h-8 rounded-full bg-red-900 flex items-center justify-center text-sm">⚠️</div>
        <div className="bg-red-900/30 border border-red-700/50 rounded-lg px-4 py-2.5 text-sm text-red-300 max-w-2xl">
          {msg.text}
        </div>
      </div>
    );
  }

  // assistant — structured syllogismus result
  const r = msg.data;
  if (!r) return null;

  return (
    <div className="flex gap-3 items-start">
      <div className="shrink-0 w-8 h-8 rounded-full bg-amber-900 flex items-center justify-center text-sm">⚖️</div>
      <div className="bg-slate-800 border border-slate-700 rounded-lg px-4 py-3 text-sm max-w-3xl space-y-3 flex-1">
        {/* Status */}
        <div className={`flex items-center justify-between rounded px-2 py-1 text-xs ${r.passed ? 'bg-emerald-900/40 text-emerald-300' : 'bg-red-900/40 text-red-300'}`}>
          <span className="font-bold">{r.passed ? '✅ Syllogismus akzeptiert' : r.evaluation?.critique?.includes('Timeout') ? '⏱️ Evaluator-Timeout' : '❌ Nicht bestanden'}</span>
          <span className="opacity-75">{r.loops} Loops · {r.total_tool_calls} Tools · {r.total_duration_s}s</span>
        </div>

        {/* Timeout-Hinweis */}
        {r.evaluation?.critique?.includes('Timeout') && r.syllogismus && (
          <div className="bg-amber-900/30 border border-amber-700/40 rounded px-2 py-1.5 text-xs text-amber-300">
            ⏱️ {r.evaluation.handlungsanweisung || 'Evaluator hat nicht rechtzeitig geantwortet. Syllogismus wird ohne Qualitätsprüfung angezeigt.'}
          </div>
        )}

        {/* Syllogismus */}
        {r.syllogismus && (
          <div className="space-y-2.5 pt-1">
            <SyllogismusField label="Obersatz (Norm)" value={r.syllogismus.obersatz} color="text-amber-400" quellen={r.syllogismus.quellen} onQuelleClick={onQuelleClick} />
            <SyllogismusField label="Untersatz (Subsumtion)" value={r.syllogismus.untersatz} color="text-blue-400" quellen={r.syllogismus.quellen} onQuelleClick={onQuelleClick} />
            <SyllogismusField label="Rechtsfolge (Konklusion)" value={r.syllogismus.rechtsfolge} color="text-emerald-400" quellen={r.syllogismus.quellen} onQuelleClick={onQuelleClick} />

            {r.syllogismus.schranken?.length > 0 && (
              <div>
                <span className="text-slate-500 text-[10px] font-bold uppercase tracking-wide">Schranken</span>
                <ul className="mt-0.5 list-disc list-inside text-slate-300 text-xs">
                  {r.syllogismus.schranken.map((s, i) => <li key={i}>{typeof s === 'string' ? s : [s.norm, s.beschreibung, s.geltung].filter(Boolean).join(' – ')}</li>)}
                </ul>
              </div>
            )}

            {r.syllogismus.quellen?.length > 0 && (
              <div>
                <span className="text-slate-500 text-[10px] font-bold uppercase tracking-wide">
                  Quellen
                  {r.verified_sources?.length > 0 && (
                    <span className="ml-1.5 text-emerald-500 normal-case font-normal">
                      ({r.verified_sources.filter(s => s.eid).length} verifiziert via Tool-Calls)
                    </span>
                  )}
                </span>
                <div className="space-y-1 mt-1">
                  {r.syllogismus.quellen.map((q, i) => {
                    if (typeof q === 'string') return <span key={i} className="block bg-slate-700 text-slate-300 px-2 py-1 rounded text-xs font-mono">{q}</span>;
                    // Derive eid from ELI if not provided separately
                    const effectiveEid = q.eid || q.eli?.match(/\/(art_\w+)$/)?.[1] || '';
                    const artLabel = effectiveEid
                      ? effectiveEid.replace(/^art_(\d+)([a-z]?).*$/, (_, n, s) => `Art. ${n}${s}`)
                      : (q.text?.slice(0, 30) || q.eli?.split('/').slice(-1)[0] || '?');
                    const lawSlug = q.eli?.replace(/\/art_\w+$/, '').split('/').slice(-3).join('/');
                    // Check if this quelle was verified by actual tool calls
                    const isVerified = r.verified_sources?.some(s => s.eid && s.eid === effectiveEid);
                    return (
                      <button key={i} onClick={() => onQuelleClick?.(q.eli, effectiveEid)}
                        className="w-full text-left bg-slate-700/50 hover:bg-slate-600/50 border border-slate-600/40 rounded px-2.5 py-1.5 group transition-colors">
                        <div className="flex items-center gap-2">
                          <span className="text-amber-400 text-xs font-bold">{artLabel}</span>
                          {isVerified && <span className="text-emerald-500 text-[10px]" title="Verifiziert durch Tool-Aufruf">✓</span>}
                          {lawSlug && <span className="text-slate-500 text-[10px] font-mono truncate">{lawSlug}</span>}
                          <span className="ml-auto text-slate-600 group-hover:text-blue-400 text-xs transition-colors">📖</span>
                        </div>
                        {q.text && <p className="text-slate-400 text-[10px] mt-0.5 leading-snug line-clamp-2">{q.text}</p>}
                      </button>
                    );
                  })}
                </div>
              </div>
            )}

            {r.syllogismus.geltungsstatus && (
              <p className="text-[10px] text-slate-500">Geltung: <span className="text-slate-400">{r.syllogismus.geltungsstatus}</span></p>
            )}
          </div>
        )}

        {/* Evaluation badges */}
        {r.evaluation?.bewertung && (
          <div className="flex flex-wrap gap-1.5 pt-1 border-t border-slate-700">
            {Object.entries(r.evaluation.bewertung).map(([k, v]) => (
              <span key={k} className={`px-2 py-0.5 rounded text-[10px] font-bold ${v ? 'bg-emerald-900/60 text-emerald-300' : 'bg-red-900/60 text-red-300'}`}>
                {k}: {v ? '✓' : '✗'}
              </span>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

function SyllogismusField({ label, value, color, quellen, onQuelleClick }) {
  if (!value) return null;

  const parts = useMemo(() => {
    if (!quellen?.length || !onQuelleClick) return [{ text: value }];

    // Build lookup: article number → quelle
    const lookup = {};
    for (const q of quellen) {
      if (typeof q === 'string') continue;
      const eid = q.eid || q.eli?.match(/\/(art_\w+)$/)?.[1] || '';
      if (!eid) continue;
      const m = eid.match(/^art_(\d+)([a-z]?)/);
      if (m) {
        const key = m[1] + (m[2] || '');
        if (!lookup[key]) lookup[key] = q;
      }
    }
    if (!Object.keys(lookup).length) return [{ text: value }];

    // Match "Art. 16", "Art. 16a", "Art. 16 Abs. 1" etc.
    const regex = /Art\.\s*(\d+)([a-z])?(?:\s+Abs\.\s*\d+)?/g;
    const result = [];
    let lastIndex = 0;
    let match;
    while ((match = regex.exec(value)) !== null) {
      const artKey = match[1] + (match[2] || '');
      const q = lookup[artKey];
      if (!q) continue;
      if (match.index > lastIndex) {
        result.push({ text: value.slice(lastIndex, match.index) });
      }
      result.push({ text: match[0], quelle: q });
      lastIndex = regex.lastIndex;
    }
    if (lastIndex === 0) return [{ text: value }];
    if (lastIndex < value.length) {
      result.push({ text: value.slice(lastIndex) });
    }
    return result;
  }, [value, quellen, onQuelleClick]);

  return (
    <div>
      <span className={`text-[10px] font-bold uppercase tracking-wide ${color || 'text-slate-500'}`}>{label}</span>
      <p className="text-slate-200 text-sm mt-0.5 leading-relaxed">
        {parts.map((p, i) =>
          p.quelle ? (
            <button key={i} onClick={() => onQuelleClick(p.quelle.eli, p.quelle.eid)}
              className="text-blue-400 hover:text-blue-300 underline decoration-dotted underline-offset-2 cursor-pointer inline">
              {p.text}
            </button>
          ) : (
            <span key={i}>{p.text}</span>
          )
        )}
      </p>
    </div>
  );
}

export default App;