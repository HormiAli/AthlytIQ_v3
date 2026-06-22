SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
.ONESHELL:

PYTHON := .venv/bin/python
PIP := .venv/bin/pip
UVICORN := .venv/bin/uvicorn
HOST ?= 127.0.0.1
PORT ?= 8081
TEST_PORT ?= 8091

.PHONY: install fatigue dashboard-exports dashboard dashboard-legacy test-v3 clean-cache

install:
	@if [ ! -d ".venv" ]; then \
		echo "Creating Python virtual environment in .venv"; \
		python3 -m venv .venv; \
	else \
		echo ".venv already exists."; \
		echo "Using: $(PYTHON)"; \
		echo "Manual update command: $(PYTHON) -m pip install -r requirements.txt"; \
	fi
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -r requirements.txt

fatigue:
	$(PYTHON) -m fatigue_engine.pipeline

dashboard-exports:
	$(PYTHON) -m fatigue_engine.reporting.build_dashboard_exports

dashboard:
	ENABLE_LEGACY_DASHBOARD=false $(UVICORN) DASHBOARD.backend:app --host $(HOST) --port $(PORT)

dashboard-legacy:
	ENABLE_LEGACY_DASHBOARD=true $(UVICORN) DASHBOARD.backend:app --host $(HOST) --port $(PORT)

test-v3:
	$(PYTHON) -m compileall -q fatigue_engine
	$(PYTHON) -m py_compile DASHBOARD/backend.py
	LOG_FILE=$$(mktemp)
	ENABLE_LEGACY_DASHBOARD=false $(UVICORN) DASHBOARD.backend:app --host 127.0.0.1 --port $(TEST_PORT) > "$$LOG_FILE" 2>&1 &
	PID=$$!
	cleanup() { kill $$PID >/dev/null 2>&1 || true; rm -f "$$LOG_FILE"; }
	trap cleanup EXIT
	for i in {1..30}; do \
		if $(PYTHON) -c "from urllib.request import urlopen; urlopen('http://127.0.0.1:$(TEST_PORT)/api/v3/metrics', timeout=1).read()" >/dev/null 2>&1; then \
			break; \
		fi; \
		sleep 1; \
	done
	$(PYTHON) -c "from urllib.request import urlopen; endpoints=['/api/v3/metrics','/api/v3/players/latest','/api/v3/alerts/red','/api/v3/alerts/orange','/api/v3/alerts/yellow','/api/v3/teams/summary','/api/v3/leagues/summary','/api/v3/teams/risk']; [print(endpoint, urlopen('http://127.0.0.1:$(TEST_PORT)'+endpoint, timeout=10).status) for endpoint in endpoints]"
	$(PYTHON) -c "exec(\"from urllib.error import HTTPError\\nfrom urllib.request import urlopen\\nimport sys\\ntry:\\n    urlopen('http://127.0.0.1:$(TEST_PORT)/api/player-data', timeout=5)\\nexcept HTTPError as exc:\\n    print('/api/player-data', exc.code)\\n    sys.exit(0 if exc.code == 503 else 1)\\nraise SystemExit('legacy endpoint unexpectedly enabled')\")"
	@if grep -E "Impossible de charger les modèles du benchmark|Feature Engineering|FatiguePredictor" "$$LOG_FILE"; then \
		echo "Legacy warning detected during V3 test"; \
		exit 1; \
	fi
	echo "AthltyQ V3 tests passed."

clean-cache:
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	find . -type f \( -name "*.pyc" -o -name "*.pyo" \) -delete
	rm -rf .pytest_cache .mypy_cache .ruff_cache
