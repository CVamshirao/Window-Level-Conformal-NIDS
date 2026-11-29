import React from 'react';
import { Shield, BarChart3, Database, Layers, AlertTriangle, Image, Menu, X, CheckCircle } from 'lucide-react';

export default function Navbar({ activeTab, setActiveTab }) {
  const [mobileMenuOpen, setMobileMenuOpen] = React.useState(false);

  const navItems = [
    { id: 'overview', label: 'Executive Overview', icon: Shield },
    { id: 'models', label: 'Model Benchmarks', icon: BarChart3 },
    { id: 'classes', label: 'Attack & Bot Dynamics', icon: AlertTriangle },
    { id: 'datasets', label: 'Datasets & Provenance', icon: Database },
    { id: 'figures', label: 'Publication Figures', icon: Image },
    { id: 'audit', label: '20-Dim Audit & Warnings', icon: Layers }
  ];

  return (
    <header className="nav-header">
      <div style={{ maxWidth: '1440px', margin: '0 auto', padding: '0.875rem 1.5rem', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        
        {/* Brand / Logo */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
          <div style={{ width: '38px', height: '38px', borderRadius: '10px', background: 'linear-gradient(135deg, #00e5ff 0%, #3b82f6 100%)', display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 0 15px rgba(0, 229, 255, 0.3)' }}>
            <Shield style={{ width: '22px', height: '22px', color: '#070a12', strokeWidth: 2.5 }} />
          </div>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <span style={{ fontSize: '1.15rem', fontWeight: 800, letterSpacing: '-0.02em', color: '#fff' }}>AI-NIDS</span>
              <span style={{ fontSize: '0.7rem', padding: '0.15rem 0.45rem', borderRadius: '4px', background: 'rgba(0, 229, 255, 0.15)', color: '#00e5ff', border: '1px solid rgba(0, 229, 255, 0.3)', fontWeight: 700, fontFamily: 'var(--font-mono)' }}>M.Tech Final</span>
            </div>
            <p style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>Flow-Based Intrusion Detection Dashboard</p>
          </div>
        </div>

        {/* Desktop Nav Items */}
        <nav style={{ display: 'none', gap: '0.5rem' }} className="desktop-nav">
          {navItems.map(item => {
            const Icon = item.icon;
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setActiveTab(item.id)}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.45rem',
                  padding: '0.5rem 0.85rem',
                  borderRadius: '8px',
                  fontSize: '0.82rem',
                  fontWeight: 600,
                  cursor: 'pointer',
                  border: 'none',
                  background: isActive ? 'rgba(0, 229, 255, 0.12)' : 'transparent',
                  color: isActive ? '#00e5ff' : 'var(--text-muted)',
                  borderBottom: isActive ? '2px solid #00e5ff' : '2px solid transparent',
                  transition: 'all 0.15s ease'
                }}
              >
                <Icon style={{ width: '16px', height: '16px' }} />
                {item.label}
              </button>
            );
          })}
        </nav>

        {/* System Status Indicator & Mobile Hamburger */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', padding: '0.35rem 0.75rem', borderRadius: '9999px', background: 'rgba(16, 185, 129, 0.1)', border: '1px solid rgba(16, 185, 129, 0.25)', fontSize: '0.75rem', color: '#34d399', fontWeight: 600 }}>
            <span style={{ width: '7px', height: '7px', borderRadius: '50%', background: '#10b981', display: 'inline-block', boxShadow: '0 0 8px #10b981' }}></span>
            <span style={{ fontFamily: 'var(--font-mono)' }}>9/9 CHECKPOINTS VERIFIED</span>
          </div>

          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            style={{
              display: 'flex',
              padding: '0.45rem',
              borderRadius: '8px',
              background: 'var(--bg-card)',
              border: '1px solid var(--border-color)',
              color: 'var(--text-main)',
              cursor: 'pointer'
            }}
            className="mobile-hamburger"
          >
            {mobileMenuOpen ? <X style={{ width: '20px', height: '20px' }} /> : <Menu style={{ width: '20px', height: '20px' }} />}
          </button>
        </div>
      </div>

      {/* Mobile Drawer */}
      {mobileMenuOpen && (
        <div style={{ padding: '1rem', background: 'var(--bg-secondary)', borderBottom: '1px solid var(--border-color)' }}>
          {navItems.map(item => {
            const Icon = item.icon;
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => {
                  setActiveTab(item.id);
                  setMobileMenuOpen(false);
                }}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.75rem',
                  width: '100%',
                  padding: '0.75rem 1rem',
                  borderRadius: '8px',
                  fontSize: '0.9rem',
                  fontWeight: 600,
                  cursor: 'pointer',
                  border: 'none',
                  textAlign: 'left',
                  background: isActive ? 'rgba(0, 229, 255, 0.15)' : 'transparent',
                  color: isActive ? '#00e5ff' : 'var(--text-main)',
                  marginBottom: '0.25rem'
                }}
              >
                <Icon style={{ width: '18px', height: '18px' }} />
                {item.label}
              </button>
            );
          })}
        </div>
      )}

      <style>{`
        @media (min-width: 960px) {
          .desktop-nav { display: flex !important; }
          .mobile-hamburger { display: none !important; }
        }
      `}</style>
    </header>
  );
}

