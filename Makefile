SHELL := /bin/bash
COMPOSE := docker compose

.PHONY: bootstrap up-infra up-gpu down logs models lint format test test-integration evaluate train-verifier train-reranker train-temporal create-admin seed-demo

bootstrap:
	python3 -m venv .venv
	. .venv/bin/activate && pip install -U pip uv && uv pip install -e 'apps/api[dev]' -e 'apps/model_runtime[dev]'
	cd apps/web && npm ci

up-infra:
	$(COMPOSE) up -d postgres redis minio minio-init qdrant neo4j clamav mlflow prometheus grafana

up-gpu:
	$(COMPOSE) -f docker-compose.yml -f docker-compose.gpu.yml up -d --build

down:
	$(COMPOSE) -f docker-compose.yml -f docker-compose.gpu.yml down

logs:
	$(COMPOSE) logs -f --tail=200

models:
	python scripts/download_models.py

lint:
	ruff check apps/api apps/model_runtime training evaluation scripts
	ruff format --check apps/api apps/model_runtime training evaluation scripts
	mypy apps/api/proofmesh apps/model_runtime/model_runtime
	cd apps/web && npm run lint && npm run typecheck

format:
	ruff check --fix apps/api apps/model_runtime training evaluation scripts
	ruff format apps/api apps/model_runtime training evaluation scripts
	cd apps/web && npm run format

test:
	ENVIRONMENT=test pytest -q apps/api/tests --ignore=apps/api/tests/integration --cov=apps/api/proofmesh --cov-report=term-missing

# Requires the Docker infrastructure.
test-integration:
	pytest -q apps/api/tests/integration

evaluate:
	python evaluation/run_all.py --config evaluation/config.yaml

train-verifier:
	python training/verifier/train.py --config training/verifier/config.yaml

train-reranker:
	python training/reranker/train.py --config training/reranker/config.yaml

train-temporal:
	python training/temporal/train.py --config training/temporal/config.yaml

create-admin:
	python scripts/create_admin.py --email '$(EMAIL)' --password '$(PASSWORD)'

seed-demo:
	python scripts/seed_demo.py
