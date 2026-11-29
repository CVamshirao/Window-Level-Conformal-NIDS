import React from 'react';
import { 
  PROJECT_METADATA, 
  PARALLEL_ARCHITECTURE_INFO, 
  PHASE3_PROJECTOR_METADATA, 
  DATASET_PARTITIONS, 
  SOFTWARE_QA_CERTIFICATION,
  OUTCOME_B_DIAGNOSTIC
} from '../data/nidsData';
import { 
  Shield, 
  AlertTriangle, 
  AlertOctagon, 
  CheckCircle2, 
  Database, 
  Cpu, 
  Activity, 
  ArrowRight, 
  GitBranch, 
  Layers, 
  FileCheck,
  Lock
} from 'lucide-react';

export default function OverviewScreen({ setActiveTab }) {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
      
      {/* SECTION A: HEADER */}
      <div className="card" style={{ padding: '1.1rem 1.4rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.75rem' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.2rem' }}>
              <div style={{ width: '8px', height: '8px', borderRadius: '50%', background: '#00e5ff', boxShadow: '0 0 6px #00e5ff' }} />
              <h1 style={{ fontSize: '1.35rem', fontWeight: 800, color: '#fff', letterSpacing: '-0.02em', margin: 0 }}>
                NIDS Research Monitor
              </h1>
              <span className="badge badge-info" style={{ fontSize: '0.65rem' }}>OFFLINE EVALUATION</span>
            </div>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', margin: 0 }}>
              Dual-Corpus Flow-Based Network Intrusion Benchmark &bull; M.Tech Dissertation
            </p>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', flexWrap: 'wrap' }}>
            <span style={{ fontSize: '0.72rem', padding: '0.25rem 0.55rem', borderRadius: '4px', background: 'var(--bg-secondary)', border: '1px solid var(--border-color)', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>
              Evaluation: <strong style={{ color: '#38bdf8' }}>CIC-IDS2017</strong>
            </span>
          </div>
        </div>
      </div>

      {/* SECTION B: FOUR TELEMETRY KPI CARDS */}
      <div className="grid-cols-4">
        
        <div className="card" style={{ borderLeft: '3px solid #00e5ff', padding: '1rem', position: 'relative', overflow: 'hidden' }}>
          <div style={{ position: 'absolute', top: 0, right: 0, width: '60px', height: '60px', background: 'radial-gradient(circle, rgba(0,229,255,0.08) 0%, transparent 70%)' }} />
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.35rem' }}>
            <span style={{ fontSize: '0.68rem', color: 'var(--text-dim)', textTransform: 'uppercase', letterSpacing: '0.05em', fontWeight: 700 }}>
              Training Corpus
            </span>
            <div style={{ width: '28px', height: '28px', borderRadius: '6px', background: 'rgba(0, 229, 255, 0.1)', border: '1px solid rgba(0, 229, 255, 0.25)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <Database style={{ width: '15px', height: '15px', color: '#00e5ff' }} />
            </div>
          </div>
          <div style={{ fontFamily: 'var(--font-mono)', fontSize: '1.45rem', fontWeight: 800, color: '#fff', letterSpacing: '-0.02em' }}>
            3,466,190
          </div>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginTop: '0.3rem', fontSize: '0.72rem', color: 'var(--text-muted)' }}>
            <span>Network Flows</span>
            <span style={{ color: 'var(--text-dim)', fontWeight: 500 }}>Preprocessed Benchmark</span>
          </div>
        </div>

        <div className="card" style={{ borderLeft: '3px solid #38bdf8', padding: '1rem', position: 'relative', overflow: 'hidden' }}>
          <div style={{ position: 'absolute', top: 0, right: 0, width: '60px', height: '60px', background: 'radial-gradient(circle, rgba(56,189,248,0.08) 0%, transparent 70%)' }} />
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.35rem' }}>
            <span style={{ fontSize: '0.68rem', color: 'var(--text-dim)', textTransform: 'uppercase', letterSpacing: '0.05em', fontWeight: 700 }}>
              Input Feature Schema
            </span>
            <div style={{ width: '28px', height: '28px', borderRadius: '6px', background: 'rgba(56, 189, 248, 0.1)', border: '1px solid rgba(56, 189, 248, 0.25)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <Activity style={{ width: '15px', height: '15px', color: '#38bdf8' }} />
            </div>
          </div>
          <div style={{ fontFamily: 'var(--font-mono)', fontSize: '1.45rem', fontWeight: 800, color: '#fff', letterSpacing: '-0.02em' }}>
            73 Features
          </div>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginTop: '0.3rem', fontSize: '0.72rem', color: 'var(--text-muted)' }}>
            <span>Transport Ports Purged</span>
            <span style={{ color: '#38bdf8', fontWeight: 600 }}>Anti-Leakage</span>
          </div>
        </div>

        <div className="card" style={{ borderLeft: '3px solid #a855f7', padding: '1rem', position: 'relative', overflow: 'hidden' }}>
          <div style={{ position: 'absolute', top: 0, right: 0, width: '60px', height: '60px', background: 'radial-gradient(circle, rgba(168,85,247,0.08) 0%, transparent 70%)' }} />
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.35rem' }}>
            <span style={{ fontSize: '0.68rem', color: 'var(--text-dim)', textTransform: 'uppercase', letterSpacing: '0.05em', fontWeight: 700 }}>
              Ensemble Checkpoints
            </span>
            <div style={{ width: '28px', height: '28px', borderRadius: '6px', background: 'rgba(168, 85, 247, 0.1)', border: '1px solid rgba(168, 85, 247, 0.25)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <Cpu style={{ width: '15px', height: '15px', color: '#a855f7' }} />
            </div>
          </div>
          <div style={{ fontFamily: 'var(--font-mono)', fontSize: '1.45rem', fontWeight: 800, color: '#fff', letterSpacing: '-0.02em' }}>
            9 Models
          </div>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginTop: '0.3rem', fontSize: '0.72rem', color: 'var(--text-muted)' }}>
            <span>LGBM, XGB, RF &times; 3</span>
            <span style={{ color: '#a855f7', fontWeight: 600 }}>Seeds 2026-28</span>
          </div>
        </div>

        <div className="card" style={{ borderLeft: '3px solid #10b981', padding: '1rem', position: 'relative', overflow: 'hidden' }}>
          <div style={{ position: 'absolute', top: 0, right: 0, width: '60px', height: '60px', background: 'radial-gradient(circle, rgba(16,185,129,0.08) 0%, transparent 70%)' }} />
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.35rem' }}>
            <span style={{ fontSize: '0.68rem', color: 'var(--text-dim)', textTransform: 'uppercase', letterSpacing: '0.05em', fontWeight: 700 }}>
              Independent QA Audit
            </span>
            <div style={{ width: '28px', height: '28px', borderRadius: '6px', background: 'rgba(16, 185, 129, 0.1)', border: '1px solid rgba(16, 185, 129, 0.25)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <CheckCircle2 style={{ width: '15px', height: '15px', color: '#10b981' }} />
            </div>
          </div>
          <div style={{ fontFamily: 'var(--font-mono)', fontSize: '1.45rem', fontWeight: 800, color: '#10b981', letterSpacing: '-0.02em' }}>
            31 / 31 Passed
          </div>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginTop: '0.3rem', fontSize: '0.72rem', color: 'var(--text-muted)' }}>
            <span>Outcome A Certified</span>
            <span style={{ color: '#10b981', fontWeight: 600 }}>100% Pass Rate</span>
          </div>
        </div>

      </div>

      {/* SECTION C: PRIMARY RESEARCH FINDING vs SOFTWARE QA STATUS */}
      <div style={{ display: 'grid', gridTemplateColumns: '1.6fr 1.1fr', gap: '1rem' }}>
        
        {/* Outcome B Finding */}
        <div className="card" style={{ 
          border: '1px solid rgba(239, 68, 68, 0.4)', 
          background: 'linear-gradient(135deg, rgba(239, 68, 68, 0.05) 0%, rgba(17, 23, 38, 0.95) 100%)',
          padding: '1.1rem'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.5rem', flexWrap: 'wrap', gap: '0.4rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
              <span className="badge badge-fail" style={{ fontWeight: 800 }}>PRIMARY RESEARCH FINDING</span>
              <span style={{ fontSize: '0.74rem', color: '#f87171', fontWeight: 600 }}>Empirical Statistical Trade-Off</span>
            </div>
            <span style={{ fontSize: '0.68rem', fontFamily: 'var(--font-mono)', color: 'var(--text-dim)' }}>Zero Retraining Policy</span>
          </div>

          <h3 style={{ fontSize: '1.05rem', fontWeight: 800, color: '#fff', marginBottom: '0.35rem' }}>
            Outcome B: Method M2 False-Alarm Budget Constraint Breach
          </h3>
          <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', lineHeight: 1.5, marginBottom: '0.75rem' }}>
            Window-level conformal calibration (M2) substantially recovers stealthy attack detection on holdout traffic, but incurs continuous false alarms across normal traffic windows, breaching the operational &le;1.0% budget.
          </p>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '0.5rem' }}>
            <div style={{ background: 'rgba(0,0,0,0.35)', padding: '0.45rem 0.6rem', borderRadius: '5px', border: '1px solid rgba(239, 68, 68, 0.2)' }}>
              <div style={{ fontSize: '0.65rem', color: '#f87171' }}>Clean Window Breach</div>
              <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.9rem', fontWeight: 700, color: '#fff' }}>14 / 14 (100%)</div>
            </div>
            <div style={{ background: 'rgba(0,0,0,0.35)', padding: '0.45rem 0.6rem', borderRadius: '5px', border: '1px solid rgba(239, 68, 68, 0.2)' }}>
              <div style={{ fontSize: '0.65rem', color: '#f87171' }}>GBDT Clean FAR</div>
              <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.9rem', fontWeight: 700, color: '#fff' }}>2.0% &ndash; 4.1%</div>
              <div style={{ fontSize: '0.62rem', color: 'var(--text-dim)' }}>Budget: &le;1.0%</div>
            </div>
            <div style={{ background: 'rgba(0,0,0,0.35)', padding: '0.45rem 0.6rem', borderRadius: '5px', border: '1px solid rgba(239, 68, 68, 0.2)' }}>
              <div style={{ fontSize: '0.65rem', color: '#f87171' }}>RF Clean FAR</div>
              <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.9rem', fontWeight: 700, color: '#fff' }}>14.2% &ndash; 15.1%</div>
              <div style={{ fontSize: '0.62rem', color: 'var(--text-dim)' }}>Budget: &le;1.0%</div>
            </div>
            <div style={{ background: 'rgba(0,0,0,0.35)', padding: '0.45rem 0.6rem', borderRadius: '5px', border: '1px solid rgba(16, 185, 129, 0.2)' }}>
              <div style={{ fontSize: '0.65rem', color: '#34d399' }}>Slowloris Recall</div>
              <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.9rem', fontWeight: 700, color: '#34d399' }}>59.9% &rarr; 76.8%</div>
              <div style={{ fontSize: '0.62rem', color: 'var(--text-dim)' }}>+16.8% Recovery</div>
            </div>
          </div>
        </div>

        {/* Outcome A Software QA Acceptance */}
        <div className="card" style={{ 
          border: '1px solid rgba(16, 185, 129, 0.35)', 
          background: 'linear-gradient(135deg, rgba(16, 185, 129, 0.05) 0%, rgba(15, 22, 38, 0.95) 100%)',
          padding: '1.1rem',
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'space-between'
        }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.4rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                <span className="badge badge-pass" style={{ fontWeight: 800 }}>SOFTWARE QA AUDIT</span>
                <span className="badge badge-info" style={{ fontSize: '0.65rem' }}>100% REAL DATA</span>
              </div>
              <span style={{ fontSize: '0.7rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>28 Nov 2026</span>
            </div>
            <h4 style={{ fontSize: '1rem', fontWeight: 800, color: '#fff', marginBottom: '0.35rem' }}>
              Outcome A: Full Software QA Acceptance
            </h4>
            <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', lineHeight: 1.5, marginBottom: '0.65rem' }}>
              Independent QA adjudicated by GLM Reviewer R3. All pipeline code, test harnesses, and mathematical invariants verified defect-free on authentic empirical network traffic.
            </p>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem' }}>
              <span style={{ fontSize: '0.7rem', padding: '0.2rem 0.5rem', borderRadius: '4px', background: 'rgba(16, 185, 129, 0.1)', color: '#34d399', border: '1px solid rgba(16, 185, 129, 0.25)', fontWeight: 600 }}>
                ✓ 31/31 Tests Passed (100%)
              </span>
              <span style={{ fontSize: '0.7rem', padding: '0.2rem 0.5rem', borderRadius: '4px', background: 'rgba(0, 229, 255, 0.1)', color: '#00e5ff', border: '1px solid rgba(0, 229, 255, 0.25)', fontWeight: 600 }}>
                ✓ Zero Synthetic Data Used
              </span>
              <span style={{ fontSize: '0.7rem', padding: '0.2rem 0.5rem', borderRadius: '4px', background: 'var(--bg-secondary)', color: 'var(--text-main)', border: '1px solid var(--border-color)' }}>
                ✓ Conditions G1–G4 Closed
              </span>
              <span style={{ fontSize: '0.7rem', padding: '0.2rem 0.5rem', borderRadius: '4px', background: 'var(--bg-secondary)', color: 'var(--text-main)', border: '1px solid var(--border-color)' }}>
                ✓ 100% Binary Hash Match
              </span>
            </div>
          </div>

          <div style={{ paddingTop: '0.6rem', borderTop: '1px solid var(--border-subtle)', marginTop: '0.6rem', display: 'flex', justifyContent: 'flex-end' }}>
            <button
              onClick={() => setActiveTab('audit')}
              style={{
                background: 'transparent',
                border: 'none',
                color: '#00e5ff',
                fontSize: '0.74rem',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '0.25rem',
                fontWeight: 600
              }}
            >
              View QA Certificate <ArrowRight style={{ width: '12px', height: '12px' }} />
            </button>
          </div>
        </div>

      </div>

      {/* SECTION D: THREE-PHASE PARALLEL PIPELINE TOPOLOGY */}
      <div className="card" style={{ padding: '1.1rem 1.4rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem', flexWrap: 'wrap', gap: '0.5rem' }}>
          <div>
            <span className="badge badge-info" style={{ fontSize: '0.65rem', marginBottom: '0.2rem' }}>DATA PIPELINE TOPOLOGY</span>
            <h2 style={{ fontSize: '1.08rem', fontWeight: 800, color: '#fff', margin: 0 }}>
              Three-Phase Dual-Branch Architecture
            </h2>
          </div>
          <span style={{ fontSize: '0.72rem', color: '#00e5ff', fontFamily: 'var(--font-mono)' }}>
            Independent Parallel Processing &bull; Zero Cascade
          </span>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '0.85rem' }}>
          
          <div style={{ background: 'var(--bg-secondary)', borderRadius: '6px', border: '1px solid var(--border-color)', padding: '0.85rem', display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.35rem' }}>
                <span className="badge badge-info" style={{ fontSize: '0.65rem' }}>Branch A: Supervised</span>
                <span style={{ fontSize: '0.68rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>x &isin; &real;<sup>73</sup></span>
              </div>
              <h4 style={{ fontSize: '0.92rem', fontWeight: 700, color: '#38bdf8', marginBottom: '0.3rem' }}>
                Phase 2: Tree Ensembles
              </h4>
              <p style={{ fontSize: '0.76rem', color: 'var(--text-muted)', lineHeight: 1.45, marginBottom: '0.5rem' }}>
                LightGBM, XGBoost, and RF trained under unweighted natural priors across 3 seeds.
              </p>
            </div>
            <div style={{ padding: '0.35rem 0.55rem', background: 'rgba(0,0,0,0.3)', borderRadius: '4px', fontSize: '0.72rem', fontFamily: 'var(--font-mono)', color: '#38bdf8' }}>
              Output: Posterior Probabilities &isin; &Delta;<sup>6</sup>
            </div>
          </div>

          <div style={{ background: 'var(--bg-secondary)', borderRadius: '6px', border: '1px solid var(--border-color)', padding: '0.85rem', display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.35rem' }}>
                <span className="badge" style={{ background: 'rgba(192, 132, 252, 0.15)', color: '#c084fc', border: '1px solid rgba(192, 132, 252, 0.3)', fontSize: '0.65rem' }}>
                  Branch B: Metric Space
                </span>
                <span style={{ fontSize: '0.68rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>x &isin; &real;<sup>73</sup></span>
              </div>
              <h4 style={{ fontSize: '0.92rem', fontWeight: 700, color: '#c084fc', marginBottom: '0.3rem' }}>
                Phase 3: Decoupled Projector
              </h4>
              <p style={{ fontSize: '0.76rem', color: 'var(--text-muted)', lineHeight: 1.45, marginBottom: '0.5rem' }}>
                Neural network (6,944 parameters: 73&rarr;64&rarr;32) trained via S-BTW-PCO loss.
              </p>
            </div>
            <div style={{ padding: '0.35rem 0.55rem', background: 'rgba(0,0,0,0.3)', borderRadius: '4px', fontSize: '0.72rem', fontFamily: 'var(--font-mono)', color: '#c084fc' }}>
              Output: Distance Score s(x) = 1 &minus; cos(&theta;) &isin; [0, 2]
            </div>
          </div>

          <div style={{ background: 'var(--bg-secondary)', borderRadius: '6px', border: '1px solid var(--border-color)', padding: '0.85rem', display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.35rem' }}>
                <span className="badge badge-pass" style={{ fontSize: '0.65rem' }}>Downstream Calibration Gate</span>
                <span style={{ fontSize: '0.68rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>15-Min Windows</span>
              </div>
              <h4 style={{ fontSize: '0.92rem', fontWeight: 700, color: '#34d399', marginBottom: '0.3rem' }}>
                Phase 4: Conformal Calibration
              </h4>
              <p style={{ fontSize: '0.76rem', color: 'var(--text-muted)', lineHeight: 1.45, marginBottom: '0.5rem' }}>
                Applies 72 frozen calibration thresholds across 6 attack channels.
              </p>
            </div>
            <div style={{ padding: '0.35rem 0.55rem', background: 'rgba(0,0,0,0.3)', borderRadius: '4px', fontSize: '0.72rem', fontFamily: 'var(--font-mono)', color: '#34d399' }}>
              Gate: Alert iff s(x) &gt; &tau;<sub>c</sub>
            </div>
          </div>

        </div>
      </div>

      {/* SECTION E: MODEL COMPARISON & DUAL VISUALIZATIONS */}
      <div className="card" style={{ padding: '1.1rem 1.4rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.65rem', flexWrap: 'wrap', gap: '0.5rem' }}>
          <div>
            <h2 style={{ fontSize: '1.08rem', fontWeight: 800, color: '#fff', margin: 0 }}>
              Primary Model Benchmarks & Outcome Summary
            </h2>
            <p style={{ fontSize: '0.76rem', color: 'var(--text-muted)', margin: 0 }}>
              Cross-seed performance comparison (Seeds 2026, 2027, 2028) on campaign holdout traffic.
            </p>
          </div>
          <button
            onClick={() => setActiveTab('models')}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.35rem',
              padding: '0.3rem 0.65rem',
              borderRadius: '6px',
              background: 'rgba(0, 229, 255, 0.1)',
              border: '1px solid rgba(0, 229, 255, 0.25)',
              color: '#00e5ff',
              fontSize: '0.74rem',
              fontWeight: 600,
              cursor: 'pointer'
            }}
          >
            Full 9-Run Benchmarks <ArrowRight style={{ width: '12px', height: '12px' }} />
          </button>
        </div>

        <div style={{ overflowX: 'auto' }}>
          <table className="data-table">
            <thead>
              <tr>
                <th>Model Architecture</th>
                <th>Validation Macro-F1</th>
                <th>Holdout Argmax Acc</th>
                <th>Holdout M2 Acc</th>
                <th>Slowloris Recall (Argmax &rarr; M2)</th>
                <th>Calibrated Clean FAR</th>
                <th>Outcome Status</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td style={{ fontWeight: 600, color: '#38bdf8' }}>LightGBM (CPU 2-threads)</td>
                <td style={{ fontFamily: 'var(--font-mono)' }}>0.4997 &plusmn; 0.0000</td>
                <td style={{ fontFamily: 'var(--font-mono)' }}>71.01%</td>
                <td style={{ fontFamily: 'var(--font-mono)', color: '#34d399', fontWeight: 600 }}>76.34%</td>
                <td style={{ fontFamily: 'var(--font-mono)' }}>54.4% &rarr; <span style={{ color: '#34d399', fontWeight: 700 }}>65.4%</span> (Peak: 76.8%)</td>
                <td style={{ fontFamily: 'var(--font-mono)', color: '#f87171' }}>2.0% &ndash; 2.6%</td>
                <td><span className="badge badge-fail">Outcome B</span></td>
              </tr>
              <tr>
                <td style={{ fontWeight: 600, color: '#fb923c' }}>XGBoost (CPU hist)</td>
                <td style={{ fontFamily: 'var(--font-mono)' }}>0.4997 &plusmn; 0.0000</td>
                <td style={{ fontFamily: 'var(--font-mono)' }}>81.66%</td>
                <td style={{ fontFamily: 'var(--font-mono)', color: '#34d399', fontWeight: 600 }}>89.00%</td>
                <td style={{ fontFamily: 'var(--font-mono)' }}>65.7% &rarr; <span style={{ color: '#34d399', fontWeight: 700 }}>70.0%</span></td>
                <td style={{ fontFamily: 'var(--font-mono)', color: '#f87171' }}>3.6% &ndash; 4.1%</td>
                <td><span className="badge badge-fail">Outcome B</span></td>
              </tr>
              <tr>
                <td style={{ fontWeight: 600, color: '#4ade80' }}>Random Forest (CPU 200 Trees)</td>
                <td style={{ fontFamily: 'var(--font-mono)' }}>0.4997 &plusmn; 0.0000</td>
                <td style={{ fontFamily: 'var(--font-mono)' }}>81.58%</td>
                <td style={{ fontFamily: 'var(--font-mono)', color: '#34d399', fontWeight: 600 }}>88.08%</td>
                <td style={{ fontFamily: 'var(--font-mono)' }}>55.4% &rarr; <span style={{ color: '#34d399', fontWeight: 700 }}>66.0%</span></td>
                <td style={{ fontFamily: 'var(--font-mono)', color: '#f87171' }}>14.2% &ndash; 15.1%</td>
                <td><span className="badge badge-fail">Outcome B</span></td>
              </tr>
            </tbody>
          </table>
        </div>

        {/* Visual Charts */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '0.85rem', marginTop: '1rem', paddingTop: '1rem', borderTop: '1px solid var(--border-subtle)' }}>
          
          {/* Chart 1: Clean FAR vs 1% Budget */}
          <div style={{ background: 'var(--bg-secondary)', padding: '0.85rem', borderRadius: '6px', border: '1px solid var(--border-subtle)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.35rem' }}>
              <span style={{ fontSize: '0.78rem', fontWeight: 700, color: '#fff' }}>
                Outcome B Trade-Off: Clean FAR vs. 1.0% Budget Cap
              </span>
              <span className="badge badge-fail" style={{ fontSize: '0.62rem' }}>14/14 Breached</span>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.55rem', marginTop: '0.5rem' }}>
              {[
                { name: 'LightGBM', far: 2.3, range: '2.0% – 2.6%' },
                { name: 'XGBoost', far: 3.9, range: '3.6% – 4.1%' },
                { name: 'Random Forest', far: 14.6, range: '14.2% – 15.1%' }
              ].map((m, idx) => (
                <div key={idx}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.7rem', marginBottom: '0.15rem' }}>
                    <span style={{ fontWeight: 600, color: '#fff' }}>{m.name}</span>
                    <span style={{ fontFamily: 'var(--font-mono)', color: '#f87171', fontWeight: 700 }}>
                      {m.range}
                    </span>
                  </div>
                  <div style={{ position: 'relative', height: '10px', background: 'rgba(0,0,0,0.4)', borderRadius: '3px', overflow: 'hidden' }}>
                    <div style={{ position: 'absolute', left: '5%', top: 0, bottom: 0, width: '2px', background: '#10b981', zIndex: 2 }} />
                    <div style={{ width: `${Math.min(100, (m.far / 20) * 100)}%`, height: '100%', background: 'linear-gradient(90deg, #f43f5e 0%, #ef4444 100%)' }} />
                  </div>
                </div>
              ))}
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.65rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>
                <span>0.0%</span>
                <span style={{ color: '#10b981', fontWeight: 700 }}>&uarr; 1.0% Budget Cap</span>
                <span>10.0%</span>
                <span>20.0%</span>
              </div>
            </div>
          </div>

          {/* Chart 2: Slowloris Recall Gain */}
          <div style={{ background: 'var(--bg-secondary)', padding: '0.85rem', borderRadius: '6px', border: '1px solid var(--border-subtle)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.35rem' }}>
              <span style={{ fontSize: '0.78rem', fontWeight: 700, color: '#fff' }}>
                Targeted Attack Recovery: DoS-Slowloris Recall
              </span>
              <span className="badge badge-pass" style={{ fontSize: '0.62rem' }}>+16.8% Recovery</span>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.55rem', marginTop: '0.5rem' }}>
              {[
                { name: 'LightGBM', argmax: 54.4, m2: 65.4, gain: '+11.0% (Peak: 76.8%)' },
                { name: 'XGBoost', argmax: 65.7, m2: 70.0, gain: '+4.3%' },
                { name: 'Random Forest', argmax: 55.4, m2: 66.0, gain: '+10.6%' }
              ].map((m, idx) => (
                <div key={idx}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.7rem', marginBottom: '0.15rem' }}>
                    <span style={{ fontWeight: 600, color: '#fff' }}>{m.name}</span>
                    <span style={{ fontFamily: 'var(--font-mono)', color: '#34d399', fontWeight: 700 }}>
                      {m.argmax.toFixed(1)}% &rarr; {m.m2.toFixed(1)}% <span style={{ color: '#00e5ff' }}>({m.gain})</span>
                    </span>
                  </div>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '2px' }}>
                    <div style={{ height: '5px', background: 'rgba(0,0,0,0.4)', borderRadius: '2px', overflow: 'hidden' }}>
                      <div style={{ width: `${m.argmax}%`, height: '100%', background: '#64748b' }} />
                    </div>
                    <div style={{ height: '5px', background: 'rgba(0,0,0,0.4)', borderRadius: '2px', overflow: 'hidden' }}>
                      <div style={{ width: `${m.m2}%`, height: '100%', background: 'linear-gradient(90deg, #00e5ff 0%, #34d399 100%)' }} />
                    </div>
                  </div>
                </div>
              ))}
              <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', fontSize: '0.68rem', color: 'var(--text-dim)' }}>
                <span style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                  <span style={{ width: '7px', height: '7px', background: '#64748b', display: 'inline-block', borderRadius: '1px' }}></span> Argmax
                </span>
                <span style={{ display: 'flex', alignItems: 'center', gap: '4px', color: '#34d399' }}>
                  <span style={{ width: '7px', height: '7px', background: '#34d399', display: 'inline-block', borderRadius: '1px' }}></span> Calibrated M2
                </span>
              </div>
            </div>
          </div>

        </div>
      </div>

      {/* SECTION F: DATASET CENSUS TELEMETRY */}
      <div className="card" style={{ padding: '1.1rem 1.4rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.65rem', flexWrap: 'wrap', gap: '0.5rem' }}>
          <div>
            <h2 style={{ fontSize: '1.08rem', fontWeight: 800, color: '#fff', margin: 0 }}>
              Experimental Partition Census & Calibration Scope
            </h2>
            <p style={{ fontSize: '0.76rem', color: 'var(--text-muted)', margin: 0 }}>
              Physical storage on disk vs. monitored evaluation flows under anti-leakage isolation.
            </p>
          </div>
          <button
            onClick={() => setActiveTab('datasets')}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.35rem',
              padding: '0.3rem 0.65rem',
              borderRadius: '6px',
              background: 'transparent',
              border: '1px solid var(--border-color)',
              color: 'var(--text-muted)',
              fontSize: '0.74rem',
              cursor: 'pointer'
            }}
          >
            Dataset Provenance <ArrowRight style={{ width: '12px', height: '12px' }} />
          </button>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '0.75rem' }}>
          
          <div style={{ background: 'var(--bg-secondary)', padding: '0.75rem', borderRadius: '6px', border: '1px solid var(--border-subtle)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.3rem' }}>
              <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.82rem', fontWeight: 700, color: '#00e5ff' }}>cal.parquet</span>
              <span className="badge badge-info" style={{ fontSize: '0.62rem' }}>Calibration Stream</span>
            </div>
            <div style={{ fontSize: '0.74rem', color: 'var(--text-main)', display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
              <div>• <strong>Physical Stored:</strong> 289,371 rows (287,690 benign)</div>
              <div>• <strong>Evaluated Clean Windows:</strong> <strong style={{ color: '#10b981' }}>204,453 flows</strong> (14 blocks &times; 15 min)</div>
              <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)' }}>Note: 84,918 inter-window flows excluded from calibrated evaluation.</div>
            </div>
          </div>

          <div style={{ background: 'var(--bg-secondary)', padding: '0.75rem', borderRadius: '6px', border: '1px solid var(--border-subtle)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.3rem' }}>
              <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.82rem', fontWeight: 700, color: '#38bdf8' }}>val.parquet</span>
              <span className="badge badge-info" style={{ fontSize: '0.62rem' }}>Validation Stream</span>
            </div>
            <div style={{ fontSize: '0.74rem', color: 'var(--text-main)', display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
              <div>• <strong>Physical Stored:</strong> 77,436 rows</div>
              <div>• <strong>Monitored Evaluated:</strong> <strong style={{ color: '#38bdf8' }}>77,429 flows</strong> (77,359 Benign + 70 Bot)</div>
              <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)' }}>Note: 7 PortScan flows quarantined as open-world (Class -1).</div>
            </div>
          </div>

          <div style={{ background: 'var(--bg-secondary)', padding: '0.75rem', borderRadius: '6px', border: '1px solid var(--border-subtle)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.3rem' }}>
              <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.82rem', fontWeight: 700, color: '#a855f7' }}>holdout.parquet</span>
              <span className="badge badge-info" style={{ fontSize: '0.62rem' }}>Campaign Holdout</span>
            </div>
            <div style={{ fontSize: '0.74rem', color: 'var(--text-main)', display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
              <div>• <strong>Physical Stored:</strong> 52,918 rows (0 Benign flows)</div>
              <div>• <strong>Monitored Attacks:</strong> <strong style={{ color: '#a855f7' }}>6,704 flows</strong> across 6 attack families</div>
              <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)' }}>Note: 46,214 DoS-Hulk flows quarantined as open-world (Class -1).</div>
            </div>
          </div>

        </div>
      </div>

    </div>
  );
}
