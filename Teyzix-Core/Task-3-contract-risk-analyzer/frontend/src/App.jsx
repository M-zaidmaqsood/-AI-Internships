import React, { useState, useEffect, useRef } from 'react';
import { 
  ShieldAlert, 
  UploadCloud, 
  Download, 
  User, 
  Lock, 
  Settings, 
  Activity, 
  FileText, 
  CheckCircle, 
  MessageSquare, 
  Send, 
  Search, 
  Trash2, 
  ChevronDown, 
  ChevronUp, 
  ArrowLeft,
  Mail,
  UserCheck,
  AlertTriangle,
  Terminal,
  LogOut,
  RefreshCw
} from 'lucide-react';

export default function App() {
  // Navigation & Auth States
  const [token, setToken] = useState(localStorage.getItem('token') || '');
  const [user, setUser] = useState(null);
  const [view, setView] = useState('auth'); // auth, dashboard, detail, admin
  const [authMode, setAuthMode] = useState('login'); // login, register
  
  // Auth Form Input
  const [email, setEmail] = useState('');
  const [fullName, setFullName] = useState('');
  const [password, setPassword] = useState('');
  const [authError, setAuthError] = useState('');
  
  // Dashboard & Upload States
  const [documents, setDocuments] = useState([]);
  const [uploadError, setUploadError] = useState('');
  const [uploading, setUploading] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  
  // Document Detail States
  const [selectedDoc, setSelectedDoc] = useState(null);
  const [analysis, setAnalysis] = useState(null);
  const [riskFlags, setRiskFlags] = useState([]);
  const [detailTab, setDetailTab] = useState('risks'); // risks, chat
  const [activeRiskIndex, setActiveRiskIndex] = useState(null);
  const [analyzing, setAnalyzing] = useState(false);

  // Chat States
  const [chatMessages, setChatMessages] = useState([]);
  const [chatInput, setChatInput] = useState('');
  const [chatLoading, setChatLoading] = useState(false);
  const chatBottomRef = useRef(null);

  // Admin States
  const [adminStats, setAdminStats] = useState(null);
  const [adminUsers, setAdminUsers] = useState([]);
  const [adminDocs, setAdminDocs] = useState([]);
  const [adminLogs, setAdminLogs] = useState('');
  const [adminLogsLoading, setAdminLogsLoading] = useState(false);

  // Global Messages
  const [notification, setNotification] = useState({ text: '', type: '' }); // type: success, error

  // Drag and Drop State
  const [dragActive, setDragActive] = useState(false);

  // Show visual notification helper
  const showNotification = (text, type = 'success') => {
    setNotification({ text, type });
    setTimeout(() => setNotification({ text: '', type: '' }), 5000);
  };

  // Check token on startup
  useEffect(() => {
    if (token) {
      localStorage.setItem('token', token);
      fetchUserProfile();
    } else {
      localStorage.removeItem('token');
      setUser(null);
      setView('auth');
    }
  }, [token]);

  // Fetch Current User Profile
  const fetchUserProfile = async () => {
    try {
      const res = await fetch('/auth/me', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setUser(data);
        setView('dashboard');
        fetchDocuments();
      } else {
        setToken('');
      }
    } catch (err) {
      console.error(err);
      setToken('');
    }
  };

  // Fetch Documents
  const fetchDocuments = async () => {
    if (!token) return;
    try {
      const res = await fetch('/documents', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        // Sort documents by newest first
        setDocuments(data.sort((a, b) => new Date(b.created_at) - new Date(a.created_at)));
      }
    } catch (err) {
      console.error(err);
    }
  };

  // Handle Auth submission
  const handleAuth = async (e) => {
    e.preventDefault();
    setAuthError('');
    const url = authMode === 'login' ? '/auth/login' : '/auth/register';
    
    try {
      let body;
      let headers = {};
      
      if (authMode === 'login') {
        // OAuth2PasswordRequestForm expects urlencoded form body
        const form = new URLSearchParams();
        form.append('username', email);
        form.append('password', password);
        body = form;
        headers['Content-Type'] = 'application/x-www-form-urlencoded';
      } else {
        body = JSON.stringify({ email, full_name: fullName, password });
        headers['Content-Type'] = 'application/json';
      }

      const res = await fetch(url, { method: 'POST', headers, body });
      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.detail || 'Authentication failed');
      }

      if (authMode === 'login') {
        setToken(data.access_token);
        showNotification('Successfully logged in.');
      } else {
        showNotification('Registration successful! Please login.');
        setAuthMode('login');
        setPassword('');
      }
    } catch (err) {
      setAuthError(err.message);
    }
  };

  // Handle Log Out
  const handleLogout = () => {
    setToken('');
    showNotification('Logged out successfully.');
  };

  // Document Drag & Drop handlers
  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      uploadFile(e.dataTransfer.files[0]);
    }
  };

  const handleFileSelect = (e) => {
    if (e.target.files && e.target.files[0]) {
      uploadFile(e.target.files[0]);
    }
  };

  // Upload File
  const uploadFile = async (file) => {
    const ext = file.name.substring(file.name.lastIndexOf('.')).toLowerCase();
    if (!['.pdf', '.docx', '.txt'].includes(ext)) {
      setUploadError('Only PDF, DOCX, and TXT files are supported.');
      return;
    }
    
    setUploadError('');
    setUploading(true);
    
    const formData = new FormData();
    formData.append('file', file);
    
    try {
      const res = await fetch('/documents/upload', {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` },
        body: formData
      });
      
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Upload failed');
      
      showNotification('Document uploaded successfully.');
      fetchDocuments();
    } catch (err) {
      setUploadError(err.message);
    } finally {
      setUploading(false);
    }
  };

  // Delete Document
  const handleDeleteDoc = async (id, e) => {
    e.stopPropagation();
    if (!confirm('Are you sure you want to delete this document?')) return;
    
    try {
      const res = await fetch(`/documents/${id}`, {
        method: 'DELETE',
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        showNotification('Document deleted successfully.');
        if (selectedDoc && selectedDoc.id === id) {
          setView('dashboard');
          setSelectedDoc(null);
        }
        fetchDocuments();
      } else {
        const data = await res.json();
        alert(data.detail || 'Failed to delete');
      }
    } catch (err) {
      console.error(err);
    }
  };

  // Load Document Details & Analysis
  const handleViewDoc = async (doc) => {
    setSelectedDoc(doc);
    setAnalysis(null);
    setRiskFlags([]);
    setChatMessages([]);
    setDetailTab('risks');
    setView('detail');
    
    if (doc.status === 'analyzed') {
      fetchAnalysis(doc.id);
    }
  };

  const fetchAnalysis = async (docId) => {
    try {
      const res = await fetch(`/documents/${docId}/analysis`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setAnalysis(data);
        setRiskFlags(data.risk_flags || []);
      }
    } catch (err) {
      console.error(err);
    }
  };

  // Run AI analysis
  const runAnalysis = async (docId) => {
    setAnalyzing(true);
    showNotification('AI analysis started. This may take up to 30 seconds...', 'info');
    try {
      const res = await fetch(`/documents/${docId}/analyze`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const data = await res.json();
      if (res.ok) {
        showNotification('Contract analyzed successfully!');
        setAnalysis(data);
        setRiskFlags(data.risk_flags || []);
        // update status in documents list
        setDocuments(documents.map(d => d.id === docId ? { ...d, status: 'analyzed' } : d));
        setSelectedDoc({ ...selectedDoc, status: 'analyzed' });
      } else {
        throw new Error(data.detail || 'Analysis failed');
      }
    } catch (err) {
      showNotification(err.message, 'error');
      // update status in documents list
      setDocuments(documents.map(d => d.id === docId ? { ...d, status: 'failed' } : d));
      setSelectedDoc({ ...selectedDoc, status: 'failed' });
    } finally {
      setAnalyzing(false);
    }
  };

  // RAG Q&A chat message submission
  const handleSendChat = async (e) => {
    e.preventDefault();
    if (!chatInput.trim() || chatLoading) return;
    
    const userMsg = chatInput.trim();
    setChatInput('');
    setChatMessages(prev => [...prev, { text: userMsg, sender: 'user' }]);
    setChatLoading(true);

    // Scroll to bottom
    setTimeout(() => chatBottomRef.current?.scrollIntoView({ behavior: 'smooth' }), 50);
    
    try {
      const res = await fetch(`/documents/${selectedDoc.id}/ask`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ question: userMsg })
      });
      
      const data = await res.json();
      if (res.ok) {
        setChatMessages(prev => [...prev, { 
          text: data.answer, 
          sender: 'assistant',
          sources: data.sources 
        }]);
      } else {
        throw new Error(data.detail || 'Failed to get answer');
      }
    } catch (err) {
      setChatMessages(prev => [...prev, { 
        text: `Error: ${err.message}`, 
        sender: 'assistant',
        isError: true 
      }]);
    } finally {
      setChatLoading(false);
      setTimeout(() => chatBottomRef.current?.scrollIntoView({ behavior: 'smooth' }), 50);
    }
  };

  // Download Report trigger
  const triggerReportDownload = (format) => {
    if (!selectedDoc) return;
    const url = `/documents/${selectedDoc.id}/report?format=${format}`;
    
    // Call using window fetch to include auth headers, then convert to blob
    fetch(url, {
      headers: { 'Authorization': `Bearer ${token}` }
    })
    .then(res => {
      if (!res.ok) throw new Error('Failed to generate report');
      return res.blob();
    })
    .then(blob => {
      const downloadUrl = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = downloadUrl;
      a.download = `report_${selectedDoc.filename.split('.')[0]}.${format}`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(downloadUrl);
      showNotification(`Downloaded ${format.toUpperCase()} report.`);
    })
    .catch(err => {
      console.error(err);
      alert('Error downloading report: ' + err.message);
    });
  };

  // Admin Section Actions
  const handleEnterAdmin = () => {
    setView('admin');
    fetchAdminStats();
    fetchAdminLogs();
  };

  const fetchAdminStats = async () => {
    try {
      const res = await fetch('/admin/stats', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setAdminStats(data);
      }
      
      // Also fetch users
      const usersRes = await fetch('/admin/users', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (usersRes.ok) {
        const usersData = await usersRes.json();
        setAdminUsers(usersData);
      }

      // Also fetch documents platform-wide
      const docsRes = await fetch('/admin/documents', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (docsRes.ok) {
        const docsData = await docsRes.json();
        setAdminDocs(docsData);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const fetchAdminLogs = async () => {
    setAdminLogsLoading(true);
    try {
      const res = await fetch('/admin/logs', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setAdminLogs(data.logs);
      }
    } catch (err) {
      console.error(err);
      setAdminLogs('Failed to load logs.');
    } finally {
      setAdminLogsLoading(false);
    }
  };

  // Filter documents in search
  const filteredDocs = documents.filter(doc => 
    doc.filename.toLowerCase().includes(searchQuery.toLowerCase())
  );

  // Compute stats metrics
  const totalDocs = documents.length;
  const analyzedDocs = documents.filter(d => d.status === 'analyzed');
  const avgRiskScore = analyzedDocs.length > 0 
    ? (analyzedDocs.reduce((acc, d) => acc + (d.analysis?.compliance_score || 0), 0) / analyzedDocs.length).toFixed(1)
    : 'N/A';
  const highRiskDocs = documents.filter(d => d.analysis?.overall_risk_level === 'high' || d.analysis?.overall_risk_level === 'critical').length;

  return (
    <div className="app-container">
      {/* Toast Notification */}
      {notification.text && (
        <div style={{
          position: 'fixed',
          top: '20px',
          right: '20px',
          backgroundColor: notification.type === 'error' ? 'var(--danger)' : (notification.type === 'info' ? 'var(--primary)' : 'var(--success)'),
          color: 'white',
          padding: '12px 24px',
          borderRadius: 'var(--radius-sm)',
          boxShadow: 'var(--shadow-lg)',
          zIndex: 9999,
          animation: 'slideUp 0.3s ease-out',
          fontSize: '14px',
          fontWeight: 600,
          display: 'flex',
          alignItems: 'center',
          gap: '8px'
        }}>
          <ShieldAlert size={16} />
          {notification.text}
        </div>
      )}

      {/* Header (hidden in Auth view) */}
      {view !== 'auth' && (
        <header className="header">
          <div className="brand" style={{ cursor: 'pointer' }} onClick={() => setView('dashboard')}>
            <ShieldAlert size={26} color="#818cf8" />
            <span>TEYZIX RISK SHIELD</span>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '20px' }}>
            {user?.role === 'admin' && (
              <button 
                onClick={view === 'admin' ? () => setView('dashboard') : handleEnterAdmin}
                className="btn btn-secondary"
                style={{ padding: '8px 16px', fontSize: '13px' }}
              >
                {view === 'admin' ? 'Dashboard' : 'Admin Panel'}
              </button>
            )}
            
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              <div style={{
                width: '32px',
                height: '32px',
                borderRadius: '50%',
                background: 'linear-gradient(135deg, #818cf8 0%, #c084fc 100%)',
                display: 'flex',
                alignItems: 'center',
                justifycontent: 'center',
                color: 'white',
                fontWeight: 'bold',
                fontSize: '14px'
              }}>
                {user?.full_name?.charAt(0).toUpperCase()}
              </div>
              <span style={{ fontSize: '14px', color: 'var(--text-main)', fontWeight: 500 }}>
                {user?.full_name}
              </span>
            </div>

            <button 
              onClick={handleLogout}
              className="btn btn-secondary" 
              style={{ padding: '8px 12px', display: 'flex', alignItems: 'center', gap: '6px' }}
              title="Logout"
            >
              <LogOut size={16} />
              <span style={{ fontSize: '13px' }}>Logout</span>
            </button>
          </div>
        </header>
      )}

      {/* Main Body */}
      {view === 'auth' ? (
        <div className="auth-wrapper">
          <div className="auth-card">
            <div style={{ marginBottom: '30px' }}>
              <div style={{ display: 'flex', justifyContent: 'center', marginBottom: '15px' }}>
                <ShieldAlert size={48} color="#818cf8" style={{ filter: 'drop-shadow(0 0 10px rgba(99, 102, 241, 0.4))' }} />
              </div>
              <h2 style={{ fontFamily: 'var(--font-display)', fontSize: '26px', fontWeight: 800, marginBottom: '6px' }}>
                Teyzix Risk Shield
              </h2>
              <p style={{ color: 'var(--text-muted)', fontSize: '14px' }}>
                AI-Powered Legal Document Risk Analyzer & Q&A
              </p>
            </div>

            <form onSubmit={handleAuth}>
              {authMode === 'register' && (
                <div className="form-group">
                  <label className="form-label">Full Name</label>
                  <div style={{ position: 'relative' }}>
                    <User size={16} style={{ position: 'absolute', left: '14px', top: '15px', color: 'var(--text-muted)' }} />
                    <input 
                      type="text" 
                      required 
                      className="form-input" 
                      placeholder="John Doe" 
                      style={{ paddingLeft: '42px' }}
                      value={fullName}
                      onChange={(e) => setFullName(e.target.value)}
                    />
                  </div>
                </div>
              )}

              <div className="form-group">
                <label className="form-label">Email Address</label>
                <div style={{ position: 'relative' }}>
                  <Mail size={16} style={{ position: 'absolute', left: '14px', top: '15px', color: 'var(--text-muted)' }} />
                  <input 
                    type="email" 
                    required 
                    className="form-input" 
                    placeholder="you@example.com" 
                    style={{ paddingLeft: '42px' }}
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                  />
                </div>
              </div>

              <div className="form-group">
                <label className="form-label">Password</label>
                <div style={{ position: 'relative' }}>
                  <Lock size={16} style={{ position: 'absolute', left: '14px', top: '15px', color: 'var(--text-muted)' }} />
                  <input 
                    type="password" 
                    required 
                    className="form-input" 
                    placeholder="••••••••" 
                    style={{ paddingLeft: '42px' }}
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                  />
                </div>
              </div>

              {authError && (
                <div style={{ color: 'var(--danger)', fontSize: '13px', margin: '15px 0', textAlign: 'left', display: 'flex', gap: '6px', alignItems: 'center' }}>
                  <AlertTriangle size={14} />
                  <span>{authError}</span>
                </div>
              )}

              <button type="submit" className="btn btn-primary" style={{ width: '100%', padding: '14px', marginTop: '10px' }}>
                {authMode === 'login' ? 'Access Account' : 'Register Account'}
              </button>
            </form>

            <div style={{ marginTop: '25px', fontSize: '13px', color: 'var(--text-muted)' }}>
              {authMode === 'login' ? (
                <>
                  Don't have an account?{' '}
                  <span 
                    onClick={() => { setAuthMode('register'); setAuthError(''); }}
                    style={{ color: 'var(--primary)', cursor: 'pointer', fontWeight: 600 }}
                  >
                    Create Account
                  </span>
                </>
              ) : (
                <>
                  Already have an account?{' '}
                  <span 
                    onClick={() => { setAuthMode('login'); setAuthError(''); }}
                    style={{ color: 'var(--primary)', cursor: 'pointer', fontWeight: 600 }}
                  >
                    Sign In
                  </span>
                </>
              )}
            </div>
          </div>
        </div>
      ) : view === 'dashboard' ? (
        <main className="main-content">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '30px' }}>
            <div>
              <h1 style={{ fontFamily: 'var(--font-display)', fontSize: '28px', fontWeight: 800, marginBottom: '4px' }}>
                Document Command Dashboard
              </h1>
              <p style={{ color: 'var(--text-muted)', fontSize: '14px' }}>
                Upload, analyze, and inspect your legal contracts.
              </p>
            </div>
          </div>

          {/* Stats Bar */}
          <div className="metrics-grid">
            <div className="glass-card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <div>
                  <p style={{ color: 'var(--text-muted)', fontSize: '12px', textTransform: 'uppercase', fontWeight: 600, letterSpacing: '0.05em' }}>
                    Total Documents
                  </p>
                  <p style={{ fontSize: '32px', fontFamily: 'var(--font-display)', fontWeight: 700, marginTop: '8px' }}>
                    {totalDocs}
                  </p>
                </div>
                <div style={{ padding: '8px', borderRadius: 'var(--radius-sm)', backgroundColor: 'rgba(99, 102, 241, 0.1)', color: 'var(--primary)' }}>
                  <FileText size={20} />
                </div>
              </div>
            </div>

            <div className="glass-card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <div>
                  <p style={{ color: 'var(--text-muted)', fontSize: '12px', textTransform: 'uppercase', fontWeight: 600, letterSpacing: '0.05em' }}>
                    Average Compliance Score
                  </p>
                  <p style={{ fontSize: '32px', fontFamily: 'var(--font-display)', fontWeight: 700, marginTop: '8px', color: avgRiskScore !== 'N/A' ? 'var(--success)' : 'inherit' }}>
                    {avgRiskScore !== 'N/A' ? `${avgRiskScore}%` : 'N/A'}
                  </p>
                </div>
                <div style={{ padding: '8px', borderRadius: 'var(--radius-sm)', backgroundColor: 'rgba(16, 185, 129, 0.1)', color: 'var(--success)' }}>
                  <Activity size={20} />
                </div>
              </div>
            </div>

            <div className="glass-card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <div>
                  <p style={{ color: 'var(--text-muted)', fontSize: '12px', textTransform: 'uppercase', fontWeight: 600, letterSpacing: '0.05em' }}>
                    High/Critical Risk Files
                  </p>
                  <p style={{ fontSize: '32px', fontFamily: 'var(--font-display)', fontWeight: 700, marginTop: '8px', color: highRiskDocs > 0 ? 'var(--danger)' : 'inherit' }}>
                    {highRiskDocs}
                  </p>
                </div>
                <div style={{ padding: '8px', borderRadius: 'var(--radius-sm)', backgroundColor: 'rgba(239, 68, 68, 0.1)', color: 'var(--danger)' }}>
                  <ShieldAlert size={20} />
                </div>
              </div>
            </div>
          </div>

          {/* Main Layout Area */}
          <div className="dashboard-layout">
            {/* Left side: Upload & Document list */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '30px' }}>
              
              {/* Drag and Drop Upload */}
              <div className="glass-card">
                <h3 style={{ fontSize: '16px', fontWeight: 600, marginBottom: '15px' }}>Upload New Contract</h3>
                <div 
                  className={`upload-zone ${dragActive ? 'drag-active' : ''}`}
                  onDragEnter={handleDrag}
                  onDragOver={handleDrag}
                  onDragLeave={handleDrag}
                  onDrop={handleDrop}
                  onClick={() => document.getElementById('file-upload-input').click()}
                >
                  <input 
                    type="file" 
                    id="file-upload-input" 
                    style={{ display: 'none' }} 
                    accept=".pdf,.docx,.txt"
                    onChange={handleFileSelect}
                  />
                  <UploadCloud size={44} color="#818cf8" style={{ animation: uploading ? 'pulse 1.5s infinite' : 'none' }} />
                  <div>
                    <p style={{ fontSize: '14px', fontWeight: 500 }}>
                      {uploading ? 'Uploading contract...' : 'Drag and drop your file here, or click to browse'}
                    </p>
                    <p style={{ fontSize: '12px', color: 'var(--text-muted)', marginTop: '4px' }}>
                      Supports PDF, DOCX, and TXT (Max 20MB)
                    </p>
                  </div>
                </div>
                {uploadError && (
                  <p style={{ color: 'var(--danger)', fontSize: '13px', marginTop: '10px' }}>
                    {uploadError}
                  </p>
                )}
              </div>

              {/* Documents List */}
              <div className="glass-card">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
                  <h3 style={{ fontSize: '16px', fontWeight: 600 }}>Your Documents</h3>
                  
                  {/* Search Bar */}
                  <div style={{ position: 'relative', width: '220px' }}>
                    <Search size={14} style={{ position: 'absolute', left: '10px', top: '10px', color: 'var(--text-muted)' }} />
                    <input 
                      type="text" 
                      className="form-input" 
                      placeholder="Search files..." 
                      style={{ padding: '6px 12px 6px 30px', fontSize: '12px' }}
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                    />
                  </div>
                </div>

                {filteredDocs.length === 0 ? (
                  <div style={{ textAlign: 'center', padding: '40px', color: 'var(--text-muted)' }}>
                    <FileText size={32} style={{ marginBottom: '10px', opacity: 0.5 }} />
                    <p style={{ fontSize: '14px' }}>No documents found.</p>
                  </div>
                ) : (
                  <div style={{ overflowX: 'auto' }}>
                    <table className="custom-table">
                      <thead>
                        <tr>
                          <th>Filename</th>
                          <th>Uploaded</th>
                          <th>Status</th>
                          <th style={{ textAlign: 'right' }}>Actions</th>
                        </tr>
                      </thead>
                      <tbody>
                        {filteredDocs.map(doc => (
                          <tr 
                            key={doc.id} 
                            style={{ cursor: 'pointer' }}
                            onClick={() => handleViewDoc(doc)}
                          >
                            <td style={{ fontWeight: 500, color: 'var(--text-main)' }}>{doc.filename}</td>
                            <td style={{ color: 'var(--text-muted)', fontSize: '13px' }}>
                              {new Date(doc.created_at).toLocaleDateString()}
                            </td>
                            <td>
                              <span style={{
                                display: 'inline-flex',
                                alignItems: 'center',
                                padding: '3px 8px',
                                borderRadius: '4px',
                                fontSize: '11px',
                                fontWeight: 600,
                                textTransform: 'uppercase',
                                backgroundColor: doc.status === 'analyzed' ? 'var(--success-glow)' : (doc.status === 'failed' ? 'var(--danger-glow)' : 'rgba(99, 102, 241, 0.1)'),
                                color: doc.status === 'analyzed' ? 'var(--success)' : (doc.status === 'failed' ? 'var(--danger)' : 'var(--primary)'),
                                border: `1px solid ${doc.status === 'analyzed' ? 'rgba(16, 185, 129, 0.2)' : (doc.status === 'failed' ? 'rgba(239, 68, 68, 0.2)' : 'rgba(99, 102, 241, 0.2)')}`
                              }}>
                                {doc.status}
                              </span>
                            </td>
                            <td style={{ textAlign: 'right' }}>
                              <button 
                                className="btn btn-secondary"
                                style={{ padding: '6px 10px', marginRight: '8px', fontSize: '12px' }}
                                onClick={(e) => { e.stopPropagation(); handleViewDoc(doc); }}
                              >
                                View
                              </button>
                              <button 
                                className="btn btn-secondary"
                                style={{ padding: '6px', color: 'var(--danger)' }}
                                onClick={(e) => handleDeleteDoc(doc.id, e)}
                              >
                                <Trash2 size={14} />
                              </button>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </div>
            </div>

            {/* Right side: App Guidelines & Tips */}
            <div>
              <div className="glass-card" style={{ height: '100%' }}>
                <h3 style={{ fontSize: '16px', fontWeight: 600, marginBottom: '20px' }}>Risk Engine Quick Tips</h3>
                
                <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
                  <div style={{ display: 'flex', gap: '15px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', width: '32px', height: '32px', borderRadius: '50%', backgroundColor: 'rgba(99, 102, 241, 0.1)', color: 'var(--primary)', flexShrink: 0 }}>
                      1
                    </div>
                    <div>
                      <h4 style={{ fontSize: '14px', fontWeight: 600, marginBottom: '4px' }}>Upload Contracts</h4>
                      <p style={{ fontSize: '13px', color: 'var(--text-muted)', lineHeight: '1.4' }}>
                        Drag and drop your PDF, DOCX, or TXT agreements. Our engine extracts all key clauses automatically.
                      </p>
                    </div>
                  </div>

                  <div style={{ display: 'flex', gap: '15px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', width: '32px', height: '32px', borderRadius: '50%', backgroundColor: 'rgba(16, 185, 129, 0.1)', color: 'var(--success)', flexShrink: 0 }}>
                      2
                    </div>
                    <div>
                      <h4 style={{ fontSize: '14px', fontWeight: 600, marginBottom: '4px' }}>Trigger Risk Analysis</h4>
                      <p style={{ fontSize: '13px', color: 'var(--text-muted)', lineHeight: '1.4' }}>
                        Open the file and click "Run AI Analysis". The LLM scans the text for missing clauses, liability thresholds, and legal flags.
                      </p>
                    </div>
                  </div>

                  <div style={{ display: 'flex', gap: '15px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', width: '32px', height: '32px', borderRadius: '50%', backgroundColor: 'rgba(245, 158, 11, 0.1)', color: 'var(--warning)', flexShrink: 0 }}>
                      3
                    </div>
                    <div>
                      <h4 style={{ fontSize: '14px', fontWeight: 600, marginBottom: '4px' }}>Ask Questions (RAG)</h4>
                      <p style={{ fontSize: '13px', color: 'var(--text-muted)', lineHeight: '1.4' }}>
                        Use the chat tab to ask questions like "What are the payment terms?" and get precise answers backed by citations.
                      </p>
                    </div>
                  </div>

                  <div style={{ display: 'flex', gap: '15px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', width: '32px', height: '32px', borderRadius: '50%', backgroundColor: 'rgba(239, 68, 68, 0.1)', color: 'var(--danger)', flexShrink: 0 }}>
                      4
                    </div>
                    <div>
                      <h4 style={{ fontSize: '14px', fontWeight: 600, marginBottom: '4px' }}>Export Audit Reports</h4>
                      <p style={{ fontSize: '13px', color: 'var(--text-muted)', lineHeight: '1.4' }}>
                        Export your compliance summaries and flagged clauses to PDF or Word documents for sharing with legal counsel.
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </main>
      ) : view === 'detail' ? (
        <main className="main-content" style={{ paddingBottom: '0' }}>
          {/* Document detail header */}
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
            <button 
              onClick={() => { setView('dashboard'); fetchDocuments(); }}
              className="btn btn-secondary"
              style={{ padding: '8px 16px', display: 'flex', alignItems: 'center', gap: '8px' }}
            >
              <ArrowLeft size={16} />
              <span>Back to Dashboard</span>
            </button>

            <div style={{ display: 'flex', gap: '12px' }}>
              <button 
                onClick={() => handleDeleteDoc(selectedDoc.id, { stopPropagation: () => {} })}
                className="btn btn-secondary"
                style={{ color: 'var(--danger)', borderColor: 'rgba(239, 68, 68, 0.2)' }}
              >
                Delete File
              </button>
            </div>
          </div>

          <div className="detail-layout">
            
            {/* Left Pane: Summary and Metadata */}
            <div className="panel-scrollable">
              <div className="glass-card" style={{ marginBottom: '20px' }}>
                <h2 style={{ fontFamily: 'var(--font-display)', fontSize: '20px', fontWeight: 700, marginBottom: '6px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                  {selectedDoc.filename}
                </h2>
                <div style={{ display: 'flex', gap: '10px', alignItems: 'center', fontSize: '13px', color: 'var(--text-muted)' }}>
                  <span>Type: {selectedDoc.file_type.toUpperCase()}</span>
                  <span>•</span>
                  <span>Uploaded: {new Date(selectedDoc.created_at).toLocaleString()}</span>
                </div>
              </div>

              {selectedDoc.status !== 'analyzed' ? (
                <div className="glass-card" style={{ textAlign: 'center', padding: '60px 20px' }}>
                  <ShieldAlert size={48} color="#818cf8" style={{ marginBottom: '15px' }} />
                  <h3 style={{ fontSize: '18px', fontWeight: 600, marginBottom: '10px' }}>AI Contract Audit Required</h3>
                  <p style={{ color: 'var(--text-muted)', fontSize: '14px', maxWidth: '380px', margin: '0 auto 20px' }}>
                    {selectedDoc.status === 'failed' 
                      ? 'The previous AI analysis failed. Please click below to re-trigger analysis.'
                      : 'This document has not been audited by the AI risk engine yet.'}
                  </p>
                  
                  <button 
                    onClick={() => runAnalysis(selectedDoc.id)}
                    className="btn btn-primary"
                    disabled={analyzing}
                    style={{ minWidth: '160px' }}
                  >
                    {analyzing ? (
                      <>
                        <div className="spinner"></div>
                        <span>Auditing...</span>
                      </>
                    ) : (
                      <span>Run AI Analysis</span>
                    )}
                  </button>
                </div>
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
                  {/* Gauge and Overall Assessment */}
                  <div className="glass-card" style={{ display: 'flex', alignItems: 'center', gap: '30px' }}>
                    <div className="progress-ring-container">
                      <svg width="140" height="140">
                        {/* Track ring */}
                        <circle 
                          cx="70" cy="70" r="55" 
                          stroke="rgba(255,255,255,0.05)" 
                          strokeWidth="10" 
                          fill="transparent" 
                        />
                        {/* Progress ring */}
                        <circle 
                          cx="70" cy="70" r="55" 
                          stroke="var(--primary)" 
                          strokeWidth="10" 
                          fill="transparent" 
                          strokeDasharray={2 * Math.PI * 55}
                          strokeDashoffset={2 * Math.PI * 55 * (1 - (analysis?.compliance_score || 0) / 100)}
                          strokeLinecap="round"
                          style={{
                            transition: 'stroke-dashoffset 0.8s ease',
                            transform: 'rotate(-90deg)',
                            transformOrigin: '50% 50%'
                          }}
                        />
                      </svg>
                      <div className="progress-ring-text">
                        {analysis?.compliance_score !== null ? `${analysis?.compliance_score}%` : 'N/A'}
                      </div>
                    </div>

                    <div>
                      <p style={{ color: 'var(--text-muted)', fontSize: '13px', textTransform: 'uppercase', fontWeight: 600 }}>
                        Audit Result
                      </p>
                      <h3 style={{ fontSize: '20px', fontWeight: 700, margin: '4px 0 8px' }}>
                        Compliance Rating
                      </h3>
                      
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <span style={{ fontSize: '14px', color: 'var(--text-muted)' }}>Risk Level:</span>
                        <span className={`badge badge-${analysis?.overall_risk_level || 'medium'}`}>
                          {analysis?.overall_risk_level || 'UNKNOWN'}
                        </span>
                      </div>
                    </div>
                  </div>

                  {/* Executive Summary */}
                  <div className="glass-card">
                    <h3 style={{ fontSize: '16px', fontWeight: 600, marginBottom: '12px' }}>Executive Summary</h3>
                    <p style={{ color: 'var(--text-main)', fontSize: '14px', lineHeight: '1.6' }}>
                      {analysis?.summary}
                    </p>
                  </div>

                  {/* Export Options */}
                  <div className="glass-card">
                    <h3 style={{ fontSize: '16px', fontWeight: 600, marginBottom: '15px' }}>Export Audit Report</h3>
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '15px' }}>
                      <button 
                        onClick={() => triggerReportDownload('pdf')}
                        className="btn btn-secondary"
                        style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px' }}
                      >
                        <Download size={16} />
                        <span>PDF Report</span>
                      </button>
                      <button 
                        onClick={() => triggerReportDownload('docx')}
                        className="btn btn-secondary"
                        style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px' }}
                      >
                        <Download size={16} />
                        <span>Word Report</span>
                      </button>
                    </div>
                  </div>
                </div>
              )}
            </div>

            {/* Right Pane: Risks Tab and Chat Tab */}
            <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
              <div style={{
                display: 'flex',
                borderBottom: '1px solid var(--border-color)',
                marginBottom: '20px',
                gap: '20px'
              }}>
                <button 
                  onClick={() => setDetailTab('risks')}
                  style={{
                    padding: '12px 10px',
                    backgroundColor: 'transparent',
                    border: 'none',
                    borderBottom: detailTab === 'risks' ? '2px solid var(--primary)' : '2px solid transparent',
                    color: detailTab === 'risks' ? 'var(--primary)' : 'var(--text-muted)',
                    fontSize: '15px',
                    fontWeight: 600,
                    cursor: 'pointer',
                    transition: 'all 0.2s ease'
                  }}
                >
                  Identified Risks ({riskFlags.length})
                </button>
                <button 
                  onClick={() => setDetailTab('chat')}
                  disabled={selectedDoc.status !== 'analyzed'}
                  style={{
                    padding: '12px 10px',
                    backgroundColor: 'transparent',
                    border: 'none',
                    borderBottom: detailTab === 'chat' ? '2px solid var(--primary)' : '2px solid transparent',
                    color: detailTab === 'chat' ? 'var(--primary)' : 'var(--text-muted)',
                    fontSize: '15px',
                    fontWeight: 600,
                    cursor: selectedDoc.status === 'analyzed' ? 'pointer' : 'not-allowed',
                    opacity: selectedDoc.status === 'analyzed' ? 1 : 0.5,
                    transition: 'all 0.2s ease'
                  }}
                >
                  Ask AI (RAG Chat)
                </button>
              </div>

              {detailTab === 'risks' ? (
                <div className="panel-scrollable" style={{ flex: 1 }}>
                  {selectedDoc.status !== 'analyzed' ? (
                    <div style={{ textAlign: 'center', padding: '60px 20px', color: 'var(--text-muted)' }}>
                      <ShieldAlert size={28} style={{ marginBottom: '10px', opacity: 0.5 }} />
                      <p>Run AI Analysis to detect contract risks.</p>
                    </div>
                  ) : riskFlags.length === 0 ? (
                    <div style={{ textAlign: 'center', padding: '60px 20px', color: 'var(--text-muted)' }}>
                      <CheckCircle size={32} color="var(--success)" style={{ marginBottom: '10px' }} />
                      <p style={{ fontWeight: 600, color: 'var(--text-main)' }}>No Risk Flags Found</p>
                      <p style={{ fontSize: '13px', marginTop: '4px' }}>This contract appears to be standard and clean.</p>
                    </div>
                  ) : (
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                      {riskFlags.map((flag, idx) => {
                        const isOpen = activeRiskIndex === idx;
                        return (
                          <div key={flag.id || idx} className="risk-item">
                            <div 
                              className="risk-header"
                              onClick={() => setActiveRiskIndex(isOpen ? null : idx)}
                            >
                              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                                <span className={`badge badge-${flag.risk_level}`}>
                                  {flag.risk_level}
                                </span>
                                <span style={{ fontWeight: 600, fontSize: '14px' }}>
                                  {flag.category ? flag.category.toUpperCase() : 'GENERAL'}
                                </span>
                              </div>
                              {isOpen ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
                            </div>
                            
                            {isOpen && (
                              <div className="risk-body">
                                <p style={{ color: 'var(--text-muted)', fontSize: '12px', textTransform: 'uppercase', fontWeight: 600, marginBottom: '6px' }}>
                                  Risk Explanation
                                </p>
                                <p style={{ marginBottom: '15px' }}>{flag.explanation}</p>
                                
                                <p style={{ color: 'var(--text-muted)', fontSize: '12px', textTransform: 'uppercase', fontWeight: 600, marginBottom: '6px' }}>
                                  Flagged Contract Clause
                                </p>
                                <div style={{
                                  backgroundColor: 'rgba(0,0,0,0.2)',
                                  borderLeft: '3px solid var(--primary)',
                                  padding: '12px 16px',
                                  fontSize: '13px',
                                  fontStyle: 'italic',
                                  lineHeight: '1.5',
                                  borderRadius: '0 var(--radius-sm) var(--radius-sm) 0'
                                }}>
                                  "{flag.clause_text}"
                                </div>
                              </div>
                            )}
                          </div>
                        );
                      })}
                    </div>
                  )}
                </div>
              ) : (
                /* RAG Chat Tab */
                <div style={{ flex: 1, minHeight: 0 }}>
                  <div className="chat-container">
                    <div className="chat-messages">
                      {chatMessages.length === 0 ? (
                        <div style={{ margin: 'auto', textAlign: 'center', color: 'var(--text-muted)', padding: '20px' }}>
                          <MessageSquare size={32} style={{ marginBottom: '10px', opacity: 0.5 }} />
                          <p style={{ fontWeight: 600, color: 'var(--text-main)', fontSize: '15px' }}>
                            Interactive Contract Audit Chat
                          </p>
                          <p style={{ fontSize: '13px', marginTop: '4px', maxWidth: '300px', margin: '4px auto 0' }}>
                            Ask any questions regarding this document (e.g. "What are the liability limits?").
                          </p>
                        </div>
                      ) : (
                        <>
                          {chatMessages.map((msg, idx) => (
                            <div 
                              key={idx} 
                              className={`chat-bubble chat-bubble-${msg.sender === 'user' ? 'user' : 'assistant'}`}
                            >
                              <div>{msg.text}</div>
                              {msg.sources && msg.sources.length > 0 && (
                                <div style={{ 
                                  marginTop: '10px', 
                                  paddingTop: '8px', 
                                  borderTop: '1px solid rgba(255,255,255,0.06)',
                                  fontSize: '11px',
                                  color: 'var(--text-muted)'
                                }}>
                                  <p style={{ fontWeight: 600, marginBottom: '4px' }}>CITED EXCERPTS:</p>
                                  {msg.sources.map((src, sIdx) => (
                                    <div key={sIdx} style={{ marginBottom: '4px', fontStyle: 'italic', backgroundColor: 'rgba(0,0,0,0.15)', padding: '6px', borderRadius: '4px' }}>
                                      "{src.length > 120 ? src.substring(0, 120) + '...' : src}"
                                    </div>
                                  ))}
                                </div>
                              )}
                            </div>
                          ))}
                          {chatLoading && (
                            <div className="chat-bubble chat-bubble-assistant" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                              <div className="spinner"></div>
                              <span>AI is reading contract...</span>
                            </div>
                          )}
                          <div ref={chatBottomRef} />
                        </>
                      )}
                    </div>

                    <form onSubmit={handleSendChat} className="chat-input-area">
                      <input 
                        type="text" 
                        className="form-input" 
                        placeholder="Ask about this document..."
                        value={chatInput}
                        onChange={(e) => setChatInput(e.target.value)}
                        disabled={chatLoading}
                      />
                      <button 
                        type="submit" 
                        className="btn btn-primary"
                        style={{ padding: '12px' }}
                        disabled={chatLoading || !chatInput.trim()}
                      >
                        <Send size={16} />
                      </button>
                    </form>
                  </div>
                </div>
              )}
            </div>
          </div>
        </main>
      ) : view === 'admin' ? (
        <main className="main-content">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '35px' }}>
            <div>
              <h1 style={{ fontFamily: 'var(--font-display)', fontSize: '28px', fontWeight: 800, marginBottom: '4px', display: 'flex', alignItems: 'center', gap: '10px' }}>
                <Settings size={28} color="#818cf8" />
                <span>Risk Shield Admin Console</span>
              </h1>
              <p style={{ color: 'var(--text-muted)', fontSize: '14px' }}>
                Monitor system logs, platform-wide stats, and user accounts.
              </p>
            </div>
            
            <button 
              onClick={() => setView('dashboard')}
              className="btn btn-secondary"
            >
              Back to Dashboard
            </button>
          </div>

          {/* Admin Stats Grid */}
          <div className="metrics-grid">
            <div className="glass-card">
              <p style={{ color: 'var(--text-muted)', fontSize: '12px', textTransform: 'uppercase', fontWeight: 600 }}>
                Total Accounts
              </p>
              <p style={{ fontSize: '32px', fontFamily: 'var(--font-display)', fontWeight: 700, marginTop: '8px' }}>
                {adminStats?.total_users || adminUsers.length}
              </p>
            </div>

            <div className="glass-card">
              <p style={{ color: 'var(--text-muted)', fontSize: '12px', textTransform: 'uppercase', fontWeight: 600 }}>
                Total Documents Uploaded
              </p>
              <p style={{ fontSize: '32px', fontFamily: 'var(--font-display)', fontWeight: 700, marginTop: '8px' }}>
                {adminStats?.total_documents || adminDocs.length}
              </p>
            </div>

            <div className="glass-card">
              <p style={{ color: 'var(--text-muted)', fontSize: '12px', textTransform: 'uppercase', fontWeight: 600 }}>
                Successfully Analyzed
              </p>
              <p style={{ fontSize: '32px', fontFamily: 'var(--font-display)', fontWeight: 700, marginTop: '8px', color: 'var(--success)' }}>
                {adminStats?.total_analyzed || adminDocs.filter(d => d.status === 'analyzed').length}
              </p>
            </div>

            <div className="glass-card">
              <p style={{ color: 'var(--text-muted)', fontSize: '12px', textTransform: 'uppercase', fontWeight: 600 }}>
                Total Identified Risks
              </p>
              <p style={{ fontSize: '32px', fontFamily: 'var(--font-display)', fontWeight: 700, marginTop: '8px', color: 'var(--warning)' }}>
                {adminStats?.total_risk_flags || 'N/A'}
              </p>
            </div>
          </div>

          {/* Audit Logs Viewer Console */}
          <div className="glass-card" style={{ marginBottom: '30px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '15px' }}>
              <h3 style={{ fontSize: '16px', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '8px' }}>
                <Terminal size={18} />
                <span>Real-Time Audit & System Logs</span>
              </h3>
              
              <button 
                onClick={fetchAdminLogs}
                className="btn btn-secondary"
                style={{ padding: '8px 12px', fontSize: '13px', display: 'flex', alignItems: 'center', gap: '6px' }}
                disabled={adminLogsLoading}
              >
                <RefreshCw size={14} className={adminLogsLoading ? 'spin' : ''} style={{ animation: adminLogsLoading ? 'spin 1s linear infinite' : 'none' }} />
                <span>Refresh Log</span>
              </button>
            </div>
            
            <div className="console-box">
              {adminLogsLoading ? 'Fetching log buffer...' : adminLogs}
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1fr', gap: '30px' }}>
            {/* Admin Users Table */}
            <div className="glass-card">
              <h3 style={{ fontSize: '16px', fontWeight: 600, marginBottom: '15px', display: 'flex', alignItems: 'center', gap: '8px' }}>
                <UserCheck size={18} />
                <span>Registered User Accounts</span>
              </h3>
              
              <div style={{ overflowX: 'auto' }}>
                <table className="custom-table" style={{ fontSize: '13px' }}>
                  <thead>
                    <tr>
                      <th>Name</th>
                      <th>Email</th>
                      <th>Role</th>
                      <th>Joined</th>
                    </tr>
                  </thead>
                  <tbody>
                    {adminUsers.map(u => (
                      <tr key={u.id}>
                        <td style={{ fontWeight: 600 }}>{u.full_name}</td>
                        <td style={{ color: 'var(--text-muted)' }}>{u.email}</td>
                        <td>
                          <span style={{
                            padding: '2px 6px',
                            borderRadius: '4px',
                            fontSize: '10px',
                            fontWeight: 700,
                            backgroundColor: u.role === 'admin' ? 'rgba(124, 58, 237, 0.15)' : 'rgba(255,255,255,0.05)',
                            color: u.role === 'admin' ? '#c084fc' : 'var(--text-muted)'
                          }}>
                            {u.role.toUpperCase()}
                          </span>
                        </td>
                        <td style={{ color: 'var(--text-muted)' }}>{new Date(u.created_at).toLocaleDateString()}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            {/* Admin Platform Documents Table */}
            <div className="glass-card">
              <h3 style={{ fontSize: '16px', fontWeight: 600, marginBottom: '15px', display: 'flex', alignItems: 'center', gap: '8px' }}>
                <FileText size={18} />
                <span>Platform Documents Log</span>
              </h3>
              
              <div style={{ overflowX: 'auto' }}>
                <table className="custom-table" style={{ fontSize: '13px' }}>
                  <thead>
                    <tr>
                      <th>Filename</th>
                      <th>Status</th>
                      <th>Uploaded By</th>
                    </tr>
                  </thead>
                  <tbody>
                    {adminDocs.map(d => {
                      const owner = adminUsers.find(u => u.id === d.owner_id);
                      return (
                        <tr key={d.id}>
                          <td style={{ fontWeight: 600, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', maxWidth: '200px' }} title={d.filename}>
                            {d.filename}
                          </td>
                          <td>
                            <span style={{
                              padding: '2px 6px',
                              borderRadius: '4px',
                              fontSize: '10px',
                              fontWeight: 700,
                              backgroundColor: d.status === 'analyzed' ? 'var(--success-glow)' : 'rgba(255,255,255,0.05)',
                              color: d.status === 'analyzed' ? 'var(--success)' : 'var(--text-muted)'
                            }}>
                              {d.status.toUpperCase()}
                            </span>
                          </td>
                          <td style={{ color: 'var(--text-muted)' }}>
                            {owner ? owner.full_name : 'Loading...'}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </main>
      ) : null}
    </div>
  );
}
