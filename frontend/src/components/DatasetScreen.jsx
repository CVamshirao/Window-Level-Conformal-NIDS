import React from 'react';
import { DATASET_PARTITIONS, MODEL_RUNS, PHASE3_PROJECTOR_METADATA, DATA_CONSISTENCY_AUDIT_FINDINGS } from '../data/nidsData';
import { Database, ShieldCheck, FileCheck, Layers, Lock, CheckCircle2, AlertCircle } from 'lucide-react';

export default function DatasetScreen() {
  const binaryArtifacts = [
    { name: "LightGBM Checkpoint (Seed 2026)", phase: "Phase 2", file: "c1_lightgbm_seed2026.txt", bytes: 821507, sha256: "bdeabfc11618d35db520b45128c46b7aadc864c1eed6fb5c65b2d972071c6259", status: "MATCH (Bit-Identical)" },
    { name: "XGBoost Checkpoint (Seed 2026)", phase: "Phase 2", file: "c2_xgboost_seed2026.json", bytes: 918091, sha256: "afe1ec740fc661b1075ca1ea8a46ae485ee2e51e64e4643862bfa4b96f52c31e", status: "MATCH (Bit-Identical)" },
    { name: "Random Forest Checkpoint (Seed 2026)", phase: "Phase 2", file: "c3_random_forest_seed2026.joblib", bytes: 15241252, sha256: "68918d122f7de2a2a626123f1a6c1aa150b21131cb8e3c78d89c765a37acaf68", status: "MATCH (Bit-Identical)" },
    { name: "Feature Imputation Medians", phase: "Phase 2", file: "feature_imputation_medians.json", bytes: 1826, sha256: "c5229d6e2901c82d446175bb1513966dc89d8b914056a097b0e68cda9f4f9c45", status: "MATCH (Bit-Identical)" },
    { name: "Decoupled Projector Weights (Theta Best)", phase: "Phase 3", file: "projector_theta_best.pt", bytes: 31125, sha256: "164cc26b150e1ce0738acd0367fc808d292af66af8ba4280f9b530488d7f4129", status: "MATCH (Bit-Identical)" },
    { name: "Benign Reference Centroid", phase: "Phase 3", file: "phase3_reference_centroid.pt", bytes: 1916, sha256: "fe650f6dee0b0806d86fa82388f73fe9c72b2293884a4fddf0a7a283d4ab0bc4", status: "MATCH (Bit-Identical)" },
    { name: "Robust Scaler Parameters", phase: "Phase 3", file: "phase3_feature_scalers.json", bytes: 21192, sha256: "39248eff47cdcdc9f951eaa23ca358a48a4039466686dd7fcc3c95ca72cdc7c0", status: "MATCH (Bit-Identical)" },
    { name: "Tail Loss Weighter", phase: "Phase 3", file: "phase3_tail_weighter.json", bytes: 21093, sha256: "b336c68b0ac180d8d09d043cd4daa5007084b99d0dde3685549c4ac32405c769", status: "MATCH (Bit-Identical)" },
    { name: "Conformal Calibration Thresholds (72 Values)", phase: "Phase 4", file: "calibration_thresholds.json", bytes: 3028, sha256: "2b6f96712aa8bcd5db52fe3da4c8c4f73d55f043331761788fb61345b8fb6ca1", status: "MATCH (Bit-Identical)" }
  ];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      
      {/* Header */}
      <div className="card">
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.35rem' }}>
          <span className="badge badge-info">Data Provenance</span>
          <span className="badge badge-pass">Zero-Leakage Enforcement</span>
          <span className="badge badge-pass">3-Way Cryptographic Match</span>
        </div>
        <h1 style={{ fontSize: '1.4rem', fontWeight: 800, color: '#fff' }}>Dataset Provenance, Anti-Leakage & Cryptographic Integrity</h1>
        <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
          Forensic verification of dual-corpus training data (3,466,190 flows), 73-feature port-free canonical schema, and 3-way hash provenance across all experimental phases.
        </p>
      </div>

      {/* Mandatory Data Consistency Audit & Scope Resolution */}
      <div className="card" style={{ border: '1px solid #00e5ff', background: 'rgba(0, 229, 255, 0.03)' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem' }}>
          <FileCheck style={{ width: '20px', height: '20px', color: '#00e5ff' }} />
          <h2 style={{ fontSize: '1.08rem', fontWeight: 800, color: '#fff', margin: 0 }}>
            Mandatory Data Consistency Audit & Scope Discrepancy Resolution
          </h2>
        </div>
        <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', lineHeight: 1.55, marginBottom: '1rem' }}>
          Forensic investigation resolving numerical distinctions between physical on-disk storage sizes, active evaluated subsets, and random seed scopes.
        </p>

        <div style={{ overflowX: 'auto' }}>
          <table className="data-table">
            <thead>
              <tr>
                <th>Investigation Item</th>
                <th>Disputed Values</th>
                <th>Authoritative Value & Resolution</th>
                <th>Verification Status</th>
                <th>Documented Source Evidence</th>
              </tr>
            </thead>
            <tbody>
              {DATA_CONSISTENCY_AUDIT_FINDINGS.map((item, idx) => (
                <tr key={idx}>
                  <td style={{ fontWeight: 600, color: '#fff' }}>{item.topic}</td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.78rem', color: '#f87171' }}>{item.disputedValues}</td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', fontWeight: 700, color: '#34d399' }}>{item.authoritativeValue}</td>
                  <td>
                    <span className="badge badge-pass" style={{ fontSize: '0.7rem' }}>{item.status}</span>
                  </td>
                  <td style={{ fontSize: '0.78rem', color: 'var(--text-muted)', lineHeight: 1.5 }}>{item.evidence}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Anti-Leakage Port Exclusion Callout */}
      <div className="card" style={{ borderLeft: '4px solid #10b981', background: 'rgba(16, 185, 129, 0.04)' }}>
        <div style={{ display: 'flex', gap: '1rem', alignItems: 'flex-start' }}>
          <ShieldCheck style={{ width: '24px', height: '24px', color: '#10b981', flexShrink: 0, marginTop: '2px' }} />
          <div>
            <h3 style={{ fontSize: '1rem', fontWeight: 700, color: '#34d399', marginBottom: '0.35rem' }}>
              Anti-Leakage Mandate: Transport Layer Ports Permanently Purged
            </h3>
            <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)', lineHeight: 1.6 }}>
              In adherence to Methodology v3.2.3, all transport layer ports (<code style={{ color: '#00e5ff' }}>Source Port</code>, <code style={{ color: '#00e5ff' }}>Destination Port</code>, <code style={{ color: '#00e5ff' }}>src_port</code>, <code style={{ color: '#00e5ff' }}>dst_port</code>) were excised prior to training, establishing the canonical <strong style={{ color: '#fff' }}>73-feature representation</strong>. 
              This prevents models from achieving trivial 100% accuracy by memorizing static server sockets (e.g. port 80/443 for HTTP attacks or port 21 for FTP-Brute), forcing the ensembles and neural projector to learn authentic transport-layer physical and statistical flow dynamics.
            </p>
          </div>
        </div>
      </div>

      {/* Dataset Partition Census Table */}
      <div className="card">
        <h2 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#fff', marginBottom: '0.75rem' }}>
          Full Experimental Partition Census & Open-World Exclusions
        </h2>
        <div style={{ overflowX: 'auto' }}>
          <table className="data-table">
            <thead>
              <tr>
                <th>Partition File</th>
                <th>Corpus Description</th>
                <th>Total Flows</th>
                <th>Benign Flows</th>
                <th>Monitored Attacks</th>
                <th>Open-World Excluded</th>
                <th>Purge Protocol / Role</th>
              </tr>
            </thead>
            <tbody>
              {DATASET_PARTITIONS.map((p, idx) => (
                <tr key={idx} style={{ background: p.name.includes('COMBINED') ? 'rgba(0, 229, 255, 0.04)' : 'transparent' }}>
                  <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 600, color: p.name.includes('COMBINED') ? '#00e5ff' : '#fff' }}>{p.name}</td>
                  <td style={{ fontSize: '0.8rem', color: 'var(--text-dim)' }}>{p.corpus}</td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', fontWeight: 700 }}>{p.totalRows.toLocaleString()}</td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem' }}>{p.benign.toLocaleString()}</td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem' }}>{p.attacks.toLocaleString()}</td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', color: p.openWorld > 0 ? '#fbbf24' : 'var(--text-dim)' }}>
                    {p.openWorld > 0 ? `${p.openWorld.toLocaleString()} (${p.openWorldLabel})` : '0'}
                  </td>
                  <td style={{ fontSize: '0.76rem', color: 'var(--text-muted)' }}>{p.purgeGap || p.role}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Checkpoint Provenance Table (All 9 Binary Checkpoints) */}
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem', flexWrap: 'wrap', gap: '0.5rem' }}>
          <div>
            <h2 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#fff' }}>
              Frozen Binary Artifacts Cryptographic Provenance (Historical Archive Match)
            </h2>
            <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
              All 9 frozen binary model checkpoints, neural projector weights, reference centroids, scalers, and calibration thresholds independently verified against historical archives.
            </p>
          </div>
          <span className="badge badge-pass">9/9 EXACT BITWISE MATCH</span>
        </div>

        <div style={{ overflowX: 'auto' }}>
          <table className="data-table">
            <thead>
              <tr>
                <th>Artifact Description</th>
                <th>Phase</th>
                <th>Physical Filename</th>
                <th>Byte Size</th>
                <th>Authoritative SHA-256 Digest</th>
                <th>Bitwise Verification</th>
              </tr>
            </thead>
            <tbody>
              {binaryArtifacts.map((art, idx) => (
                <tr key={idx}>
                  <td style={{ fontWeight: 600, color: '#fff' }}>{art.name}</td>
                  <td><span className="badge badge-info">{art.phase}</span></td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.78rem', color: '#38bdf8' }}>{art.file}</td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.78rem' }}>{art.bytes.toLocaleString()} B</td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.7rem', color: 'var(--text-dim)' }} title={art.sha256}>
                    {art.sha256.substring(0, 24)}...
                  </td>
                  <td><span className="badge badge-pass">✓ MATCH</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

    </div>
  );
}
