import React, { useState, useEffect, Component } from 'react';
import Sidebar from './components/Sidebar';
import OverviewScreen from './components/OverviewScreen';
import ModelComparisonScreen from './components/ModelComparisonScreen';
import ClassPerformanceScreen from './components/ClassPerformanceScreen';
import DatasetScreen from './components/DatasetScreen';
import FigureGalleryScreen from './components/FigureGalleryScreen';
import AuditWarningsScreen from './components/AuditWarningsScreen';
import { PROJECT_METADATA, SOFTWARE_QA_CERTIFICATION } from './data/nidsData';
import { Shield, Menu, CheckCircle2, Lock, AlertTriangle, RefreshCw } from 'lucide-react';

class ErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null };
  }
  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }
  componentDidCatch(error, errorInfo) {
    console.error('NIDS Dashboard Caught Error:', error, errorInfo);
  }
  render() {
    if (this.state.hasError) {
      return (
        <div style={{ padding: '2rem', background: 'rgba(239, 68, 68, 0.1)', border: '1px solid rgba(239, 68, 68, 0.3)', borderRadius: '8px', color: '#fff', margin: '2rem 0' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1rem' }}>
            <AlertTriangle style={{ width: '28px', height: '28px', color: '#ef4444' }} />
            <div>
              <h2 style={{ fontSize: '1.2rem', fontWeight: 800 }}>Component Render Recovery</h2>
              <p style={{ fontSize: '0.85rem', color: '#fca5a5' }}>An isolated view error was intercepted. The console remains active.</p>
            </div>
          </div>
          <pre style={{ background: '#070a12', padding: '1rem', borderRadius: '6px', fontSize: '0.8rem', color: '#f87171', overflowX: 'auto', marginBottom: '1rem' }}>
            {this.state.error?.toString()}
          </pre>
          <button
            onClick={() => { this.setState({ hasError: false, error: null }); window.location.reload(); }}
            style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', padding: '0.5rem 1rem', background: '#ef4444', color: '#fff', border: 'none', borderRadius: '6px', fontWeight: 600, cursor: 'pointer' }}
          >
            <RefreshCw style={{ width: '16px', height: '16px' }} /> Reload View
          </button>
        </div>
      );
    }
    return this.props.children;
  }
}

const validTabs = ['overview', 'models', 'classes', 'datasets', 'figures', 'audit'];

const tabTitles = {
  overview: 'Executive Research & Architecture Overview',
  models: 'Model Benchmarks: Phase 2 Ensembles, Phase 3 Projector & Phase 4 Calibration',
  classes: 'Attack Category Dynamics & Forensic Imbalance Analysis',
  datasets: 'Dataset Provenance, Anti-Leakage & Cryptographic Integrity',
  figures: 'Publication Figures & Visual Manifest Gallery',
  audit: 'GLM Software QA Verification & 20-Dimension Audit Registry'
};

export default function App() {
  const [activeTab, setActiveTabState] = useState(() => {
    const hash = window.location.hash.replace('#', '');
    return validTabs.includes(hash) ? hash : 'overview';
  });

  const [mobileOpen, setMobileOpen] = useState(false);

  const setActiveTab = (tab) => {
    setActiveTabState(tab);
    if (window.location.hash !== `#${tab}`) {
      window.location.hash = tab;
    }
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  useEffect(() => {
    const onHashChange = () => {
      const hash = window.location.hash.replace('#', '');
      if (validTabs.includes(hash)) {
        setActiveTabState(hash);
      }
    };
    window.addEventListener('hashchange', onHashChange);
    return () => window.removeEventListener('hashchange', onHashChange);
  }, []);

  return (
    <div className="app-layout">
      {/* Modern Sidebar Navigation */}
      <Sidebar 
        activeTab={activeTab} 
        setActiveTab={setActiveTab} 
        mobileOpen={mobileOpen} 
        setMobileOpen={setMobileOpen} 
      />

      {/* Main Content Area */}
      <div className="main-content">
        
        {/* Mobile Header Bar (<1024px) */}
        <header className="mobile-topbar">
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
            <div style={{ width: '32px', height: '32px', borderRadius: '6px', background: 'linear-gradient(135deg, #00e5ff 0%, #3b82f6 100%)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <Shield style={{ width: '18px', height: '18px', color: '#070a12' }} />
            </div>
            <span style={{ fontWeight: 800, fontSize: '0.95rem', color: '#fff' }}>AI-NIDS Console</span>
          </div>

          <button
            onClick={() => setMobileOpen(!mobileOpen)}
            style={{
              padding: '0.4rem',
              borderRadius: '6px',
              background: 'var(--bg-card)',
              border: '1px solid var(--border-color)',
              color: 'var(--text-main)',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center'
            }}
          >
            <Menu style={{ width: '20px', height: '20px' }} />
          </button>
        </header>

        {/* Top Operational Status Bar */}
        <div style={{
          background: 'rgba(11, 17, 30, 0.8)',
          backdropFilter: 'blur(10px)',
          borderBottom: '1px solid var(--border-color)',
          padding: '0.75rem 1.75rem',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          flexWrap: 'wrap',
          gap: '0.75rem'
        }}>
          <div>
            <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
              Operational Section
            </div>
            <div style={{ fontSize: '0.95rem', fontWeight: 700, color: '#fff' }}>
              {tabTitles[activeTab]}
            </div>
          </div>
        </div>

        {/* Dynamic Route Screen */}
        <main style={{ flex: 1, padding: '1.5rem 1.75rem', maxWidth: '1440px', width: '100%', margin: '0 auto' }}>
          <ErrorBoundary>
            {activeTab === 'overview' && <OverviewScreen setActiveTab={setActiveTab} />}
            {activeTab === 'models' && <ModelComparisonScreen />}
            {activeTab === 'classes' && <ClassPerformanceScreen />}
            {activeTab === 'datasets' && <DatasetScreen />}
            {activeTab === 'figures' && <FigureGalleryScreen />}
            {activeTab === 'audit' && <AuditWarningsScreen />}
          </ErrorBoundary>
        </main>

        {/* Dashboard Footer */}
        <footer style={{ background: 'var(--bg-secondary)', borderTop: '1px solid var(--border-color)', padding: '1.25rem 1.75rem', marginTop: 'auto' }}>
          <div style={{ maxWidth: '1440px', margin: '0 auto', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem', fontSize: '0.76rem', color: 'var(--text-dim)' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', flexWrap: 'wrap' }}>
              <span style={{ color: '#fff', fontWeight: 600 }}>{PROJECT_METADATA.title}</span>
              <span>•</span>
              <span>M.Tech Dissertation Research</span>
              <span>•</span>
              <span style={{ color: '#10b981' }}>✓ 100% Real Empirical PCAP Flows (Zero Synthetic Data)</span>
            </div>

            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'wrap' }}>
              <span>Methodology: NIDS v3.2.3 (Erratum E1–E8)</span>
              <span>•</span>
              <span>Freeze: tag phase4-freeze-v1.0</span>
              <span>•</span>
              <span style={{ color: '#00e5ff', fontWeight: 600 }}>Faculty Defense Ready</span>
            </div>
          </div>
        </footer>

      </div>
    </div>
  );
}
