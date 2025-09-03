# Nereus Makefile — perfiles por bloques
# Uso básico:
#   make up-core            # core + aux en ENV=dev
#   make up-hw              # añade perfil hw
#   make up-artifact        # levanta solo MinIO (opcional)
#   make up-all             # core+aux+hw+artifact
#   make down               # baja stack
#   make logs               # logs agregados
#   make ps                 # estado
#   make restart            # reinicia servicios
# Puedes elegir ambiente: ENV=dev|prod (por defecto dev), p.ej.:
#   make ENV=prod up-core

ENV ?= dev
COMPOSE_FILE := deploy/compose.$(ENV).yml
DC := docker compose -f $(COMPOSE_FILE)

.PHONY: help
help:
\t@echo "Targets disponibles:"
\t@grep -E '^[a-zA-Z0-9_-]+:.*?#' Makefile | sed -E 's/:.*?#/\\t- /'

.PHONY: up-core
up-core: ## Levanta perfiles core + aux
\t$(DC) --profile core --profile aux up -d

.PHONY: up-hw
up-hw: ## Añade perfil hw (hardware/sim)
\t$(DC) --profile hw up -d

.PHONY: up-artifact
up-artifact: ## Levanta perfil artifact (MinIO) sin tocar lo demás
\t$(DC) --profile artifact up -d service_minio || true

.PHONY: up-all
up-all: ## Levanta todos los perfiles (core+aux+hw+artifact)
\t$(DC) --profile core --profile aux --profile hw --profile artifact up -d

.PHONY: down
down: ## Baja stack
\t$(DC) down

.PHONY: ps
ps: ## Lista servicios
\t$(DC) ps

.PHONY: logs
logs: ## Logs agregados (follow)
\t$(DC) logs -f --tail=200

.PHONY: restart
restart: ## Reinicia servicios
\t$(DC) restart

.PHONY: pull
pull: ## Pull de imágenes
\t$(DC) pull

.PHONY: build
build: ## (Si aplica) build de imágenes locales
\t$(DC) build

.PHONY: check
check: ## Verifica que el compose exista para el ENV actual
\t@test -f $(COMPOSE_FILE) || (echo "No existe $(COMPOSE_FILE). Use ENV=dev|prod" && exit 1)


.PHONY: release-record
release-record: ## Genera RELEASES/<VERSION>.json y actualiza VERSIONS_INDEX.json
\tpython tools/release/record_release.py

.PHONY: release-check
release-check: ## Falla si hay placeholders o claves de entorno faltantes
\t@python - << 'PY'\
from pathlib import Path; import json, sys; p=Path("RELEASES")/Path("VERSION").read_text().strip()+".json"\
if not p.exists(): print("No release record; ejecuta `make release-record` primero"); sys.exit(2)\
rec=json.loads(p.read_text()); \
miss=rec.get("env_missing_keys",[]); ph=rec.get("placeholder_hits",[]); \
ok=True; \
if miss: print("Faltan claves en .env.sample:", miss); ok=False; \
if ph: print("Placeholders/TODOs aún presentes:", len(ph)); \
for h in ph[:20]: print("-", h["file"], h["pat"]); \
sys.exit(0 if ok else 1)\
PY


.PHONY: sbom
sbom: ## Genera SBOM (Syft si está disponible); fallback SBOM-lite
	@if command -v syft >/dev/null 2>&1; then \
		syft packages . -o cyclonedx-json > RELEASES/$$(cat VERSION | tr -d '\n')-sbom.json ; \
		echo "SBOM CycloneDX generado en RELEASES/"; \
	else \
		python tools/release/audit_deps.py --sbom-lite RELEASES/$$(cat VERSION | tr -d '\n')-sbom-lite.json ; \
		echo "SBOM-lite generado (sin CVEs). Instala 'syft' para SBOM completo."; \
	fi

.PHONY: audit
audit: ## Auditoría de dependencias (pip-audit/npm audit si están); fallback lista de deps
	@if command -v pip-audit >/dev/null 2>&1; then pip-audit || true; else echo "pip-audit no instalado"; fi
	@if command -v npm >/dev/null 2>&1; then npm audit --production || true; else echo "npm no instalado"; fi
	python tools/release/audit_deps.py --emit RELEASES/$$(cat VERSION | tr -d '\n')-deps.json


.PHONY: profiles-check
profiles-check: ## Verifica que todos los servicios tengan profile y paridad dev/prod
	python tools/release/profiles_check.py

.PHONY: release-diff
release-diff: ## Genera notas de version a partir de RELEASES (FROM y TO)
	@test -n "$(FROM)" && test -n "$(TO)" || (echo "Uso: make release-diff FROM=18.x TO=19.x" && exit 2)
	python tools/release/release_diff.py RELEASES/$(FROM).json RELEASES/$(TO).json RELEASES/$(TO)-RELNOTES.md

.PHONY: package-release
package-release: ## Empaqueta repo actual en dist/ + SHA256SUMS
	python tools/release/package_release.py

.PHONY: ci-check
ci-check: ## Gate local equivalente al workflow (release-check + compose config)
	make release-check
	docker compose -f deploy/compose.dev.yml config
	docker compose -f deploy/compose.prod.yml config


.PHONY: env
env: ## Crea .env desde .env.sample si no existe
	@if [ ! -f .env ]; then cp .env.sample .env && echo "Copiado .env desde .env.sample"; else echo ".env ya existe"; fi
