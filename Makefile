.PHONY: setup dev mock seed test lint down

setup:
	@echo "Verify Python, Node, and Docker tools..."
	python --version
	node --version
	docker --version

dev:
	docker compose --env-file .env -f infra/docker-compose.yml up -d
	@echo "Infrastructure services (PostgreSQL, Redis, MinIO) started."

down:
	docker compose --env-file .env -f infra/docker-compose.yml down

mock:
	@echo "Mock API server will be wired in P1 (make mock)."

seed:
	@echo "Seed script will be wired in P2 (make seed)."

test:
	@echo "Tests will be wired in P1 (pytest + vitest)."

lint:
	@echo "Linters will be wired in P1 (ruff, mypy, eslint, tsc)."
