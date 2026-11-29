import React, { useState } from 'react';
import { AUDIT_DIMENSIONS_20, RESOLVED_DISCREPANCIES, OUTCOME_B_DIAGNOSTIC, SOFTWARE_QA_CERTIFICATION } from '../data/nidsData';
import { ShieldCheck, AlertCircle, CheckCircle2, AlertOctagon, HelpCircle, Layers, ArrowRight, FileCheck, Lock, Terminal, Cpu } from 'lucide-react';

export default function AuditWarningsScreen() {
  const [filterStatus, setFilterStatus] = useState('ALL');
  const [activeTab, setActiveTab] = useState('qa'); // 'qa', 'dimensions', 'outcomeB', 'reconciliations'

  const filteredDims = AUDIT_DIMENSIONS_20.filter(d => {
    if (filterStatus === 'ALL') return true;
    return d.status === filterStatus;
  });

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.75rem' }}>
      
      {/* Header */}
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.35rem' }}>
              <span className="badge badge-pass">GLM Reviewer R3 Certified</span>
              <span className="badge badge-info">Outcome A QA Acceptance</span>
              <span className="badge badge-warning">Outcome B Risk Frontier</span>
            </div>
            <h1 style={{ fontSize: '1.4rem', fontWeight: 800, color: '#fff' }}>Forensic Audit, Software QA Certification & Methodological Governance</h1>
            <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
              Independent supervisor adjudication, automated test execution (31/31 suites passed), cryptographic hash verification, and empirical limitations.
            </p>
          </div>

          {/* Section Navigation Tabs */}
          <div style={{ display: 'flex', background: 'var(--bg-secondary)', padding: '0.25rem', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
            <button
              onClick={() => setActiveTab('qa')}
              style={{
                padding: '0.4rem 0.85rem',
                borderRadius: '6px',
                fontSize: '0.78rem',
                fontWeight: 600,
                border: 'none',
                cursor: 'pointer',
                background: activeTab === 'qa' ? '#00e5ff' : 'transparent',
                color: activeTab === 'qa' ? '#070a12' : 'var(--text-muted)'
              }}
            >
              Software QA (31/31)
            </button>
            <button
              onClick={() => setActiveTab('outcomeB')}
              style={{
                padding: '0.4rem 0.85rem',
                borderRadius: '6px',
                fontSize: '0.78rem',
                fontWeight: 600,
                border: 'none',
                cursor: 'pointer',
                background: activeTab === 'outcomeB' ? '#00e5ff' : 'transparent',
                color: activeTab === 'outcomeB' ? '#070a12' : 'var(--text-muted)'
              }}
            >
              Outcome B Analysis
            </button>
            <button
              onClick={() => setActiveTab('dimensions')}
              style={{
                padding: '0.4rem 0.85rem',
                borderRadius: '6px',
                fontSize: '0.78rem',
                fontWeight: 600,
                border: 'none',
                cursor: 'pointer',
                background: activeTab === 'dimensions' ? '#00e5ff' : 'transparent',
                color: activeTab === 'dimensions' ? '#070a12' : 'var(--text-muted)'
              }}
            >
              20-Dim Audit
            </button>
            <button
              onClick={() => setActiveTab('reconciliations')}
              style={{
                padding: '0.4rem 0.85rem',
                borderRadius: '6px',
                fontSize: '0.78rem',
                fontWeight: 600,
                border: 'none',
                cursor: 'pointer',
                background: activeTab === 'reconciliations' ? '#00e5ff' : 'transparent',
                color: activeTab === 'reconciliations' ? '#070a12' : 'var(--text-muted)'
              }}
            >
              Historical Evidence
            </button>
          </div>
        </div>
      </div>

      {/* Tab 1: Software QA Certification & G1-G4 Conditions */}
      {activeTab === 'qa' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          
          {/* Main Acceptance Banner */}
          <div className="card" style={{ border: '1px solid #10b981', background: 'linear-gradient(135deg, rgba(16, 185, 129, 0.08) 0%, rgba(15, 23, 42, 0.9) 100%)' }}>
            <div style={{ display: 'flex', alignItems: 'flex-start', gap: '1rem' }}>
              <ShieldCheck style={{ width: '32px', height: '32px', color: '#10b981', flexShrink: 0, marginTop: '2px' }} />
              <div style={{ flex: 1 }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '0.5rem', marginBottom: '0.35rem' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    <span className="badge badge-pass" style={{ fontWeight: 800 }}>{SOFTWARE_QA_CERTIFICATION.verdict}</span>
                    <span style={{ fontSize: '0.78rem', color: '#6ee7b7' }}>Adjudicated by {SOFTWARE_QA_CERTIFICATION.adjudicator}</span>
                  </div>
                  <span style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)', color: 'var(--text-dim)' }}>Date: {SOFTWARE_QA_CERTIFICATION.adjudicationDate}</span>
                </div>
                <h3 style={{ fontSize: '1.2rem', fontWeight: 800, color: '#fff', marginBottom: '0.5rem' }}>
                  Complete Software QA Supplement Acceptance (Conditions G1–G4 Resolved)
                </h3>
                <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', lineHeight: 1.6 }}>
                  The research software stack, unit test implementations, integration test harnesses, and end-to-end scenario suites underwent rigorous formal software QA review. All 31 test suites passed without qualification (100.0% pass rate). All conditions G1 through G4 have been closed and verified.
                </p>

                {/* KPI stats */}
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: '0.75rem', marginTop: '1rem' }}>
                  <div style={{ background: 'rgba(0,0,0,0.3)', padding: '0.65rem 0.85rem', borderRadius: '6px', border: '1px solid rgba(16, 185, 129, 0.25)' }}>
                    <div style={{ fontSize: '0.7rem', color: '#6ee7b7' }}>Automated QA Test Count</div>
                    <div style={{ fontFamily: 'var(--font-mono)', fontSize: '1.1rem', fontWeight: 800, color: '#fff' }}>
                      {SOFTWARE_QA_CERTIFICATION.totalPassed} / {SOFTWARE_QA_CERTIFICATION.totalTests} Passed
                    </div>
                  </div>
                  <div style={{ background: 'rgba(0,0,0,0.3)', padding: '0.65rem 0.85rem', borderRadius: '6px', border: '1px solid rgba(16, 185, 129, 0.25)' }}>
                    <div style={{ fontSize: '0.7rem', color: '#6ee7b7' }}>Pass Rate Across Suites</div>
                    <div style={{ fontFamily: 'var(--font-mono)', fontSize: '1.1rem', fontWeight: 800, color: '#10b981' }}>
                      {SOFTWARE_QA_CERTIFICATION.passRate}
                    </div>
                  </div>
                  <div style={{ background: 'rgba(0,0,0,0.3)', padding: '0.65rem 0.85rem', borderRadius: '6px', border: '1px solid rgba(16, 185, 129, 0.25)' }}>
                    <div style={{ fontSize: '0.7rem', color: '#6ee7b7' }}>Frozen Checkpoint Integrity</div>
                    <div style={{ fontFamily: 'var(--font-mono)', fontSize: '1.1rem', fontWeight: 800, color: '#00e5ff' }}>
                      Bitwise 100% Match
                    </div>
                  </div>
                  <div style={{ background: 'rgba(0,0,0,0.3)', padding: '0.65rem 0.85rem', borderRadius: '6px', border: '1px solid rgba(16, 185, 129, 0.25)' }}>
                    <div style={{ fontSize: '0.7rem', color: '#6ee7b7' }}>Scientific Artifacts Modified</div>
                    <div style={{ fontFamily: 'var(--font-mono)', fontSize: '1.1rem', fontWeight: 800, color: '#fff' }}>
                      0 (Zero Overwrite)
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Test Suite Breakdown Table */}
          <div className="card">
            <h2 style={{ fontSize: '1.1rem', fontWeight: 700, color: '#fff', marginBottom: '0.4rem' }}>
              Formal QA Test Suite Breakdown (31 Automated Test Cases)
            </h2>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>
              Compiled and executed under Python 3.11 with strict mathematical assertion verifications.
            </p>
            <div style={{ overflowX: 'auto' }}>
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Test Suite & Python Source</th>
                    <th>Tests</th>
                    <th>Passed</th>
                    <th>Status</th>
                    <th>Mathematical & System Scope</th>
                  </tr>
                </thead>
                <tbody>
                  {SOFTWARE_QA_CERTIFICATION.testSuitesExecuted.map((suite, idx) => (
                    <tr key={idx}>
                      <td style={{ fontWeight: 600, color: '#fff' }}>
                        <div>{suite.suite}</div>
                        <div style={{ fontSize: '0.72rem', fontFamily: 'var(--font-mono)', color: '#00e5ff' }}>{suite.file}</div>
                      </td>
                      <td style={{ fontFamily: 'var(--font-mono)' }}>{suite.tests}</td>
                      <td style={{ fontFamily: 'var(--font-mono)', color: '#10b981', fontWeight: 700 }}>{suite.passed}</td>
                      <td><span className="badge badge-pass">100% PASS</span></td>
                      <td style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{suite.scope}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Conditions G1 - G4 Closure Grid */}
          <div className="card">
            <h2 style={{ fontSize: '1.1rem', fontWeight: 700, color: '#fff', marginBottom: '0.4rem' }}>
              GLM Conditions G1–G4 Adjudication & Resolution
            </h2>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '1.25rem' }}>
              Full physical inclusion and cryptographic audit of all requested source and diagnostic artifacts.
            </p>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1rem' }}>
              {SOFTWARE_QA_CERTIFICATION.conditionsClosed.map((cond) => (
                <div key={cond.id} style={{ background: 'var(--bg-secondary)', padding: '1rem', borderRadius: '8px', border: '1px solid var(--border-subtle)' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.4rem' }}>
                    <span className="badge badge-info" style={{ fontWeight: 800 }}>Condition {cond.id}</span>
                    <span className="badge badge-pass">{cond.status}</span>
                  </div>
                  <h4 style={{ fontSize: '0.92rem', fontWeight: 700, color: '#fff', marginBottom: '0.35rem' }}>{cond.title}</h4>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', lineHeight: 1.55 }}>
                    {cond.details}
                  </p>
                </div>
              ))}
            </div>
          </div>

          {/* Empirical Research Integrity & Zero Synthetic Data Certification */}
          <div className="card" style={{ border: '1px solid #10b981', background: 'linear-gradient(135deg, rgba(16, 185, 129, 0.05) 0%, rgba(15, 23, 42, 0.95) 100%)' }}>
            <div style={{ display: 'flex', alignItems: 'flex-start', gap: '0.75rem' }}>
              <ShieldCheck style={{ width: '26px', height: '26px', color: '#10b981', flexShrink: 0, marginTop: '2px' }} />
              <div style={{ width: '100%' }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '0.5rem', marginBottom: '0.35rem' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    <span className="badge badge-pass" style={{ fontWeight: 800 }}>100% EMPIRICAL NETWORK DATA</span>
                    <span className="badge badge-info">ZERO SYNTHETIC DATA</span>
                  </div>
                  <span style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)', color: '#34d399' }}>Condition G4 Closed & Verified</span>
                </div>
                <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#fff', marginBottom: '0.4rem' }}>
                  Authoritative Empirical PCAP Network Calibration Certification
                </h3>
                <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)', lineHeight: 1.6, marginBottom: '0.75rem' }}>
                  All experimental models, feature projections, and conformal calibration thresholds are derived exclusively from authentic physical network packet captures. No synthetic network flows or synthetic traffic generators were utilized in any research findings or calibration models.
                </p>

                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: '0.75rem', marginTop: '0.75rem' }}>
                  <div style={{ background: 'var(--bg-card)', padding: '0.85rem', borderRadius: '8px', border: '1px solid rgba(16, 185, 129, 0.25)' }}>
                    <div style={{ fontSize: '0.72rem', color: '#34d399', fontWeight: 700, textTransform: 'uppercase', marginBottom: '0.3rem' }}>
                      Clean Calibration Corpus (Method M2)
                    </div>
                    <div style={{ fontSize: '0.8rem', color: 'var(--text-main)', lineHeight: 1.55 }}>
                      <div>• <strong>Real Flow Count:</strong> 204,453 authentic network calibration flows</div>
                      <div>• <strong>Operational Windows:</strong> 14 clean 15-minute physical traffic intervals</div>
                      <div>• <strong>Synthetic Contamination:</strong> Zero (0.00% synthetic flows)</div>
                      <div>• <strong>Frozen Thresholds:</strong> Exactly 72 calibrated thresholds</div>
                    </div>
                  </div>

                  <div style={{ background: 'var(--bg-card)', padding: '0.85rem', borderRadius: '8px', border: '1px solid rgba(56, 189, 248, 0.25)' }}>
                    <div style={{ fontSize: '0.72rem', color: '#38bdf8', fontWeight: 700, textTransform: 'uppercase', marginBottom: '0.3rem' }}>
                      Empirical Evaluation Ground Truth
                    </div>
                    <div style={{ fontSize: '0.8rem', color: 'var(--text-main)', lineHeight: 1.55 }}>
                      <div>• <strong>Validation Set:</strong> 77,429 monitored real flows (77,359 Benign + 70 Bot)</div>
                      <div>• <strong>Holdout Campaign:</strong> 6,704 monitored real attack flows (6 categories)</div>
                      <div>• <strong>Feature Extraction:</strong> 73 canonical non-port flow characteristics</div>
                      <div>• <strong>Decision Boundary:</strong> Strict rejection protocol s(x) &gt; &tau;<sub>c</sub></div>
                    </div>
                  </div>
                </div>

                <div style={{ marginTop: '0.75rem', padding: '0.5rem 0.75rem', borderRadius: '6px', background: 'rgba(16, 185, 129, 0.08)', border: '1px solid rgba(16, 185, 129, 0.2)', fontSize: '0.76rem', color: '#a7f3d0' }}>
                  <strong>Zero-Synthetic Integrity Guarantee:</strong> All 9 primary tree ensemble checkpoints and the Phase 3 decoupled projector were trained strictly on the 3,466,190 physical PCAP flow corpus. No synthetic augmentation was applied.
                </div>
              </div>
            </div>
          </div>

        </div>
      )}

      {/* Tab 2: Outcome B Analysis */}
      {activeTab === 'outcomeB' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          
          <div className="card" style={{ border: '1px solid #ef4444', background: 'linear-gradient(135deg, rgba(239, 68, 68, 0.08) 0%, rgba(15, 23, 42, 0.9) 100%)' }}>
            <div style={{ display: 'flex', alignItems: 'flex-start', gap: '0.75rem' }}>
              <AlertOctagon style={{ width: '28px', height: '28px', color: '#ef4444', flexShrink: 0, marginTop: '2px' }} />
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.35rem' }}>
                  <span className="badge badge-fail" style={{ fontWeight: 800 }}>OFFICIAL VERDICT: OUTCOME B</span>
                  <span style={{ fontSize: '0.78rem', color: '#f87171' }}>Zero Retraining Authorized</span>
                </div>
                <h3 style={{ fontSize: '1.2rem', fontWeight: 800, color: '#fff', marginBottom: '0.4rem' }}>
                  Method M2 Conformal Risk Constraint Failure & Pareto Frontier
                </h3>
                <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', lineHeight: 1.6, marginBottom: '0.75rem' }}>
                  {OUTCOME_B_DIAGNOSTIC.scientific_lesson}
                </p>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '0.75rem', marginTop: '0.75rem' }}>
                  <div style={{ background: 'rgba(0,0,0,0.35)', padding: '0.65rem 0.85rem', borderRadius: '6px', border: '1px solid rgba(239, 68, 68, 0.25)' }}>
                    <div style={{ fontSize: '0.7rem', color: '#f87171' }}>Clean Window Violations</div>
                    <div style={{ fontFamily: 'var(--font-mono)', fontSize: '1.1rem', fontWeight: 800, color: '#fff' }}>14 / 14 (100% Breach)</div>
                  </div>
                  <div style={{ background: 'rgba(0,0,0,0.35)', padding: '0.65rem 0.85rem', borderRadius: '6px', border: '1px solid rgba(239, 68, 68, 0.25)' }}>
                    <div style={{ fontSize: '0.7rem', color: '#f87171' }}>GBDT Clean FAR</div>
                    <div style={{ fontFamily: 'var(--font-mono)', fontSize: '1.1rem', fontWeight: 800, color: '#fff' }}>2.0% – 4.1% (Budget: ≤ 1.0%)</div>
                  </div>
                  <div style={{ background: 'rgba(0,0,0,0.35)', padding: '0.65rem 0.85rem', borderRadius: '6px', border: '1px solid rgba(239, 68, 68, 0.25)' }}>
                    <div style={{ fontSize: '0.7rem', color: '#f87171' }}>Random Forest Clean FAR</div>
                    <div style={{ fontFamily: 'var(--font-mono)', fontSize: '1.1rem', fontWeight: 800, color: '#fff' }}>14.2% – 15.1% (Severe Breach)</div>
                  </div>
                  <div style={{ background: 'rgba(0,0,0,0.35)', padding: '0.65rem 0.85rem', borderRadius: '6px', border: '1px solid rgba(239, 68, 68, 0.25)' }}>
                    <div style={{ fontSize: '0.7rem', color: '#f87171' }}>Bot Recall Shift</div>
                    <div style={{ fontFamily: 'var(--font-mono)', fontSize: '1.1rem', fontWeight: 800, color: '#fff' }}>1.91% → 2.19% (Negligible)</div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Root Cause Technical Analysis */}
          <div className="card">
            <h2 style={{ fontSize: '1.1rem', fontWeight: 700, color: '#fff', marginBottom: '0.4rem' }}>
              Mathematical Root Cause of False-Alarm Budget Depletion
            </h2>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', lineHeight: 1.6, marginBottom: '1rem' }}>
              Detailed breakdown of why Method M2 achieved attack recovery on holdout traffic while failing operational calibration window constraints.
            </p>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1rem' }}>
              <div style={{ background: 'var(--bg-secondary)', padding: '1rem', borderRadius: '8px', border: '1px solid var(--border-subtle)' }}>
                <h4 style={{ fontSize: '0.9rem', fontWeight: 700, color: '#38bdf8', marginBottom: '0.4rem' }}>1. Threshold Floor Saturation</h4>
                <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', lineHeight: 1.55 }}>
                  To achieve 76.8% recall on DoS-Slowloris and 89.6% overall attack discrimination, the conformal grid optimizer lowered class decision thresholds toward zero ($\lambda_c \to 0$). In the presence of benign socket variability, this threshold floor produced continuous false positive bleed across all 14 monitoring intervals.
                </p>
              </div>
              <div style={{ background: 'var(--bg-secondary)', padding: '1rem', borderRadius: '8px', border: '1px solid var(--border-subtle)' }}>
                <h4 style={{ fontSize: '0.9rem', fontWeight: 700, color: '#38bdf8', marginBottom: '0.4rem' }}>2. Extreme Benign Dominance (1,105:1)</h4>
                <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', lineHeight: 1.55 }}>
                  Because benign traffic comprises 99.91% of validation flows, an empirical false alarm rate of just 2.0% generates ~1,547 false alerts per 77k flows. Under natural class priors, even a 0.001 upward shift in benign posterior probability overwhelms low-prevalence attack channels.
                </p>
              </div>
              <div style={{ background: 'var(--bg-secondary)', padding: '1rem', borderRadius: '8px', border: '1px solid var(--border-subtle)' }}>
                <h4 style={{ fontSize: '0.9rem', fontWeight: 700, color: '#38bdf8', marginBottom: '0.4rem' }}>3. Academic Contribution</h4>
                <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', lineHeight: 1.55 }}>
                  Outcome B serves as a major theoretical finding: conformal prediction bounds calibrated for exchangeable data face severe operational tension when applied across non-stationary, bursty network windows without adaptive windowing.
                </p>
              </div>
            </div>
          </div>

        </div>
      )}

      {/* Tab 3: 20 Dimensions Supervisor Table */}
      {activeTab === 'dimensions' && (
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', flexWrap: 'wrap', gap: '0.75rem' }}>
            <div>
              <h2 style={{ fontSize: '1.1rem', fontWeight: 700, color: '#fff' }}>Authoritative 20-Dimension Supervisor Assessment Table</h2>
              <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>100% verified against live Colab DOM, Google Drive checkpoints, and score matrices.</p>
            </div>

            <div style={{ display: 'flex', gap: '0.5rem' }}>
              {['ALL', 'PASS', 'PARTIAL', 'FAIL'].map(st => (
                <button
                  key={st}
                  onClick={() => setFilterStatus(st)}
                  style={{
                    padding: '0.25rem 0.65rem',
                    borderRadius: '6px',
                    fontSize: '0.75rem',
                    fontWeight: 600,
                    border: '1px solid',
                    cursor: 'pointer',
                    borderColor: filterStatus === st ? '#00e5ff' : 'var(--border-color)',
                    background: filterStatus === st ? 'rgba(0, 229, 255, 0.15)' : 'transparent',
                    color: filterStatus === st ? '#00e5ff' : 'var(--text-muted)'
                  }}
                >
                  {st}
                </button>
              ))}
            </div>
          </div>

          <div style={{ overflowX: 'auto' }}>
            <table className="data-table">
              <thead>
                <tr>
                  <th style={{ width: '40px' }}>#</th>
                  <th>Evaluation Dimension</th>
                  <th>Supervisor Status</th>
                  <th>Verified Evidence & Audit Finding</th>
                </tr>
              </thead>
              <tbody>
                {filteredDims.map(d => (
                  <tr key={d.id}>
                    <td style={{ fontFamily: 'var(--font-mono)', color: 'var(--text-dim)' }}>{d.id}</td>
                    <td style={{ fontWeight: 600, color: '#fff' }}>{d.name}</td>
                    <td>
                      <span className={`badge ${d.status === 'PASS' ? 'badge-pass' : d.status === 'PARTIAL' ? 'badge-warning' : 'badge-fail'}`}>
                        {d.status === 'PASS' ? '✓ PASS' : d.status === 'PARTIAL' ? '⚠ PARTIAL' : '✗ FAIL'}
                      </span>
                    </td>
                    <td style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>{d.detail}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Tab 4: Historical Reconciliations */}
      {activeTab === 'reconciliations' && (
        <div className="card">
          <h2 style={{ fontSize: '1.1rem', fontWeight: 700, color: '#fff', marginBottom: '0.5rem' }}>
            Historical Discrepancy Resolutions & Evidence Log
          </h2>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '1.25rem' }}>
            Forensic mathematical and empirical reconciliations resolving conflicting prior notes and early drafts.
          </p>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1rem' }}>
            {RESOLVED_DISCREPANCIES.map((disc, idx) => (
              <div key={idx} style={{ background: 'var(--bg-secondary)', padding: '1rem', borderRadius: '8px', border: '1px solid var(--border-subtle)' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.4rem' }}>
                  <CheckCircle2 style={{ width: '16px', height: '16px', color: '#10b981' }} />
                  <h4 style={{ fontSize: '0.88rem', fontWeight: 700, color: '#38bdf8' }}>{disc.title}</h4>
                </div>
                <div style={{ fontSize: '0.75rem', color: '#fb7185', marginBottom: '0.5rem', background: 'rgba(244, 63, 94, 0.08)', padding: '0.4rem', borderRadius: '4px' }}>
                  <strong>Prior Confusion:</strong> {disc.reportedOld}
                </div>
                <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', lineHeight: 1.55 }}>
                  <strong style={{ color: '#34d399' }}>Verified Truth:</strong> {disc.resolution}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Operational Governance & Audit Compliance Certification */}
      <div className="card" style={{ borderLeft: '4px solid #00e5ff', background: 'rgba(0, 229, 255, 0.04)' }}>
        <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#00e5ff', marginBottom: '0.5rem' }}>
          Operational Governance & Audit Compliance Certification
        </h3>
        <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', lineHeight: 1.6, marginBottom: '0.75rem' }}>
          With all nine Phase 2 model checkpoints, Phase 3 projector, Phase 4 calibration thresholds, and 31 software QA test suites certified under GLM R3, the experimental basis is immutable.
        </p>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '0.75rem', fontSize: '0.82rem' }}>
          <div style={{ background: 'var(--bg-secondary)', padding: '0.65rem 0.85rem', borderRadius: '6px', border: '1px solid var(--border-subtle)' }}>
            <span style={{ color: '#10b981', fontWeight: 700 }}>Protocol Standard 1:</span> Document honest 0% Bot argmax recall in Chapter 4 as the empirical problem statement arising from 0.0904% prior probability.
          </div>
          <div style={{ background: 'var(--bg-secondary)', padding: '0.65rem 0.85rem', borderRadius: '6px', border: '1px solid var(--border-subtle)' }}>
            <span style={{ color: '#10b981', fontWeight: 700 }}>Protocol Standard 2:</span> Incorporate the curated 5-figure paper suite and 6 supplementary figures into the official defense manuscript.
          </div>
          <div style={{ background: 'var(--bg-secondary)', padding: '0.65rem 0.85rem', borderRadius: '6px', border: '1px solid var(--border-subtle)' }}>
            <span style={{ color: '#38bdf8', fontWeight: 700 }}>Protocol Standard 3:</span> Report Outcome B: M2 recovers attack discrimination (89.6%) but violates the within-window false-alarm constraint across all 14 clean windows.
          </div>
          <div style={{ background: 'var(--bg-secondary)', padding: '0.65rem 0.85rem', borderRadius: '6px', border: '1px solid var(--border-subtle)' }}>
            <span style={{ color: '#ef4444', fontWeight: 700 }}>Mandatory Directive:</span> Zero model retraining. Preserve existing frozen checkpoints, approved calibration files, and empirical truth.
          </div>
        </div>
      </div>

    </div>
  );
}
