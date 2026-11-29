.PHONY: help test gate-tests audit manifest package train

PYTHON = .venv/Scripts/python.exe
PYTEST = .venv/Scripts/pytest.exe

help:
	@echo "AI-NIDS Dissertation Project Management (Phase A)"
	@echo "  make test          Run full unit test suite (pytest tests/ -v)"
	@echo "  make audit         Execute B2 split, support, session, and window-feasibility audits"
	@echo "  make manifest      Verify dataset manifests and SHA-256 integrity"
	@echo "  make package       Build NIDS_PhaseA_Complete_Evidence_Package.zip"
	@echo "  make train         (LOCKED) Model training is strictly locked in Phase A"

test: gate-tests

gate-tests:
	$(PYTEST) tests/ -v

audit:
	$(PYTHON) -m src.chronological_split
	$(PYTHON) -m src.window_feasibility

manifest:
	$(PYTHON) -m src.dataset_integrity

package:
	$(PYTHON) scripts/build_phase_A_package.py

train:
	@echo "PHASE A GATE ENFORCED: Model training (LightGBM, XGBoost, Random Forest) is strictly locked."
	@echo "Phase A requires independent review of audit deliverables before Phase B authorization."
	@exit 1
