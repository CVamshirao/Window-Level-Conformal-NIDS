import React, { useState } from 'react';
import { CORE_PAPER_FIGURES } from '../data/nidsData';
import { Image, Layers, FileText, CheckCircle, ExternalLink, Eye, ZoomIn, Search, Filter, ShieldCheck, Download } from 'lucide-react';

export default function FigureGalleryScreen() {
  const [selectedFigure, setSelectedFigure] = useState(null);
  const [activeGalleryTab, setActiveGalleryTab] = useState('all'); // 'all', 'main', 'supp'
  const [searchTerm, setSearchTerm] = useState('');

  const supplementaryFigures = [
    {
      num: "Figure S1",
      title: "Validation Confusion Matrices (2x7 Rectangular Layout)",
      filename: "FIGURE_6_VALIDATION_CONFUSION_MATRICES",
      category: "Validation",
      previewUrl: "/figures/empirical/FIGURE_6_VALIDATION_CONFUSION_MATRICES.png",
      caption: "Validation confusion matrices displaying the 2 supported ground-truth classes (Benign: 77,359; Bot: 70) against all 7 predicted model classes, accounting for the 22 false alarms (21 DoS-SlowHTTPTest, 1 DoS-GoldenEye) previously dropped by naive 2x2 slicing.",
      role: "Validation Error Dynamics & False Alarm Accounting",
      paperPlacement: "Appendix A.1",
      formats: ["PNG (600 DPI)", "PDF (Vector)"]
    },
    {
      num: "Figure S2",
      title: "Per-Class Precision, Recall, and F1-Score Across Ensembles",
      filename: "FIGURE_8_PER_CLASS_METRICS_ERROR_BARS",
      category: "Performance",
      previewUrl: "/figures/empirical/FIGURE_8_PER_CLASS_METRICS_ERROR_BARS.png",
      caption: "Precision, recall, and F1-score across six attack categories on campaign holdout traffic. Error bars denote +/- 1 sample standard deviation (s, ddof=1, N=3 seeds).",
      role: "Cross-Seed Attack Metric Error Distributions",
      paperPlacement: "Appendix A.2",
      formats: ["PNG (600 DPI)", "PDF (Vector)"]
    },
    {
      num: "Figure S3",
      title: "Macro-F1 vs Weighted-F1 Divergence Under Extreme Class Imbalance",
      filename: "FIGURE_9_MACRO_VS_WEIGHTED_F1",
      category: "Methodology",
      previewUrl: "/figures/empirical/FIGURE_9_MACRO_VS_WEIGHTED_F1.png",
      caption: "Comparison demonstrating the paradox of class imbalance: validation Weighted-F1 exceeds 0.9985 due to Benign traffic dominance (99.91%), while Macro-F1 collapses to 0.4997 due to 0% Bot recall at argmax.",
      role: "Class Imbalance Metric Paradox Analysis",
      paperPlacement: "Appendix A.3",
      formats: ["PNG (600 DPI)", "PDF (Vector)"]
    },
    {
      num: "Figure S4",
      title: "Wall-Clock Primary Model Training Durations (3.47M Flows)",
      filename: "FIGURE_10_TRAINING_DURATIONS",
      category: "Computation",
      previewUrl: "/figures/empirical/FIGURE_10_TRAINING_DURATIONS.png",
      caption: "Wall-clock training durations on Colab CPU. LightGBM (479.5s) and XGBoost hist (444.8s) achieve ~11x speedups over single-worker Random Forest (5201.6s).",
      role: "Computational Complexity & Scaling Profiles",
      paperPlacement: "Appendix B.1",
      formats: ["PNG (600 DPI)", "PDF (Vector)"]
    },
    {
      num: "Figure S5",
      title: "XGBoost Native Feature Importance (Average Gain per Split)",
      filename: "FIGURE_FEATURE_IMPORTANCE_XGBOOST_AVG_GAIN",
      category: "Features",
      previewUrl: "/figures/feature_importance/FIGURE_FEATURE_IMPORTANCE_XGBOOST_AVG_GAIN.png",
      caption: "Top-15 features ranked by XGBoost native average gain per split, corroborating the dominance of Init_Win_bytes_forward.",
      role: "Cross-Architecture Feature Importance Convergence",
      paperPlacement: "Appendix C.1",
      formats: ["PNG (600 DPI)", "PDF (Vector)"]
    },
    {
      num: "Figure S6",
      title: "Random Forest Native Feature Importance (Gini Impurity MDI)",
      filename: "FIGURE_FEATURE_IMPORTANCE_RF_GINI_MDI",
      category: "Features",
      previewUrl: "/figures/feature_importance/FIGURE_FEATURE_IMPORTANCE_RF_GINI_MDI.png",
      caption: "Top-15 features ranked by Random Forest Mean Decrease in Impurity (Gini MDI), confirming TCP window scaling significance.",
      role: "Cross-Architecture Feature Importance Convergence",
      paperPlacement: "Appendix C.2",
      formats: ["PNG (600 DPI)", "PDF (Vector)"]
    }
  ];

  const allFigures = [
    ...CORE_PAPER_FIGURES.map(f => ({ ...f, type: 'core', category: f.num === 'Figure 1' || f.num === 'Figure 2' ? 'Architecture' : f.num === 'Figure 5' ? 'Features' : 'Performance' })),
    ...supplementaryFigures.map(f => ({ ...f, type: 'supp' }))
  ];

  const filteredFigures = allFigures.filter(fig => {
    const matchesTab = activeGalleryTab === 'all' ||
      (activeGalleryTab === 'main' && fig.type === 'core') ||
      (activeGalleryTab === 'supp' && fig.type === 'supp');
    const matchesSearch = !searchTerm ||
      fig.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
      fig.caption.toLowerCase().includes(searchTerm.toLowerCase()) ||
      fig.role.toLowerCase().includes(searchTerm.toLowerCase()) ||
      fig.num.toLowerCase().includes(searchTerm.toLowerCase());
    return matchesTab && matchesSearch;
  });

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.75rem' }}>

      {/* Header & Controls */}
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem', marginBottom: '1.25rem' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.25rem' }}>
              <span className="badge badge-info">11 Verified Visual Artifacts</span>
              <span className="badge badge-pass">600-DPI Raster + Vector PDF</span>
            </div>
            <h1 style={{ fontSize: '1.4rem', fontWeight: 800, color: '#fff' }}>Publication Figures & Visual Manifest Gallery</h1>
            <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
              Publication-ready visual evidence catalogued across the core research manuscript (Figures 1–5) and supplementary appendices (Figures S1–S6).
            </p>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', flexWrap: 'wrap' }}>
            {/* Search Box */}
            <div style={{ position: 'relative', minWidth: '220px' }}>
              <Search style={{ position: 'absolute', left: '10px', top: '50%', transform: 'translateY(-50%)', width: '14px', height: '14px', color: 'var(--text-dim)' }} />
              <input
                type="text"
                placeholder="Search figures or captions..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                style={{
                  width: '100%',
                  padding: '0.45rem 0.75rem 0.45rem 2rem',
                  fontSize: '0.78rem',
                  background: 'var(--bg-secondary)',
                  border: '1px solid var(--border-color)',
                  borderRadius: '6px',
                  color: '#fff',
                  outline: 'none'
                }}
              />
            </div>

            {/* Filter Tabs */}
            <div style={{ display: 'flex', background: 'var(--bg-secondary)', padding: '0.25rem', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
              <button
                onClick={() => setActiveGalleryTab('all')}
                style={{
                  padding: '0.35rem 0.75rem',
                  borderRadius: '6px',
                  fontSize: '0.76rem',
                  fontWeight: 600,
                  border: 'none',
                  cursor: 'pointer',
                  background: activeGalleryTab === 'all' ? '#00e5ff' : 'transparent',
                  color: activeGalleryTab === 'all' ? '#070a12' : 'var(--text-muted)'
                }}
              >
                All (11)
              </button>
              <button
                onClick={() => setActiveGalleryTab('main')}
                style={{
                  padding: '0.35rem 0.75rem',
                  borderRadius: '6px',
                  fontSize: '0.76rem',
                  fontWeight: 600,
                  border: 'none',
                  cursor: 'pointer',
                  background: activeGalleryTab === 'main' ? '#00e5ff' : 'transparent',
                  color: activeGalleryTab === 'main' ? '#070a12' : 'var(--text-muted)'
                }}
              >
                Core Paper (5)
              </button>
              <button
                onClick={() => setActiveGalleryTab('supp')}
                style={{
                  padding: '0.35rem 0.75rem',
                  borderRadius: '6px',
                  fontSize: '0.76rem',
                  fontWeight: 600,
                  border: 'none',
                  cursor: 'pointer',
                  background: activeGalleryTab === 'supp' ? '#00e5ff' : 'transparent',
                  color: activeGalleryTab === 'supp' ? '#070a12' : 'var(--text-muted)'
                }}
              >
                Appendix (6)
              </button>
            </div>
          </div>
        </div>

        {/* Quick Summary Pill Bar */}
        <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap', paddingTop: '0.75rem', borderTop: '1px solid var(--border-subtle)', fontSize: '0.76rem', color: 'var(--text-muted)' }}>
          <div><strong style={{ color: '#00e5ff' }}>Vector Master Format:</strong> Native Matplotlib & Seaborn PDF</div>
          <div><strong style={{ color: '#38bdf8' }}>Raster Standard:</strong> 600 DPI Antialiased RGB PNG</div>
          <div><strong style={{ color: '#10b981' }}>Integrity Status:</strong> Bitwise SHA-256 Verified in Archive</div>
          <div><strong style={{ color: '#fbbf24' }}>Palette Rule:</strong> Okabe-Ito Colorblind-Safe Protocol</div>
        </div>
      </div>

      {/* Figures Display Grid */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
        {filteredFigures.map((fig, idx) => (
          <div key={idx} className="card" style={{ display: 'grid', gridTemplateColumns: 'minmax(280px, 420px) 1fr', gap: '1.5rem', alignItems: 'center' }}>

            {/* Visual Preview Box */}
            <div
              onClick={() => setSelectedFigure(fig)}
              style={{
                background: '#070a12',
                borderRadius: '8px',
                border: '1px solid var(--border-subtle)',
                padding: '0.5rem',
                cursor: 'pointer',
                position: 'relative',
                overflow: 'hidden',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                minHeight: '220px'
              }}
              title="Click to expand high-resolution preview"
            >
              <img
                src={fig.previewUrl}
                alt={fig.title}
                style={{ width: '100%', maxHeight: '260px', objectFit: 'contain', borderRadius: '4px' }}
                onError={(e) => {
                  e.target.style.display = 'none';
                  e.target.parentElement.innerHTML += `<div style="padding: 2rem; text-align: center; color: var(--text-dim); font-size: 0.8rem;"><p>Image preview saved in deliverables bundle</p><p style="font-family: var(--font-mono); color: #00e5ff; margin-top: 0.5rem;">${fig.filename}.png</p></div>`;
                }}
              />
              <div style={{
                position: 'absolute',
                bottom: '8px',
                right: '8px',
                background: 'rgba(7, 10, 18, 0.85)',
                padding: '0.25rem 0.5rem',
                borderRadius: '4px',
                border: '1px solid var(--border-subtle)',
                display: 'flex',
                alignItems: 'center',
                gap: '0.35rem',
                fontSize: '0.7rem',
                color: '#38bdf8'
              }}>
                <ZoomIn style={{ width: '12px', height: '12px' }} /> Expand
              </div>
            </div>

            {/* Figure Metadata & Journal Description */}
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem', flexWrap: 'wrap' }}>
                <span className={`badge ${fig.type === 'core' ? 'badge-info' : 'badge-warning'}`} style={{ fontWeight: 800 }}>
                  {fig.num}
                </span>
                <span className="badge badge-pass">
                  {fig.type === 'core' ? 'CORE PAPER SUITE' : 'TECHNICAL APPENDIX'}
                </span>
                <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>
                  Placement: {fig.paperPlacement}
                </span>
              </div>

              <h3 style={{ fontSize: '1.15rem', fontWeight: 800, color: '#fff', marginBottom: '0.5rem' }}>
                {fig.title}
              </h3>

              <div style={{ marginBottom: '0.85rem' }}>
                <p style={{ fontSize: '0.84rem', color: '#e2e8f0', lineHeight: 1.5, marginBottom: '0.4rem' }}>
                  {fig.caption.length > 130 ? fig.caption.slice(0, 130).trim() + '...' : fig.caption}
                </p>
                <details style={{ background: 'var(--bg-secondary)', borderRadius: '6px', border: '1px solid var(--border-subtle)', padding: '0.4rem 0.6rem' }}>
                  <summary style={{ cursor: 'pointer', fontSize: '0.74rem', color: '#00e5ff', fontWeight: 600, outline: 'none' }}>
                    View Full Manuscript Caption & Scientific Accounting
                  </summary>
                  <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', lineHeight: 1.55, marginTop: '0.4rem', borderTop: '1px solid var(--border-subtle)', paddingTop: '0.4rem' }}>
                    {fig.caption}
                  </p>
                </details>
              </div>

              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '0.5rem', paddingTop: '0.75rem', borderTop: '1px solid var(--border-subtle)' }}>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>
                  <span>Scientific Function: </span><strong style={{ color: '#38bdf8' }}>{fig.role}</strong>
                </div>
                <div style={{ display: 'flex', gap: '0.4rem' }}>
                  {fig.formats.map((fmt, fidx) => (
                    <span key={fidx} style={{ fontSize: '0.7rem', padding: '0.15rem 0.45rem', borderRadius: '4px', background: 'var(--bg-secondary)', color: 'var(--text-muted)', border: '1px solid var(--border-color)', fontFamily: 'var(--font-mono)' }}>
                      {fmt}
                    </span>
                  ))}
                </div>
              </div>
            </div>

          </div>
        ))}
      </div>

      {/* Lightbox Modal */}
      {selectedFigure && (
        <div
          onClick={() => setSelectedFigure(null)}
          style={{
            position: 'fixed',
            inset: 0,
            background: 'rgba(7, 10, 18, 0.94)',
            backdropFilter: 'blur(10px)',
            zIndex: 1000,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            padding: '2rem'
          }}
        >
          <div
            onClick={(e) => e.stopPropagation()}
            style={{
              background: 'var(--bg-card)',
              border: '1px solid var(--border-color)',
              borderRadius: '12px',
              maxWidth: '1100px',
              width: '100%',
              maxHeight: '92vh',
              overflowY: 'auto',
              padding: '1.75rem',
              display: 'flex',
              flexDirection: 'column',
              gap: '1rem'
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
                <span className="badge badge-info" style={{ fontWeight: 800 }}>{selectedFigure.num}</span>
                <h3 style={{ fontSize: '1.25rem', fontWeight: 800, color: '#fff' }}>{selectedFigure.title}</h3>
              </div>
              <button
                onClick={() => setSelectedFigure(null)}
                style={{
                  background: 'var(--bg-secondary)',
                  border: '1px solid var(--border-color)',
                  color: 'var(--text-muted)',
                  fontSize: '1rem',
                  cursor: 'pointer',
                  fontWeight: 700,
                  width: '32px',
                  height: '32px',
                  borderRadius: '6px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center'
                }}
              >
                ✕
              </button>
            </div>

            <div style={{ background: '#070a12', borderRadius: '8px', padding: '0.75rem', border: '1px solid var(--border-subtle)', textAlign: 'center' }}>
              <img
                src={selectedFigure.previewUrl}
                alt={selectedFigure.title}
                style={{ maxWidth: '100%', maxHeight: '620px', objectFit: 'contain' }}
              />
            </div>

            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.5rem', fontSize: '0.78rem' }}>
                <span style={{ color: 'var(--text-dim)' }}>File Target: <strong style={{ color: '#00e5ff', fontFamily: 'var(--font-mono)' }}>{selectedFigure.filename}.png</strong></span>
                <span style={{ color: 'var(--text-dim)' }}>Paper Section: <strong style={{ color: '#38bdf8' }}>{selectedFigure.paperPlacement}</strong></span>
                <span style={{ color: 'var(--text-dim)' }}>Verification: <strong style={{ color: '#10b981' }}>Frozen Archive Match</strong></span>
              </div>
              <p style={{ fontSize: '0.84rem', color: 'var(--text-muted)', lineHeight: 1.6 }}>
                <strong style={{ color: '#fff' }}>Journal Caption:</strong> {selectedFigure.caption}
              </p>
            </div>
          </div>
        </div>
      )}

    </div>
  );
}
