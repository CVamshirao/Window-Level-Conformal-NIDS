import React, { useState } from 'react';
import { BOT_FAILURE_DYNAMICS, PHASE4_CALIBRATION_THRESHOLDS } from '../data/nidsData';
import { AlertTriangle, ShieldAlert, CheckCircle, Info, RefreshCw, BarChart2, Radio } from 'lucide-react';

export default function ClassPerformanceScreen() {
  const [selectedClassId, setSelectedClassId] = useState(6); // Default to Botnet (most critical failure finding)

  const classData = [
    { 
      id: 0, 
      name: 'BENIGN', 
      type: 'Normal Traffic', 
      trainCount: 3035835, 
      valCount: 77359, 
      holdoutCount: 0, 
      status: 'EXCELLENT', 
      prec: '99.9%', 
      rec: '99.9%', 
      f1: '0.9994', 
      m2Rec: 'N/A (Holdout 0 Benign)',
      probRatio: '1.0x (Baseline)',
      note: 'Background benign network streams. Dominates validation (99.91%). Completely absent in holdout. Crucial for establishing clean false alarm rates.' 
    },
    { 
      id: 1, 
      name: 'FTP-BRUTE', 
      type: 'Credential Attack', 
      trainCount: 7935, 
      valCount: 0, 
      holdoutCount: 1587, 
      status: 'EXCELLENT', 
      prec: '100.0%', 
      rec: '99.3%', 
      f1: '0.9965', 
      m2Rec: '99.6%',
      probRatio: 'High Separation',
      note: 'High-rate TCP connection bursts. Near-perfect diagonal discrimination across all 9 models.' 
    },
    { 
      id: 2, 
      name: 'DOS-SLOWLORIS', 
      type: 'Application DoS', 
      trainCount: 5790, 
      valCount: 0, 
      holdoutCount: 1158, 
      status: 'DEGRADED AT ARGMAX', 
      prec: '99.5%', 
      rec: '56.1% - 67.3%', 
      f1: '0.7230', 
      m2Rec: '65.4% - 76.8%',
      probRatio: 'Overlaps SlowHTTP',
      note: 'Significant confusion with SlowHTTPTest (70-261 flows misclassified) due to identical HTTP low-and-slow socket behavior when ports are excised.' 
    },
    { 
      id: 3, 
      name: 'DOS-SLOWHTTPTEST', 
      type: 'Application DoS', 
      trainCount: 5495, 
      valCount: 0, 
      holdoutCount: 1099, 
      status: 'GOOD', 
      prec: '82.3% - 96.8%', 
      rec: '95.7% - 98.4%', 
      f1: '0.8948', 
      m2Rec: '96.2%',
      probRatio: 'Absorbs Slowloris',
      note: 'High recall (96-98%). Precision lower in LightGBM and RF due to absorbing misclassified Slowloris flows.' 
    },
    { 
      id: 4, 
      name: 'DOS-GOLDENEYE', 
      type: 'Application DoS', 
      trainCount: 10290, 
      valCount: 0, 
      holdoutCount: 2058, 
      status: 'EXCELLENT', 
      prec: '95.6% - 99.9%', 
      rec: '95.0% - 98.8%', 
      f1: '0.9747', 
      m2Rec: '98.5%',
      probRatio: 'Volumetric Distinct',
      note: 'Volumetric HTTP flood. Distinctive packet burst dynamics reliably identified.' 
    },
    { 
      id: 5, 
      name: 'WEB ATTACKS', 
      type: 'Web Exploits', 
      trainCount: 2180, 
      valCount: 0, 
      holdoutCount: 436, 
      status: 'VERY GOOD', 
      prec: '99.1% - 99.7%', 
      rec: '83.3% - 90.4%', 
      f1: '0.9153', 
      m2Rec: '91.8%',
      probRatio: 'High Precision',
      note: 'Brute force, XSS, and SQL injection flows. Consistently high precision (>99%).' 
    },
    { 
      id: 6, 
      name: 'BOTNET', 
      type: 'C&C / Zombie', 
      trainCount: 173181, 
      valCount: 70, 
      holdoutCount: 366, 
      status: 'CRITICAL FAILURE AT ARGMAX', 
      prec: '100.0%', 
      rec: '0.0% (Val) / 1.5% (Hold)', 
      f1: '0.000 (Val) / 0.021 (Hold)', 
      m2Rec: '2.19% (Holdout)',
      probRatio: '111.4x Mean Separation',
      note: 'Discrete argmax starvation caused by 0.09% prior. Continuous AUC-ROC = 0.924 proves learned latent separation despite 0% discrete recall.' 
    },
  ];

  const selectedClass = classData.find(c => c.id === selectedClassId) || classData[6];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      
      {/* Header */}
      <div className="card">
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.35rem' }}>
          <span className="badge badge-info">Attack-Category Deep Dive</span>
          <span className="badge badge-warning">Imbalance & Socket Physics</span>
        </div>
        <h1 style={{ fontSize: '1.4rem', fontWeight: 800, color: '#fff' }}>Attack & Bot Dynamics: Category Analysis & Detection Dynamics</h1>
        <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
          Detailed forensic performance per attack category, highlighting minority Botnet prior dynamics and Slowloris protocol confusion.
        </p>
      </div>

      {/* Deep-Dive Card: BOT Failure Dynamics */}
      <div className="card" style={{ border: '1px solid #e11d48', background: 'linear-gradient(135deg, rgba(225, 29, 72, 0.06) 0%, rgba(13, 18, 31, 0.8) 100%)' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', marginBottom: '0.75rem' }}>
          <ShieldAlert style={{ width: '22px', height: '22px', color: '#f43f5e' }} />
          <h2 style={{ fontSize: '1.12rem', fontWeight: 700, color: '#fb7185' }}>
            Forensic Investigation: Minority Botnet Detection Failure Under Discrete Argmax
          </h2>
        </div>

        <p style={{ fontSize: '0.84rem', color: 'var(--text-muted)', lineHeight: 1.6, marginBottom: '1.15rem' }}>
          {BOT_FAILURE_DYNAMICS.scientificDiagnosis}
        </p>

        {/* 4-Box Metric Diagnostic */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '0.85rem', marginBottom: '1.15rem' }}>
          <div style={{ background: 'var(--bg-secondary)', padding: '0.85rem', borderRadius: '8px', border: '1px solid var(--border-subtle)' }}>
            <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Validation Imbalance Ratio</div>
            <div style={{ fontSize: '1.3rem', fontWeight: 800, color: '#fff', fontFamily: 'var(--font-mono)' }}>1,105 to 1</div>
            <div style={{ fontSize: '0.74rem', color: '#f59e0b' }}>77,359 Benign vs 70 Bot (0.0904% prior)</div>
          </div>

          <div style={{ background: 'var(--bg-secondary)', padding: '0.85rem', borderRadius: '8px', border: '1px solid var(--border-subtle)' }}>
            <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Probability Separation Factor</div>
            <div style={{ fontSize: '1.3rem', fontWeight: 800, color: '#38bdf8', fontFamily: 'var(--font-mono)' }}>111.4&times; Elevation</div>
            <div style={{ fontSize: '0.74rem', color: 'var(--text-muted)' }}>RF Mean: 0.1017 on Bot vs 0.0009 on Benign</div>
          </div>

          <div style={{ background: 'var(--bg-secondary)', padding: '0.85rem', borderRadius: '8px', border: '1px solid var(--border-subtle)' }}>
            <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Continuous One-vs-Rest AUC-ROC</div>
            <div style={{ fontSize: '1.3rem', fontWeight: 800, color: '#34d399', fontFamily: 'var(--font-mono)' }}>0.924 &plusmn; 0.003</div>
            <div style={{ fontSize: '0.74rem', color: '#34d399' }}>Strong learned representation</div>
          </div>

          <div style={{ background: 'var(--bg-secondary)', padding: '0.85rem', borderRadius: '8px', border: '1px solid var(--border-subtle)' }}>
            <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Holdout Bot Precision at Argmax</div>
            <div style={{ fontSize: '1.3rem', fontWeight: 800, color: '#34d399', fontFamily: 'var(--font-mono)' }}>100.0%</div>
            <div style={{ fontSize: '0.74rem', color: 'var(--text-muted)' }}>Zero false alarms when Bot predicted</div>
          </div>
        </div>

        {/* Visual Posterior Separation Bar */}
        <div style={{ background: 'rgba(0,0,0,0.3)', padding: '0.85rem 1rem', borderRadius: '8px', border: '1px solid var(--border-subtle)', marginBottom: '1.15rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.4rem', fontSize: '0.75rem' }}>
            <span style={{ fontWeight: 700, color: '#fff' }}>Posterior Probability Distribution Contrast (Random Forest)</span>
            <span style={{ color: '#00e5ff', fontFamily: 'var(--font-mono)', fontWeight: 700 }}>111.4&times; Separation Ratio</span>
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.45rem' }}>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.7rem', color: 'var(--text-dim)', marginBottom: '0.15rem' }}>
                <span>P(Bot | Benign Traffic) &mdash; Baseline</span>
                <span style={{ fontFamily: 'var(--font-mono)', color: '#94a3b8' }}>0.000913 (0.091%)</span>
              </div>
              <div style={{ height: '8px', background: 'rgba(255,255,255,0.06)', borderRadius: '4px', overflow: 'hidden' }}>
                <div style={{ width: '0.91%', height: '100%', background: '#64748b', borderRadius: '4px' }} />
              </div>
            </div>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.7rem', color: 'var(--text-dim)', marginBottom: '0.15rem' }}>
                <span style={{ color: '#38bdf8', fontWeight: 600 }}>P(Bot | Botnet Attack Traffic) &mdash; Elevated</span>
                <span style={{ fontFamily: 'var(--font-mono)', color: '#38bdf8', fontWeight: 700 }}>0.101732 (10.17%)</span>
              </div>
              <div style={{ height: '8px', background: 'rgba(255,255,255,0.06)', borderRadius: '4px', overflow: 'hidden' }}>
                <div style={{ width: '100%', height: '100%', background: 'linear-gradient(90deg, #38bdf8 0%, #00e5ff 100%)', borderRadius: '4px' }} />
              </div>
            </div>
          </div>
        </div>

        <div style={{ padding: '0.65rem 0.85rem', background: 'rgba(0, 229, 255, 0.05)', borderRadius: '6px', border: '1px solid rgba(0, 229, 255, 0.2)', fontSize: '0.78rem', color: '#38bdf8' }}>
          <strong>Operational Notice &bull; Prior Preservation:</strong> Training under natural unweighted class priors preserves realistic network prevalence (0.0904% Bot). Discrete argmax starvation is mathematically expected and serves as the operational rationale for Phase 4 Conformal Risk Calibration.
        </div>
      </div>

      {/* Interactive Class Inspector */}
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.85rem', flexWrap: 'wrap', gap: '0.5rem' }}>
          <h2 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#fff' }}>
            Interactive Class Profile & Support Inspector
          </h2>
          <div style={{ display: 'flex', gap: '0.35rem', flexWrap: 'wrap' }}>
            {classData.map(c => (
              <button
                key={c.id}
                onClick={() => setSelectedClassId(c.id)}
                style={{
                  padding: '0.25rem 0.55rem',
                  borderRadius: '4px',
                  fontSize: '0.72rem',
                  fontWeight: 600,
                  cursor: 'pointer',
                  border: '1px solid',
                  borderColor: selectedClassId === c.id ? '#00e5ff' : 'var(--border-color)',
                  background: selectedClassId === c.id ? 'rgba(0, 229, 255, 0.15)' : 'transparent',
                  color: selectedClassId === c.id ? '#00e5ff' : 'var(--text-muted)'
                }}
              >
                {c.name}
              </button>
            ))}
          </div>
        </div>

        {/* Selected Class Highlight Card */}
        <div style={{ background: 'var(--bg-secondary)', padding: '1rem', borderRadius: '8px', border: '1px solid var(--border-color)', marginBottom: '1.25rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '0.75rem', marginBottom: '0.75rem' }}>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <span style={{ fontSize: '1.15rem', fontWeight: 800, color: '#fff' }}>{selectedClass.name}</span>
                <span className="badge badge-info">{selectedClass.type}</span>
                <span className={`badge ${selectedClass.status.includes('EXCELLENT') ? 'badge-pass' : selectedClass.status.includes('DEGRADED') ? 'badge-warning' : selectedClass.status.includes('CRITICAL') ? 'badge-fail' : 'badge-info'}`}>
                  {selectedClass.status}
                </span>
              </div>
              <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)', marginTop: '0.35rem', lineHeight: 1.5 }}>
                {selectedClass.note}
              </p>
            </div>

            <div style={{ display: 'flex', gap: '1rem' }}>
              <div style={{ textAlign: 'right' }}>
                <div style={{ fontSize: '0.68rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Argmax Recall</div>
                <div style={{ fontFamily: 'var(--font-mono)', fontSize: '1rem', fontWeight: 700, color: selectedClass.rec.includes('0.0%') ? '#f43f5e' : '#34d399' }}>
                  {selectedClass.rec}
                </div>
              </div>
              <div style={{ textAlign: 'right' }}>
                <div style={{ fontSize: '0.68rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>M2 Calibrated Recall</div>
                <div style={{ fontFamily: 'var(--font-mono)', fontSize: '1rem', fontWeight: 700, color: '#38bdf8' }}>
                  {selectedClass.m2Rec}
                </div>
              </div>
            </div>
          </div>

          {/* Visual Support Distribution Bar */}
          <div style={{ marginTop: '0.5rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.72rem', color: 'var(--text-dim)', marginBottom: '0.25rem' }}>
              <span>Training Support: {selectedClass.trainCount.toLocaleString()} flows</span>
              <span>Validation Support: {selectedClass.valCount.toLocaleString()} flows</span>
              <span>Holdout Support: {selectedClass.holdoutCount.toLocaleString()} flows</span>
            </div>
            <div style={{ height: '8px', background: 'rgba(255,255,255,0.06)', borderRadius: '4px', overflow: 'hidden', display: 'flex' }}>
              <div style={{ width: `${Math.min(100, Math.max(5, (selectedClass.trainCount / 3466190) * 100))}%`, background: '#38bdf8' }} title="Train share" />
              <div style={{ width: `${Math.min(100, Math.max(5, (selectedClass.holdoutCount / 6704) * 100))}%`, background: '#10b981' }} title="Holdout share" />
            </div>
          </div>
        </div>

        {/* Seven Class Breakdown Table */}
        <h3 style={{ fontSize: '0.98rem', fontWeight: 700, color: '#fff', marginBottom: '0.5rem' }}>
          All 7 Traffic Classes: Census, Support & Observed Empirical Behavior
        </h3>
        <div style={{ overflowX: 'auto' }}>
          <table className="data-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Class Name</th>
                <th>Attack Category</th>
                <th>Train Support</th>
                <th>Val Support</th>
                <th>Holdout Support</th>
                <th>Precision</th>
                <th>Argmax Recall</th>
                <th>M2 Recall</th>
                <th>Audit Status</th>
              </tr>
            </thead>
            <tbody>
              {classData.map(c => (
                <tr key={c.id} style={{ background: c.id === selectedClassId ? 'rgba(0, 229, 255, 0.05)' : 'transparent' }}>
                  <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 700 }}>{c.id}</td>
                  <td style={{ fontWeight: 700, color: '#fff' }}>{c.name}</td>
                  <td style={{ fontSize: '0.78rem', color: 'var(--text-dim)' }}>{c.type}</td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.78rem' }}>{c.trainCount.toLocaleString()}</td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.78rem' }}>{c.valCount.toLocaleString()}</td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.78rem' }}>{c.holdoutCount.toLocaleString()}</td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.78rem', color: '#38bdf8' }}>{c.prec}</td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.78rem', color: c.rec.includes('0.0%') ? '#f43f5e' : c.rec.includes('56') ? '#fbbf24' : '#34d399', fontWeight: 600 }}>{c.rec}</td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.78rem', color: '#38bdf8', fontWeight: 600 }}>{c.m2Rec}</td>
                  <td>
                    <span className={`badge ${c.status.includes('EXCELLENT') ? 'badge-pass' : c.status.includes('DEGRADED') ? 'badge-warning' : c.status.includes('CRITICAL') ? 'badge-fail' : 'badge-info'}`}>
                      {c.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Cross-Protocol Confusion (Slowloris vs SlowHTTPTest) */}
      <div className="card" style={{ borderLeft: '4px solid #f59e0b', padding: '1rem' }}>
        <h3 style={{ fontSize: '0.98rem', fontWeight: 700, color: '#fbbf24', marginBottom: '0.35rem' }}>
          Physical Protocol Overlap: DoS-Slowloris vs. DoS-SlowHTTPTest Socket Confusion
        </h3>
        <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', lineHeight: 1.5, marginBottom: '0.5rem' }}>
          Across holdout evaluation, DoS-Slowloris recall stabilizes at 56.1%&ndash;67.3% due to 70&ndash;261 flows being classified as DoS-SlowHTTPTest.
        </p>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '0.6rem', fontSize: '0.74rem', color: 'var(--text-main)' }}>
          <div style={{ background: 'var(--bg-secondary)', padding: '0.5rem 0.7rem', borderRadius: '4px', border: '1px solid var(--border-subtle)' }}>
            <strong style={{ color: '#fff' }}>Shared Mechanism:</strong> Both exploits open low-rate TCP sockets with prolonged byte drip intervals.
          </div>
          <div style={{ background: 'var(--bg-secondary)', padding: '0.5rem 0.7rem', borderRadius: '4px', border: '1px solid var(--border-subtle)' }}>
            <strong style={{ color: '#fff' }}>Port-Purged Representation:</strong> With ports excised, packet timing and size distributions are physically near-identical.
          </div>
          <div style={{ background: 'var(--bg-secondary)', padding: '0.5rem 0.7rem', borderRadius: '4px', border: '1px solid var(--border-subtle)' }}>
            <strong style={{ color: '#fff' }}>SOC Consequence:</strong> Downstream alert responders treat both as low-and-slow application exhaustion events.
          </div>
        </div>
      </div>

    </div>
  );
}
