import React, { useState, useRef, useEffect } from 'react';
import { Send, Loader2, Sparkles, Settings, LogOut, User, Shield, Terminal, X } from 'lucide-react';

const INITIAL_USERS = {
  'admin': { password: '3107', name: 'Administrator', isAdmin: true, isBanned: false, createdAt: '2024-01-01', lastLogin: null, kicks: 0 }
};

export default function AIChat() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [apiKey, setApiKey] = useState('');
  const [showSettings, setShowSettings] = useState(false);
  const [showCommandHelp, setShowCommandHelp] = useState(false);
  const [showRegister, setShowRegister] = useState(false);
  const [aiName, setAiName] = useState('Meine AI');
  const [currentUser, setCurrentUser] = useState(null);
  const [passwordInput, setPasswordInput] = useState('');
  const [usernameInput, setUsernameInput] = useState('');
  const [passwordError, setPasswordError] = useState(false);
  const [users, setUsers] = useState(INITIAL_USERS);
  const messagesEndRef = useRef(null);

  const [regUsername, setRegUsername] = useState('');
  const [regPassword, setRegPassword] = useState('');
  const [regName, setRegName] = useState('');
  const [regError, setRegError] = useState('');

  const scrollToBottom = () => messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });

  useEffect(() => scrollToBottom(), [messages]);

  const processCommand = (cmd) => {
    const parts = cmd.trim().split(' ');
    const command = parts[0].toLowerCase();
    const arg = parts[1]?.toLowerCase();

    if (command === '/help') {
      return { type: 'system', content: `🔧 Admin Commands:\n/kick [username] - Kickt Benutzer\n/ban [username] - Bannt Benutzer\n/unban [username] - Entbannt Benutzer\n/data [username] - Zeigt Benutzerdaten\n/list - Zeigt alle Benutzer\n/stats - Server-Statistiken` };
    }

    if (command === '/kick') {
      if (!arg) return { type: 'error', content: '❌ Verwendung: /kick [username]' };
      if (!users[arg]) return { type: 'error', content: `❌ Benutzer "${arg}" existiert nicht` };
      if (arg === 'admin' || arg === currentUser.username) return { type: 'error', content: '❌ Aktion nicht erlaubt' };
      
      setUsers(prev => ({ ...prev, [arg]: { ...prev[arg], kicks: (prev[arg].kicks || 0) + 1 } }));
      return { type: 'success', content: `✅ Benutzer "${users[arg].name}" (@${arg}) wurde gekickt` };
    }

    if (command === '/ban') {
      if (!arg) return { type: 'error', content: '❌ Verwendung: /ban [username]' };
      if (!users[arg]) return { type: 'error', content: `❌ Benutzer "${arg}" existiert nicht` };
      if (arg === 'admin' || arg === currentUser.username) return { type: 'error', content: '❌ Aktion nicht erlaubt' };
      
      setUsers(prev => ({ ...prev, [arg]: { ...prev[arg], isBanned: true } }));
      return { type: 'success', content: `🚫 Benutzer "${users[arg].name}" (@${arg}) wurde gebannt` };
    }

    if (command === '/unban') {
      if (!arg) return { type: 'error', content: '❌ Verwendung: /unban [username]' };
      if (!users[arg]) return { type: 'error', content: `❌ Benutzer "${arg}" existiert nicht` };
      
      setUsers(prev => ({ ...prev, [arg]: { ...prev[arg], isBanned: false } }));
      return { type: 'success', content: `✅ Benutzer "${users[arg].name}" (@${arg}) wurde entbannt` };
    }

    if (command === '/data') {
      if (!arg) return { type: 'error', content: '❌ Verwendung: /data [username]' };
      if (!users[arg]) return { type: 'error', content: `❌ Benutzer "${arg}" existiert nicht` };
      
      const u = users[arg];
      return { type: 'info', content: `📊 Daten von @${arg}:\n👤 Name: ${u.name}\n🔑 Passwort: ${u.password}\n👑 Admin: ${u.isAdmin ? 'Ja' : 'Nein'}\n🚫 Gebannt: ${u.isBanned ? 'Ja' : 'Nein'}\n📅 Erstellt: ${u.createdAt}\n🕐 Letzter Login: ${u.lastLogin || 'Noch nie'}\n⚠️ Kicks: ${u.kicks || 0}` };
    }

    if (command === '/list') {
      const list = Object.entries(users).map(([un, d]) => `${d.isAdmin ? '👑' : '👤'} ${d.name} (@${un}) ${d.isBanned ? '🚫' : '✅'}`).join('\n');
      return { type: 'info', content: `📋 Alle Benutzer (${Object.keys(users).length}):\n${list}` };
    }

    if (command === '/stats') {
      const total = Object.keys(users).length;
      const admins = Object.values(users).filter(u => u.isAdmin).length;
      const banned = Object.values(users).filter(u => u.isBanned).length;
      const totalKicks = Object.values(users).reduce((s, u) => s + (u.kicks || 0), 0);
      return { type: 'info', content: `📈 Server-Statistiken:\n👥 Gesamt: ${total}\n👑 Admins: ${admins}\n🚫 Gebannt: ${banned}\n⚠️ Kicks: ${totalKicks}\n💬 Nachrichten: ${messages.length}` };
    }

    return { type: 'error', content: '❌ Unbekannter Command. Nutze /help' };
  };

  const handleRegister = () => {
    const username = regUsername.trim().toLowerCase();
    const password = regPassword.trim();
    const name = regName.trim();
    
    if (!username || !password || !name) return setRegError('Bitte alle Felder ausfüllen!');
    if (username.length < 3) return setRegError('Benutzername mind. 3 Zeichen!');
    if (password.length < 4) return setRegError('Passwort mind. 4 Zeichen!');
    if (users[username]) return setRegError('Benutzername existiert bereits!');
    
    setUsers(prev => ({ ...prev, [username]: { password, name, isAdmin: false, isBanned: false, createdAt: new Date().toISOString().split('T')[0], lastLogin: null, kicks: 0 } }));
    alert(`✅ Account "${name}" erstellt!`);
    setShowRegister(false);
    setRegUsername(''); setRegPassword(''); setRegName(''); setRegError('');
  };

  const handleLogin = () => {
    const username = usernameInput.trim().toLowerCase();
    const password = passwordInput.trim();
    
    if (users[username]?.isBanned) { setPasswordError(true); alert('🚫 Account gebannt!'); return; }
    if (!users[username] || users[username].password !== password) { setPasswordError(true); return; }
    
    const now = new Date().toLocaleString('de-DE');
    setUsers(prev => ({ ...prev, [username]: { ...prev[username], lastLogin: now } }));
    setCurrentUser({ username, name: users[username].name, isAdmin: users[username].isAdmin });
    setPasswordError(false); setPasswordInput(''); setUsernameInput('');
  };

  const handleLogout = () => {
    setCurrentUser(null); setMessages([]); setPasswordInput(''); setUsernameInput(''); setPasswordError(false);
  };

  const sendMessage = async () => {
    if (!input.trim() || loading) return;

    if (input.startsWith('/') && currentUser.isAdmin) {
      const result = processCommand(input);
      setMessages(prev => [...prev, { role: 'system', type: result.type, content: result.content }]);
      setInput('');
      return;
    }

    if (!apiKey && !window.location.hostname.includes('claude.ai')) {
      alert('API-Key fehlt!'); setShowSettings(true); return;
    }

    const userMessage = { role: 'user', content: input };
    setMessages(prev => [...prev, userMessage]);
    setInput(''); setLoading(true);

    try {
      const headers = { 'Content-Type': 'application/json' };
      if (apiKey) { headers['x-api-key'] = apiKey; headers['anthropic-version'] = '2023-06-01'; }

      const response = await fetch('https://api.anthropic.com/v1/messages', {
        method: 'POST',
        headers,
        body: JSON.stringify({
          model: 'claude-sonnet-4-20250514',
          max_tokens: 1000,
          messages: [...messages, userMessage].filter(m => m.role !== 'system').map(m => ({ role: m.role, content: m.content }))
        })
      });

      if (!response.ok) throw new Error('API Fehler');
      const data = await response.json();
      if (data.content?.[0]) setMessages(prev => [...prev, { role: 'assistant', content: data.content[0].text }]);
    } catch (error) {
      setMessages(prev => [...prev, { role: 'assistant', content: `Fehler: ${error.message}` }]);
    } finally {
      setLoading(false);
    }
  };

  if (!currentUser) {
    return (
      <div className="flex items-center justify-center h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-4">
        <div className="bg-white p-8 rounded-2xl shadow-2xl max-w-md w-full">
          <div className="text-center mb-6">
            <div className="bg-gradient-to-r from-blue-500 to-indigo-600 p-4 rounded-full inline-block mb-4">
              <Sparkles className="text-white" size={48} />
            </div>
            <h1 className="text-3xl font-bold text-gray-800 mb-2">{aiName}</h1>
            <p className="text-gray-500">{showRegister ? 'Registrieren' : 'Anmelden'}</p>
          </div>
          
          {!showRegister ? (
            <>
              <div className="space-y-4">
                <input type="text" value={usernameInput} onChange={e => { setUsernameInput(e.target.value); setPasswordError(false); }} placeholder="Benutzername" className="w-full px-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500" />
                <input type="password" value={passwordInput} onChange={e => { setPasswordInput(e.target.value); setPasswordError(false); }} placeholder="Passwort" className={`w-full px-4 py-3 border rounded-lg focus:outline-none focus:ring-2 ${passwordError ? 'border-red-500' : 'border-gray-300'}`} />
                {passwordError && <p className="text-red-500 text-sm">❌ Falsche Anmeldedaten!</p>}
                <button onClick={handleLogin} className="w-full bg-gradient-to-r from-blue-500 to-indigo-600 text-white py-3 rounded-lg hover:from-blue-600 hover:to-indigo-700 font-medium">Anmelden</button>
              </div>
              <button onClick={() => setShowRegister(true)} className="w-full mt-3 bg-green-50 text-green-600 py-3 rounded-lg hover:bg-green-100 font-medium">Account erstellen</button>
              <div className="mt-6 p-4 bg-gray-50 rounded-lg text-xs text-gray-500">
                <p className="font-semibold mb-2">Test-Login:</p>
                <p>👤 admin / 3107 ⭐</p>
              </div>
            </>
          ) : (
            <>
              <div className="space-y-4">
                <input type="text" value={regUsername} onChange={e => { setRegUsername(e.target.value); setRegError(''); }} placeholder="Benutzername (mind. 3 Zeichen)" className="w-full px-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500" />
                <input type="text" value={regName} onChange={e => { setRegName(e.target.value); setRegError(''); }} placeholder="Anzeigename" className="w-full px-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500" />
                <input type="password" value={regPassword} onChange={e => { setRegPassword(e.target.value); setRegError(''); }} placeholder="Passwort (mind. 4 Zeichen)" className="w-full px-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500" />
                {regError && <p className="text-red-500 text-sm">❌ {regError}</p>}
                <button type="button" onClick={handleRegister} className="w-full bg-gradient-to-r from-green-500 to-green-600 text-white py-3 rounded-lg hover:from-green-600 hover:to-green-700 font-medium">Registrieren</button>
              </div>
              <button onClick={() => { setShowRegister(false); setRegError(''); }} className="w-full mt-3 text-gray-600 py-3 rounded-lg hover:bg-gray-100">Zurück</button>
            </>
          )}
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="bg-white shadow-md p-4 flex items-center justify-between flex-wrap gap-2">
        <div className="flex items-center gap-3">
          <div className="bg-gradient-to-r from-blue-500 to-indigo-600 p-2 rounded-lg"><Sparkles className="text-white" size={24} /></div>
          <div><h1 className="text-2xl font-bold text-gray-800">{aiName}</h1><p className="text-sm text-gray-500">Claude AI</p></div>
        </div>
        <div className="flex items-center gap-2 flex-wrap">
          <div className="flex items-center gap-2 px-3 py-2 bg-gray-100 rounded-lg">
            {currentUser.isAdmin && <Shield size={16} className="text-red-600" />}
            <User size={16} className="text-gray-600" />
            <span className="text-sm font-medium">{currentUser.name}</span>
          </div>
          {currentUser.isAdmin && <button onClick={() => setShowCommandHelp(!showCommandHelp)} className="px-4 py-2 bg-purple-50 text-purple-600 hover:bg-purple-100 rounded-lg flex items-center gap-2"><Terminal size={18} />Commands</button>}
          <button onClick={() => setMessages([])} className="px-4 py-2 text-gray-600 hover:bg-gray-100 rounded-lg">Löschen</button>
          <button onClick={() => setShowSettings(!showSettings)} className="p-2 hover:bg-gray-100 rounded-lg"><Settings size={20} /></button>
          <button onClick={handleLogout} className="p-2 hover:bg-red-50 rounded-lg text-red-600"><LogOut size={20} /></button>
        </div>
      </div>

      {showCommandHelp && currentUser.isAdmin && (
        <div className="bg-purple-50 border-b p-4">
          <div className="max-w-4xl mx-auto">
            <div className="flex justify-between mb-3"><h3 className="font-semibold flex items-center gap-2"><Terminal className="text-purple-600" />Admin Commands</h3><button onClick={() => setShowCommandHelp(false)}><X size={20} /></button></div>
            <div className="bg-white p-4 rounded-lg font-mono text-sm space-y-1">
              <p><span className="text-purple-600">/help</span> - Alle Commands</p>
              <p><span className="text-purple-600">/kick [user]</span> - Benutzer kicken</p>
              <p><span className="text-purple-600">/ban [user]</span> - Benutzer bannen</p>
              <p><span className="text-purple-600">/unban [user]</span> - Benutzer entbannen</p>
              <p><span className="text-purple-600">/data [user]</span> - Benutzerdaten anzeigen</p>
              <p><span className="text-purple-600">/list</span> - Alle Benutzer</p>
              <p><span className="text-purple-600">/stats</span> - Statistiken</p>
            </div>
          </div>
        </div>
      )}

      {showSettings && (
        <div className="bg-yellow-50 border-b p-4">
          <div className="max-w-4xl mx-auto space-y-4">
            <div><h3 className="font-semibold mb-2">AI Name</h3><input type="text" value={aiName} onChange={e => setAiName(e.target.value)} className="w-full px-4 py-2 border rounded-lg" /></div>
            <div><h3 className="font-semibold mb-2">API Key</h3><input type="password" value={apiKey} onChange={e => setApiKey(e.target.value)} placeholder="sk-ant-..." className="w-full px-4 py-2 border rounded-lg" /></div>
          </div>
        </div>
      )}

      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 && (
          <div className="text-center mt-20">
            <div className="inline-block bg-white p-6 rounded-2xl shadow-lg">
              <Sparkles className="mx-auto mb-4 text-indigo-500" size={48} />
              <h2 className="text-xl font-semibold text-gray-700 mb-2">Willkommen, {currentUser.name}! {currentUser.isAdmin && '👑'}</h2>
              <p className="text-gray-500">Starte eine Unterhaltung oder nutze Admin-Commands</p>
            </div>
          </div>
        )}

        {messages.map((msg, i) => (
          <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div className={`max-w-xl px-4 py-3 rounded-2xl ${
              msg.role === 'user' ? 'bg-gradient-to-r from-blue-500 to-indigo-600 text-white' : 
              msg.role === 'system' ? (msg.type === 'error' ? 'bg-red-100 text-red-800' : msg.type === 'success' ? 'bg-green-100 text-green-800' : 'bg-blue-100 text-blue-800') :
              'bg-white text-gray-800 shadow-md'
            }`}>
              <p className="whitespace-pre-wrap">{msg.content}</p>
            </div>
          </div>
        ))}

        {loading && <div className="flex justify-start"><div className="bg-white px-4 py-3 rounded-2xl shadow-md"><Loader2 className="animate-spin text-indigo-500" size={20} /></div></div>}
        <div ref={messagesEndRef} />
      </div>

      <div className="bg-white border-t p-4">
        <div className="max-w-4xl mx-auto flex gap-2">
          <textarea value={input} onChange={e => setInput(e.target.value)} onKeyPress={e => e.key === 'Enter' && !e.shiftKey && (e.preventDefault(), sendMessage())} placeholder={currentUser.isAdmin ? "Nachricht oder /command..." : "Nachricht..."} className="flex-1 resize-none border rounded-xl px-4 py-3 focus:outline-none focus:ring-2 focus:ring-indigo-500" rows="1" disabled={loading} />
          <button onClick={sendMessage} disabled={loading || !input.trim()} className="bg-gradient-to-r from-blue-500 to-indigo-600 text-white px-6 py-3 rounded-xl hover:from-blue-600 hover:to-indigo-700 disabled:opacity-50 flex items-center gap-2 font-medium shadow-lg">
            {loading ? <Loader2 className="animate-spin" size={20} /> : <Send size={20} />}
          </button>
        </div>
      </div>
    </div>
  );
}