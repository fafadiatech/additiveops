include .env
export

PROJECT_NAME := additiveops
SITE_NAME    ?= additiveops.localhost
COMPOSE      := docker compose --project-name $(PROJECT_NAME) -f docker-compose.yml

.DEFAULT_GOAL := help

.PHONY: help build start stop restart logs shell bench setup-site install reset-site nuke migrate

help:
	@echo ""
	@echo "  AdditiveOps — ERPNext Dev Environment (current target: $(FRAPPE_VERSION))"
	@echo "  ======================================="
	@echo ""
	@echo "  First-time setup:"
	@echo "    make install      Build image, start services, create site (all-in-one)"
	@echo "    --- or step by step ---"
	@echo "    make build        Build the custom Docker image"
	@echo "    make start        Start all services"
	@echo "    make setup-site   Create the ERPNext site and install apps"
	@echo ""
	@echo "  Daily use:"
	@echo "    make logs         Tail logs from all services"
	@echo "    make shell        Open a bash shell in the backend container"
	@echo "    make bench CMD=.. Run a bench command (e.g. make bench CMD='list-apps')"
	@echo "    make stop         Stop all services"
	@echo "    make restart      Restart all services"
	@echo ""
	@echo "  Danger zone:"
	@echo "    make reset-site   Drop and recreate the site (data loss!)"
	@echo "    make nuke         Remove containers AND volumes (total reset)"
	@echo ""

## ── Build ────────────────────────────────────────────────────────────────────

build:
	@echo ">>> Building custom ERPNext image with additiveops app..."
	docker build --no-cache \
		--build-arg FRAPPE_BRANCH=$(FRAPPE_VERSION) \
		-t $(CUSTOM_IMAGE):$(CUSTOM_TAG) \
		.
	@echo ">>> Image built: $(CUSTOM_IMAGE):$(CUSTOM_TAG)"

## ── Lifecycle ────────────────────────────────────────────────────────────────

start:
	@echo ">>> Starting services..."
	$(COMPOSE) up -d

stop:
	$(COMPOSE) stop

restart:
	$(COMPOSE) restart

logs:
	$(COMPOSE) logs -f --tail=100

## ── Site setup ───────────────────────────────────────────────────────────────

# One-shot first-time setup: build image → start services → create site
install: build start setup-site
	@echo ""
	@echo "  ✓ AdditiveOps is ready."
	@echo "  Open: http://$(SITE_NAME):$(HTTP_PUBLISH_PORT)"
	@echo "  User: Administrator / $(ADMIN_PASSWORD)"
	@echo ""
	@echo "  Add to /etc/hosts if not present:"
	@echo "    127.0.0.1  $(SITE_NAME)"

setup-site:
	@echo ">>> Waiting for services to be ready..."
	@sleep 10
	@echo ">>> Creating site: $(SITE_NAME)"
	$(COMPOSE) exec backend bench new-site $(SITE_NAME) \
		--mariadb-user-host-login-scope='%' \
		--db-root-password $(DB_PASSWORD) \
		--admin-password $(ADMIN_PASSWORD) \
		--install-app erpnext \
		--install-app additiveops
	@echo ">>> Enabling developer mode..."
	$(COMPOSE) exec backend bench --site $(SITE_NAME) set-config developer_mode 1
	@echo ">>> Fixing PDF generation (wkhtmltopdf can't resolve *.localhost inside the container)..."
	$(COMPOSE) exec backend bench --site $(SITE_NAME) set-config host_name "http://frontend:8080"
	$(COMPOSE) exec backend bash -c "ln -sf $(SITE_NAME) sites/frontend"
	$(COMPOSE) exec backend bench --site $(SITE_NAME) clear-cache
	@echo ">>> Setting default site..."
	$(COMPOSE) exec backend bench use $(SITE_NAME)
	@echo ""
	@echo ">>> Site ready! Open http://$(SITE_NAME):$(HTTP_PUBLISH_PORT)"
	@echo ">>> Username: Administrator"
	@echo ">>> Password: $(ADMIN_PASSWORD)"
	@echo ""
	@echo ">>> Add this to /etc/hosts if not already present:"
	@echo "    127.0.0.1  $(SITE_NAME)"

## ── Shell / bench shortcuts ──────────────────────────────────────────────────

shell:
	$(COMPOSE) exec backend bash

# Usage: make bench CMD="list-apps --site additiveops.localhost"
bench:
	$(COMPOSE) exec backend bench $(CMD)

migrate:
	@echo ">>> Running bench migrate..."
	$(COMPOSE) exec backend bench --site $(SITE_NAME) migrate
	@echo ">>> Migrate complete."

## ── Danger zone ──────────────────────────────────────────────────────────────

reset-site:
	@echo ">>> WARNING: This will DROP the site database and recreate it."
	@read -p "Continue? [y/N] " yn; [ "$$yn" = "y" ] || [ "$$yn" = "Y" ] || exit 1
	$(COMPOSE) exec backend bench drop-site $(SITE_NAME) \
		--db-root-password $(DB_PASSWORD) --force || true
	$(MAKE) setup-site

nuke:
	@echo ">>> WARNING: This removes ALL containers and volumes (complete reset)."
	@read -p "Continue? [y/N] " yn; [ "$$yn" = "y" ] || [ "$$yn" = "Y" ] || exit 1
	$(COMPOSE) down -v --remove-orphans
