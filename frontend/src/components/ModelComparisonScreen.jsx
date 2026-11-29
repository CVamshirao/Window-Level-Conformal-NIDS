import React, { useState } from 'react';
import {
  MODEL_RUNS,
  PHASE3_PROJECTOR_METADATA,
  PHASE4_CALIBRATION_THRESHOLDS,
  OUTCOME_B_DIAGNOSTIC
} from '../data/nidsData';
import {
  Filter,
  AlertTriangle,
  ShieldCheck,
  CheckCircle,
  BarChart3,
  Cpu,
  Sliders,
  AlertOctagon,
  Layers,
  GitBranch,
  Network,
  Activity,
  CheckCircle2
} from 'lucide-react';

export default function ModelComparisonScreen() {
  const [activeSubTab, setActiveSubTab] = useState('phase2'); // 'phase2', 'phase3', 'phase4'
  const [selectedAlgo, setSelectedAlgo] = useState('ALL');
  const [selectedSeed, setSelectedSeed] = useState('ALL');
  const [selectedRule, setSelectedRule] = useState('both'); // 'default', 'm2', 'both'

  // Phase 4 Matrix state
  const [calModel, setCalModel] = useState('LightGBM');
  const [calMethod, setCalMethod] = useState('M2');
  const [calAlloc, setCalAlloc] = useState('UNIFORM');

  const filteredModels = MODEL_RUNS.filter(m => {
    if (selectedAlgo !== 'ALL' && m.algorithm !== selectedAlgo) return false;
    if (selectedSeed !== 'ALL' && m.seed.toString() !== selectedSeed) return false;
    return true;
  });

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>

      {/* Header and Sub-Tab Navigation */}
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem', marginBottom: '1rem' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.35rem', flexWrap: 'wrap' }}>
              <span className="badge badge-info">Multi-Phase Empirical Benchmarks</span>
              <span className="badge badge-pass">31/31 QA Verified</span>
              <span className="badge badge-fail">Outcome B Documented</span>
            </div>
            <h1 style={{ fontSize: '1.4rem', fontWeight: 800, color: '#fff' }}>
              Model Benchmarks: Phase 2 Ensembles, Phase 3 Projector & Phase 4 Calibration
            </h1>
            <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
              Parallel evaluation across supervised classifiers, decoupled metric projection, and window-level conformal calibration thresholds.
            </p>
          </div>

          {/* Sub-Tab Navigation Switcher */}
          <div className="tab-group">
            <button
              onClick={() => setActiveSubTab('phase2')}
              className={`tab-btn ${activeSubTab === 'phase2' ? 'active' : ''}`}
            >
              Phase 2: Tree Ensembles (9 Runs)
            </button>
            <button
              onClick={() => setActiveSubTab('phase3')}
              className={`tab-btn ${activeSubTab === 'phase3' ? 'active' : ''}`}
            >
              Phase 3: Decoupled Projector
            </button>
            <button
              onClick={() => setActiveSubTab('phase4')}
              className={`tab-btn ${activeSubTab === 'phase4' ? 'active' : ''}`}
            >
              Phase 4: Conformal Thresholds (72 Values)
            </button>
          </div>
        </div>

        {/* Parallel Branch Clarification Notice */}
        <div style={{ padding: '0.65rem 0.85rem', background: 'rgba(0, 229, 255, 0.05)', borderRadius: '6px', border: '1px solid rgba(0, 229, 255, 0.2)', fontSize: '0.78rem', color: 'var(--text-muted)' }}>
          <strong style={{ color: '#00e5ff' }}>Decoupled Architecture Note:</strong> Phase 2 supervised trees and the Phase 3 decoupled projector process the identical 73-dimensional canonical flow input in <strong>parallel branches</strong>. Phase 3 does not feed into or depend on the Phase 2 probability simplex.
        </div>
      </div>

      {/* ========================================================================= */}
      {/* SUB-TAB 1: PHASE 2 TREE ENSEMBLES (9 RUNS) */}
      {/* ========================================================================= */}
      {activeSubTab === 'phase2' && (
        <>
          {/* Filter & Rule Controls */}
          <div className="card" style={{ padding: '0.85rem 1rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.75rem' }}>
              <div style={{ display: 'flex', gap: '1rem', alignItems: 'center', flexWrap: 'wrap' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', fontSize: '0.78rem', color: 'var(--text-dim)' }}>
                  <Filter style={{ width: '13px', height: '13px' }} />
                  <span>Filters:</span>
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                  <span style={{ fontSize: '0.74rem', color: 'var(--text-muted)' }}>Algorithm:</span>
                  {['ALL', 'LightGBM', 'XGBoost', 'Random Forest'].map(algo => (
                    <button
                      key={algo}
                      onClick={() => setSelectedAlgo(algo)}
                      style={{
                        padding: '0.2rem 0.5rem',
                        borderRadius: '4px',
                        fontSize: '0.72rem',
                        fontWeight: 600,
                        border: '1px solid',
                        cursor: 'pointer',
                        borderColor: selectedAlgo === algo ? '#00e5ff' : 'var(--border-color)',
                        background: selectedAlgo === algo ? 'rgba(0, 229, 255, 0.15)' : 'transparent',
                        color: selectedAlgo === algo ? '#00e5ff' : 'var(--text-muted)'
                      }}
                    >
                      {algo}
                    </button>
                  ))}
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                  <span style={{ fontSize: '0.74rem', color: 'var(--text-muted)' }}>Seed:</span>
                  {['ALL', '2026', '2027', '2028'].map(seed => (
                    <button
                      key={seed}
                      onClick={() => setSelectedSeed(seed)}
                      style={{
                        padding: '0.2rem 0.5rem',
                        borderRadius: '4px',
                        fontSize: '0.72rem',
                        fontWeight: 600,
                        border: '1px solid',
                        cursor: 'pointer',
                        borderColor: selectedSeed === seed ? '#00e5ff' : 'var(--border-color)',
                        background: selectedSeed === seed ? 'rgba(0, 229, 255, 0.15)' : 'transparent',
                        color: selectedSeed === seed ? '#00e5ff' : 'var(--text-muted)'
                      }}
                    >
                      {seed}
                    </button>
                  ))}
                </div>
              </div>

              {/* Decision Rule Switcher */}
              <div className="tab-group">
                <button
                  onClick={() => setSelectedRule('default')}
                  className={`tab-btn ${selectedRule === 'default' ? 'active' : ''}`}
                >
                  Argmax Only
                </button>
                <button
                  onClick={() => setSelectedRule('m2')}
                  className={`tab-btn ${selectedRule === 'm2' ? 'active' : ''}`}
                >
                  Calibrated M2 Only
                </button>
                <button
                  onClick={() => setSelectedRule('both')}
                  className={`tab-btn ${selectedRule === 'both' ? 'active' : ''}`}
                >
                  Side-by-Side
                </button>
              </div>
            </div>
          </div>

          {/* Main 9-Run Comparison Table */}
          <div className="card">
            <h3 style={{ fontSize: '1.02rem', fontWeight: 700, color: '#fff', marginBottom: '0.75rem' }}>
              Phase 2 Multi-Run Evaluation Matrix (9 Checkpoints Across 3 Seeds)
            </h3>

            <div style={{ overflowX: 'auto' }}>
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Model Checkpoint</th>
                    <th>Decision Rule</th>
                    <th>Holdout Attack Acc</th>
                    <th>Macro-F1</th>
                    <th>BOT Recall (TP/366)</th>
                    <th>Slowloris Recall</th>
                    <th>SlowHTTP Recall</th>
                    <th>GoldenEye Recall</th>
                    <th>Val Benign FAR</th>
                    <th>Cal Clean FAR</th>
                    <th>Window Breaches</th>
                    <th>Risk Verdict</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredModels.map(m => {
                    const showDefault = selectedRule === 'default' || selectedRule === 'both';
                    const showM2 = selectedRule === 'm2' || selectedRule === 'both';

                    return (
                      <React.Fragment key={m.id}>
                        {showDefault && (
                          <tr>
                            <td>
                              <div style={{ fontWeight: 600, color: '#fff', fontFamily: 'var(--font-mono)', fontSize: '0.8rem' }}>{m.id}</div>
                              <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)' }}>{m.algorithm} (Seed {m.seed})</div>
                            </td>
                            <td><span className="badge badge-info">Default Argmax</span></td>
                            <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', fontWeight: 600 }}>
                              {(m.default_argmax.holdout_acc * 100).toFixed(2)}%
                            </td>
                            <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', color: '#38bdf8' }}>
                              {m.default_argmax.macro_f1.toFixed(4)}
                            </td>
                            <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', color: '#f43f5e', fontWeight: 700 }}>
                              {(m.default_argmax.bot_recall * 100).toFixed(2)}% ({m.default_argmax.bot_tp}/366)
                            </td>
                            <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', color: '#fbbf24' }}>
                              {(m.default_argmax.slowloris_recall * 100).toFixed(1)}%
                            </td>
                            <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem' }}>
                              {(m.default_argmax.slowhttp_recall * 100).toFixed(1)}%
                            </td>
                            <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem' }}>
                              {(m.default_argmax.goldeneye_recall * 100).toFixed(1)}%
                            </td>
                            <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', color: '#34d399' }}>
                              {(m.default_argmax.val_benign_far * 100).toFixed(3)}%
                            </td>
                            <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', color: 'var(--text-dim)' }}>
                              0.000%
                            </td>
                            <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem' }}>
                              0 / 14
                            </td>
                            <td><span className="badge badge-pass">Baseline</span></td>
                          </tr>
                        )}

                        {showM2 && (
                          <tr style={{ background: 'rgba(0, 229, 255, 0.03)' }}>
                            <td>
                              <div style={{ fontWeight: 600, color: '#38bdf8', fontFamily: 'var(--font-mono)', fontSize: '0.8rem' }}>{m.id}</div>
                              <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)' }}>Stage 4 M2 Calibrated</div>
                            </td>
                            <td>
                              <span className="badge" style={{ background: 'rgba(0, 229, 255, 0.15)', color: '#00e5ff', border: '1px solid rgba(0, 229, 255, 0.3)' }}>
                                Calibrated M2
                              </span>
                            </td>
                            <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', fontWeight: 700, color: '#34d399' }}>
                              {(m.calibrated_m2.holdout_acc * 100).toFixed(2)}%
                            </td>
                            <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', color: '#38bdf8', fontWeight: 700 }}>
                              {m.calibrated_m2.macro_f1.toFixed(4)}
                            </td>
                            <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', color: '#f43f5e', fontWeight: 700 }}>
                              {(m.calibrated_m2.bot_recall * 100).toFixed(2)}% ({m.calibrated_m2.bot_tp}/366)
                            </td>
                            <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', color: '#34d399', fontWeight: 700 }}>
                              {(m.calibrated_m2.slowloris_recall * 100).toFixed(1)}%
                            </td>
                            <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem' }}>
                              {(m.calibrated_m2.slowhttp_recall * 100).toFixed(1)}%
                            </td>
                            <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem' }}>
                              {(m.calibrated_m2.goldeneye_recall * 100).toFixed(1)}%
                            </td>
                            <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', color: '#fbbf24' }}>
                              {(m.calibrated_m2.val_benign_far * 100).toFixed(3)}%
                            </td>
                            <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', color: '#f87171', fontWeight: 700 }}>
                              {(m.calibrated_m2.cal_clean_far * 100).toFixed(3)}%
                            </td>
                            <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', color: '#f87171', fontWeight: 700 }}>
                              14 / 14 (100%)
                            </td>
                            <td><span className="badge badge-fail">Outcome B</span></td>
                          </tr>
                        )}
                      </React.Fragment>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}

      {/* ========================================================================= */}
      {/* SUB-TAB 2: PHASE 3 DECOUPLED METRIC PROJECTOR */}
      {/* ========================================================================= */}
      {activeSubTab === 'phase3' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>

          {/* Phase 3 Specs Overview */}
          <div className="card">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem', flexWrap: 'wrap', gap: '0.5rem' }}>
              <div>
                <h3 style={{ fontSize: '1.1rem', fontWeight: 700, color: '#fff' }}>
                  Phase 3: Decoupled Projector Architecture & Mathematical Census
                </h3>
                <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                  Certified clean-kernel parameter census: exactly 6,944 trainable parameters with unit hypersphere projection.
                </p>
              </div>
              <span className="badge badge-pass">Exact 6,944 Parameters Certified</span>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '0.85rem', marginBottom: '1.25rem' }}>
              <div style={{ background: 'var(--bg-secondary)', padding: '0.75rem', borderRadius: '6px', border: '1px solid var(--border-color)' }}>
                <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Input Dimensionality</div>
                <div style={{ fontFamily: 'var(--font-mono)', fontSize: '1.1rem', fontWeight: 700, color: '#38bdf8' }}>73 Canonical Features</div>
                <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>RobustScaled: (x - median) / IQR</div>
              </div>

              <div style={{ background: 'var(--bg-secondary)', padding: '0.75rem', borderRadius: '6px', border: '1px solid var(--border-color)' }}>
                <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Latent Embedding Space</div>
                <div style={{ fontFamily: 'var(--font-mono)', fontSize: '1.1rem', fontWeight: 700, color: '#c084fc' }}>32-Dimensional</div>
                <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>L2 Unit Hypersphere S^31</div>
              </div>

              <div style={{ background: 'var(--bg-secondary)', padding: '0.75rem', borderRadius: '6px', border: '1px solid var(--border-color)' }}>
                <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Loss Objective</div>
                <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.95rem', fontWeight: 700, color: '#34d399' }}>S-BTW-PCO</div>
                <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>Pairwise cosine + tail penalty</div>
              </div>

              <div style={{ background: 'var(--bg-secondary)', padding: '0.75rem', borderRadius: '6px', border: '1px solid var(--border-color)' }}>
                <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Scoring Metric</div>
                <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.95rem', fontWeight: 700, color: '#00e5ff' }}>s(x) = 1.0 - cos(&theta;)</div>
                <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>Bounded range: [0.0, 2.0]</div>
              </div>
            </div>

            {/* Layer Census Table */}
            <h4 style={{ fontSize: '0.92rem', fontWeight: 700, color: '#fff', marginBottom: '0.5rem' }}>
              Detailed Layer Breakdown & Weight Parameter Census
            </h4>
            <div style={{ overflowX: 'auto' }}>
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Layer Name</th>
                    <th>PyTorch Specification</th>
                    <th>Trainable Parameters</th>
                    <th>Functional Description</th>
                  </tr>
                </thead>
                <tbody>
                  {PHASE3_PROJECTOR_METADATA.layers.map((l, idx) => (
                    <tr key={idx}>
                      <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 600, color: '#38bdf8' }}>{l.name}</td>
                      <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem' }}>{l.spec}</td>
                      <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', fontWeight: 700, color: l.params > 0 ? '#fff' : 'var(--text-dim)' }}>
                        {l.params.toLocaleString()}
                      </td>
                      <td style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>{l.desc}</td>
                    </tr>
                  ))}
                  <tr style={{ background: 'rgba(0, 229, 255, 0.05)' }}>
                    <td colSpan="2" style={{ fontWeight: 700, color: '#00e5ff' }}>TOTAL TRAINABLE PARAMETERS</td>
                    <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 800, color: '#00e5ff', fontSize: '0.9rem' }}>6,944</td>
                    <td style={{ fontSize: '0.78rem', color: '#34d399', fontWeight: 600 }}>✓ Verified by AST Compilation and Unit Test QA</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          {/* Centroid Distance & Scoring Formulation */}
          <div className="card">
            <h3 style={{ fontSize: '1.02rem', fontWeight: 700, color: '#fff', marginBottom: '0.5rem' }}>
              Transformed Metric Scoring & Centroid Distance Formula
            </h3>
            <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)', lineHeight: 1.6, marginBottom: '0.85rem' }}>
              The non-conformity score s(x) measures deviation from the global benign reference centroid c<sub>train</sub> &isin; &Sopf;<sup>31</sup> on the 32-dimensional unit hypersphere:
            </p>

            <div style={{ padding: '0.75rem 1rem', background: 'var(--bg-secondary)', borderRadius: '6px', border: '1px solid var(--border-color)', fontFamily: 'var(--font-mono)', fontSize: '0.88rem', color: '#00e5ff', marginBottom: '1rem', textAlign: 'center' }}>
              {"s(x) = 1.0 - ⟨h(x), c_train⟩ = 1.0 - cos(θ) where ||h(x)||_2 = 1.0, ||c_train||_2 = 1.0"}
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: '0.85rem' }}>
              <div style={{ background: 'rgba(16, 185, 129, 0.06)', padding: '0.75rem', borderRadius: '6px', border: '1px solid rgba(16, 185, 129, 0.25)' }}>
                <div style={{ fontSize: '0.78rem', fontWeight: 700, color: '#34d399', marginBottom: '0.2rem' }}>
                  Minimum Non-Conformity: s(x) = 0.0
                </div>
                <div style={{ fontSize: '0.74rem', color: 'var(--text-muted)' }}>
                  cos(&theta;) = 1.0: Flow vector is collinear with benign centroid (normal traffic).
                </div>
              </div>

              <div style={{ background: 'rgba(56, 189, 248, 0.06)', padding: '0.75rem', borderRadius: '6px', border: '1px solid rgba(56, 189, 248, 0.25)' }}>
                <div style={{ fontSize: '0.78rem', fontWeight: 700, color: '#38bdf8', marginBottom: '0.2rem' }}>
                  Orthogonal Alignment: s(x) = 1.0
                </div>
                <div style={{ fontSize: '0.74rem', color: 'var(--text-muted)' }}>
                  cos(&theta;) = 0.0: Flow is uncorrelated with benign centroid.
                </div>
              </div>

              <div style={{ background: 'rgba(244, 63, 94, 0.06)', padding: '0.75rem', borderRadius: '6px', border: '1px solid rgba(244, 63, 94, 0.25)' }}>
                <div style={{ fontSize: '0.78rem', fontWeight: 700, color: '#fb7185', marginBottom: '0.2rem' }}>
                  Maximum Non-Conformity: s(x) = 2.0
                </div>
                <div style={{ fontSize: '0.74rem', color: 'var(--text-muted)' }}>
                  cos(&theta;) = -1.0: Flow is diametrically opposite to benign centroid (extreme anomaly).
                </div>
              </div>
            </div>
          </div>

        </div>
      )}

      {/* ========================================================================= */}
      {/* SUB-TAB 3: PHASE 4 CONFORMAL THRESHOLDS (72 VALUES) */}
      {/* ========================================================================= */}
      {activeSubTab === 'phase4' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>

          {/* Threshold Matrix Controls */}
          <div className="card">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', flexWrap: 'wrap', gap: '0.75rem' }}>
              <div>
                <h3 style={{ fontSize: '1.1rem', fontWeight: 700, color: '#fff' }}>
                  Phase 4: Conformal Calibration Threshold Grid (72 Exact Values)
                </h3>
                <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                  Authoritative decision thresholds loaded from <code style={{ color: '#00e5ff' }}>calibration_thresholds.json</code> (SHA-256: 2b6f9671...).
                </p>
              </div>

              {/* Selector Controls */}
              <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                <select
                  value={calModel}
                  onChange={(e) => setCalModel(e.target.value)}
                  style={{
                    background: 'var(--bg-secondary)',
                    border: '1px solid var(--border-color)',
                    color: '#fff',
                    padding: '0.35rem 0.65rem',
                    borderRadius: '6px',
                    fontSize: '0.78rem',
                    fontWeight: 600
                  }}
                >
                  <option value="LightGBM">Model: LightGBM</option>
                  <option value="XGBoost">Model: XGBoost</option>
                  <option value="Random Forest">Model: Random Forest</option>
                </select>

                <select
                  value={calMethod}
                  onChange={(e) => setCalMethod(e.target.value)}
                  style={{
                    background: 'var(--bg-secondary)',
                    border: '1px solid var(--border-color)',
                    color: '#fff',
                    padding: '0.35rem 0.65rem',
                    borderRadius: '6px',
                    fontSize: '0.78rem',
                    fontWeight: 600
                  }}
                >
                  <option value="M1">Method M1 (Uniform Tier 1)</option>
                  <option value="M2">Method M2 (Calibrated)</option>
                </select>

                <select
                  value={calAlloc}
                  onChange={(e) => setCalAlloc(e.target.value)}
                  style={{
                    background: 'var(--bg-secondary)',
                    border: '1px solid var(--border-color)',
                    color: '#fff',
                    padding: '0.35rem 0.65rem',
                    borderRadius: '6px',
                    fontSize: '0.78rem',
                    fontWeight: 600
                  }}
                >
                  <option value="UNIFORM">Allocation: Uniform</option>
                  <option value="SEVERITY_WEIGHTED">Allocation: Severity-Weighted</option>
                </select>
              </div>
            </div>

            {/* Active Threshold Values Table */}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem', flexWrap: 'wrap', gap: '0.5rem' }}>
              <span style={{ fontSize: '0.85rem', fontWeight: 700, color: '#fff' }}>Calibrated Attack Channel Thresholds</span>
              <span className="badge badge-pass" style={{ fontSize: '0.68rem' }}>Strict Rule: Alert iff s(x) &gt; &tau;<sub>c</sub></span>
            </div>
            <div style={{ overflowX: 'auto', marginBottom: '1.25rem' }}>
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Channel ID</th>
                    <th>Attack Category</th>
                    <th>Attack Severity</th>
                    <th>Operational Threshold (&tau;_c)</th>
                    <th>Rejection Decision Rule</th>
                  </tr>
                </thead>
                <tbody>
                  {PHASE4_CALIBRATION_THRESHOLDS.attackChannels.map(ch => {
                    const thVal = PHASE4_CALIBRATION_THRESHOLDS[calModel]?.[calMethod]?.[calAlloc]?.[ch.id.toString()] ?? 0;
                    return (
                      <tr key={ch.id}>
                        <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 700 }}>Ch {ch.id}</td>
                        <td style={{ fontWeight: 700, color: '#fff' }}>{ch.name}</td>
                        <td>
                          <span className={`badge ${ch.severity === 'Critical' ? 'badge-fail' : 'badge-warning'}`}>
                            {ch.severity}
                          </span>
                        </td>
                        <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 800, color: '#00e5ff', fontSize: '0.9rem' }}>
                          {thVal.toFixed(6)}
                        </td>
                        <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.78rem', color: '#38bdf8' }}>
                          s(x) &gt; {thVal.toFixed(6)} &rArr; ALERT
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>

            {/* Visual Threshold Distribution Bars */}
            <div style={{ background: 'var(--bg-secondary)', padding: '1rem', borderRadius: '8px', border: '1px solid var(--border-subtle)', marginBottom: '1.25rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.65rem' }}>
                <span style={{ fontSize: '0.82rem', fontWeight: 700, color: '#fff' }}>
                  Visual Decision Boundary Distribution: {calModel} &bull; {calMethod} &bull; {calAlloc}
                </span>
                <span style={{ fontSize: '0.72rem', color: '#00e5ff', fontFamily: 'var(--font-mono)' }}>Metric Range: s(x) &isin; [0.0, 2.0]</span>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '0.75rem' }}>
                {PHASE4_CALIBRATION_THRESHOLDS.attackChannels.map(ch => {
                  const thVal = PHASE4_CALIBRATION_THRESHOLDS[calModel]?.[calMethod]?.[calAlloc]?.[ch.id.toString()] ?? 0;
                  const pct = Math.min(100, (thVal / 2.0) * 100);
                  return (
                    <div key={ch.id} style={{ background: 'rgba(0,0,0,0.3)', padding: '0.6rem 0.75rem', borderRadius: '6px', border: '1px solid var(--border-color)' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.72rem', marginBottom: '0.25rem' }}>
                        <span style={{ fontWeight: 600, color: '#fff' }}>Ch {ch.id}: {ch.name}</span>
                        <span style={{ fontFamily: 'var(--font-mono)', fontWeight: 700, color: '#00e5ff' }}>
                          &tau; = {thVal.toFixed(4)}
                        </span>
                      </div>
                      <div style={{ height: '7px', background: 'rgba(255,255,255,0.06)', borderRadius: '3px', overflow: 'hidden' }}>
                        <div style={{
                          width: `${pct}%`,
                          height: '100%',
                          background: ch.severity === 'Critical' ? 'linear-gradient(90deg, #f43f5e 0%, #fb7185 100%)' : 'linear-gradient(90deg, #00e5ff 0%, #38bdf8 100%)',
                          borderRadius: '3px'
                        }} />
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Threshold Full 72-Grid Drawer */}
            <details style={{ marginTop: '0.5rem', background: 'var(--bg-secondary)', borderRadius: '6px', border: '1px solid var(--border-color)', padding: '0.75rem 1rem' }}>
              <summary style={{ cursor: 'pointer', fontWeight: 700, fontSize: '0.82rem', color: '#00e5ff', outline: 'none' }}>
                &rtrif; View Complete 72-Threshold Matrix (All 3 Models &times; M1/M2 &times; Uniform/Severity)
              </summary>
              <div style={{ overflowX: 'auto', marginTop: '0.75rem' }}>
                <table className="data-table" style={{ fontSize: '0.75rem' }}>
                  <thead>
                    <tr>
                      <th>Model</th>
                      <th>Method</th>
                      <th>Allocation</th>
                      <th>Ch 1 (FTP)</th>
                      <th>Ch 2 (Slowloris)</th>
                      <th>Ch 3 (SlowHTTP)</th>
                      <th>Ch 4 (GoldenEye)</th>
                      <th>Ch 5 (Web)</th>
                      <th>Ch 6 (Bot)</th>
                    </tr>
                  </thead>
                  <tbody>
                    {['LightGBM', 'XGBoost', 'Random Forest'].map(m => (
                      <React.Fragment key={m}>
                        {['M1', 'M2'].map(method => (
                          ['UNIFORM', 'SEVERITY_WEIGHTED'].map(alloc => {
                            const row = PHASE4_CALIBRATION_THRESHOLDS[m][method][alloc];
                            return (
                              <tr key={`${m}-${method}-${alloc}`} style={{ background: (calModel === m && calMethod === method && calAlloc === alloc) ? 'rgba(0, 229, 255, 0.08)' : 'transparent' }}>
                                <td style={{ fontWeight: 600, color: '#fff' }}>{m}</td>
                                <td><span className="badge badge-info">{method}</span></td>
                                <td style={{ fontSize: '0.72rem', color: 'var(--text-dim)' }}>{alloc}</td>
                                <td style={{ fontFamily: 'var(--font-mono)' }}>{row['1'].toFixed(4)}</td>
                                <td style={{ fontFamily: 'var(--font-mono)' }}>{row['2'].toFixed(4)}</td>
                                <td style={{ fontFamily: 'var(--font-mono)' }}>{row['3'].toFixed(4)}</td>
                                <td style={{ fontFamily: 'var(--font-mono)' }}>{row['4'].toFixed(4)}</td>
                                <td style={{ fontFamily: 'var(--font-mono)' }}>{row['5'].toFixed(4)}</td>
                                <td style={{ fontFamily: 'var(--font-mono)' }}>{row['6'].toFixed(4)}</td>
                              </tr>
                            );
                          })
                        ))}
                      </React.Fragment>
                    ))}
                  </tbody>
                </table>
              </div>
            </details>
          </div>

          {/* Strict Inequality Boundary Card */}
          <div className="card" style={{ borderLeft: '4px solid #10b981' }}>
            <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: '#34d399', marginBottom: '0.35rem' }}>
              Strict Rejection Rule Protocol: s(x) &gt; &tau;_c
            </h4>
            <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)', lineHeight: 1.6 }}>
              In accordance with Methodology v3.2.3 and Final Clarification Erratum E6–E7, conformal boundary assertions mandate a <strong>strict inequality</strong>.
              Scores exactly equal to the calibrated threshold &tau;<sub>c</sub> evaluate to <strong>NO ALERT</strong> (p(&tau;) &gt; &alpha;<sub>c</sub>).
              This boundary convention was independently verified across all test fixtures during QA (E06 &amp; E07 assertions: s = &tau; &rarr; 0 alerts, s = &tau; + 10<sup>-6</sup> &rarr; 1 alert).
            </p>
          </div>

        </div>
      )}

    </div>
  );
}
