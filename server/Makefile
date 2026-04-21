.PHONY: dev worker shell db-up db-down migrate db-list db-clear lint

lint:
	uv run ruff check app/

dev:
	uv run --env-file .env flask --app run run --debug

shell:
	uv run --env-file .env flask --app run shell

migrate:
	uv run --env-file .env flask db migrate -m "$(m)"

db-up:
	podman-compose up -d db redis

db-down:
	podman-compose down

db-list:
	@podman-compose exec db psql -U developer -d agents \
		-c "SELECT id, email, created_at FROM users;" \
		-c "SELECT id, user_id, type, status, created_at FROM integrations;"
db-clear:
	@if [ "$(YES)" != "1" ]; then \
		read -p "Wipe users and integrations? [y/N] " confirm && [ "$$confirm" = "y" ] || exit 1; \
	fi
	@podman-compose exec db psql -U developer -d agents \
		-c "TRUNCATE users CASCADE;"