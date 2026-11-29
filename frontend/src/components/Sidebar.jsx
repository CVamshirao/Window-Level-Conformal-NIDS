import React from 'react';
import { Shield, BarChart3, AlertTriangle, Database, Image, Layers, CheckCircle2, GitCommit, X, Lock } from 'lucide-react';
import { PROJECT_METADATA, SOFTWARE_QA_CERTIFICATION } from '../data/nidsData';

export default function Sidebar({ activeTab, setActiveTab, mobileOpen, setMobileOpen }) {
  const navItems = [
    { id: 'overview', label: 'Executive Overview', icon: Shield, badge: 'Phases 2-4' },
    { id: 'models', label: 'Model Benchmarks', icon: BarChart3, badge: '9 Ensembles' },
    { id: 'classes', label: 'Attack & Bot Dynamics', icon: AlertTriangle, badge: '7 Classes' },
    { id: 'datasets', label: 'Datasets & Provenance', icon: Database, badge: '3.47M Flows' },
    { id: 'figures', label: 'Publication Figures', icon: Image, badge: '11 Figures' },
    { id: 'audit', label: 'Audit & Warnings', icon: Layers, badge: '31/31 QA' }
  ];

  return (
    <>
      {/* Mobile Backdrop */}
      {mobileOpen && (
        <div 
          onClick={() => setMobileOpen(false)}
          style={{
            position: 'fixed',
            inset: 0,
            background: 'rgba(0, 0, 0, 0.7)',
            backdropFilter: 'blur(4px)',
            zIndex: 90
          }}
        />
      )}

      {/* Sidebar Container */}
      <aside className={`sidebar-container ${mobileOpen ? 'open' : ''}`}>
        
        {/* Brand / Title Header */}
        <div style={{ padding: '1.25rem 1.25rem 1rem', borderBottom: '1px solid var(--border-color)', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            <div style={{
              width: '38px',
              height: '38px',
              borderRadius: '8px',
              background: 'linear-gradient(135deg, #00e5ff 0%, #3b82f6 100%)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              boxShadow: '0 0 12px rgba(0, 229, 255, 0.35)',
              flexShrink: 0
            }}>
              <Shield style={{ width: '22px', height: '22px', color: '#070a12', strokeWidth: 2.5 }} />
            </div>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                <span style={{ fontSize: '1.05rem', fontWeight: 800, color: '#fff', letterSpacing: '-0.02em' }}>AI-NIDS</span>
                <span style={{ fontSize: '0.65rem', padding: '0.1rem 0.35rem', borderRadius: '4px', background: 'rgba(0, 229, 255, 0.15)', color: '#00e5ff', fontWeight: 700, fontFamily: 'var(--font-mono)' }}>M.Tech</span>
              </div>
              <p style={{ fontSize: '0.68rem', color: 'var(--text-dim)', marginTop: '1px' }}>Cybersecurity SOC Console</p>
            </div>
          </div>

          {/* Close button for mobile */}
          <button 
            onClick={() => setMobileOpen(false)}
            style={{
              display: 'none',
              background: 'transparent',
              border: 'none',
              color: 'var(--text-muted)',
              cursor: 'pointer'
            }}
            className="mobile-close-btn"
          >
            <X style={{ width: '18px', height: '18px' }} />
          </button>
        </div>

        {/* Navigation Items */}
        <nav style={{ padding: '1rem 0.75rem', display: 'flex', flexDirection: 'column', gap: '0.25rem', flex: 1, overflowY: 'auto' }}>
          <div style={{ fontSize: '0.68rem', fontWeight: 700, color: 'var(--text-dim)', textTransform: 'uppercase', letterSpacing: '0.05em', padding: '0.25rem 0.6rem 0.5rem' }}>
            Navigation Sections
          </div>

          {navItems.map(item => {
            const Icon = item.icon;
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => {
                  setActiveTab(item.id);
                  setMobileOpen(false);
                }}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  padding: '0.6rem 0.75rem',
                  borderRadius: '6px',
                  fontSize: '0.82rem',
                  fontWeight: 600,
                  cursor: 'pointer',
                  border: 'none',
                  textAlign: 'left',
                  background: isActive ? 'rgba(0, 229, 255, 0.12)' : 'transparent',
                  color: isActive ? '#00e5ff' : 'var(--text-muted)',
                  borderLeft: isActive ? '3px solid #00e5ff' : '3px solid transparent',
                  transition: 'all 0.15s ease'
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
                  <Icon style={{ width: '17px', height: '17px', color: isActive ? '#00e5ff' : 'var(--text-dim)' }} />
                  <span>{item.label}</span>
                </div>
                {item.badge && (
                  <span style={{
                    fontSize: '0.65rem',
                    padding: '0.1rem 0.35rem',
                    borderRadius: '4px',
                    fontFamily: 'var(--font-mono)',
                    background: isActive ? 'rgba(0, 229, 255, 0.2)' : 'var(--bg-secondary)',
                    color: isActive ? '#00e5ff' : 'var(--text-dim)',
                    border: '1px solid var(--border-color)'
                  }}>
                    {item.badge}
                  </span>
                )}
              </button>
            );
          })}
        </nav>

        {/* Status / Compliance Panel in Sidebar */}
        <div style={{ padding: '0.85rem 1rem', background: '#070b14', borderTop: '1px solid var(--border-color)', display: 'flex', flexDirection: 'column', gap: '0.45rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <span style={{ fontSize: '0.68rem', color: 'var(--text-dim)', textTransform: 'uppercase', letterSpacing: '0.04em' }}>Verification</span>
            <span style={{ fontSize: '0.65rem', padding: '0.1rem 0.4rem', borderRadius: '4px', background: 'rgba(16, 185, 129, 0.15)', color: '#34d399', fontWeight: 600 }}>
              Audit Pass
            </span>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', fontSize: '0.74rem', color: 'var(--text-muted)' }}>
            <CheckCircle2 style={{ width: '13px', height: '13px', color: '#10b981', flexShrink: 0 }} />
            <span>31 Automated Tests</span>
          </div>
        </div>

        <style>{`
          @media (max-width: 1024px) {
            .mobile-close-btn { display: block !important; }
          }
        `}</style>
      </aside>
    </>
  );
}
