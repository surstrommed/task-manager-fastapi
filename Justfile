set dotenv-load := true

dev:
    docker-compose up -d postgres redis
    @echo "Waiting for database..."
    sleep 5
    @echo "Applying database migrations..."
    alembic upgrade head
    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

test:
    docker-compose -f docker-compose.test.yml up -d test-db test-redis
    @echo "Waiting for test services..."
    sleep 5
    @echo "Applying test database migrations..."
    TESTING=1 alembic upgrade head
    @echo "Running tests..."
    TESTING=1 pytest -q
    docker-compose -f docker-compose.test.yml down

db-init:
    docker-compose up -d postgres redis
    sleep 5
    alembic upgrade head
    @echo "Database initialized with latest migrations"

db-migrate message:
    @echo "Creating new migration: {{message}}"
    alembic revision --autogenerate -m "{{message}}"

db-upgrade:
    @echo "Applying migrations..."
    alembic upgrade head

db-downgrade:
    @echo "Downgrading migrations..."
    alembic downgrade -1

db-reset:
    @echo "Resetting development database..."
    docker-compose down -v
    docker-compose up -d postgres redis
    sleep 5
    alembic upgrade head
    @echo "Development database reset complete"

db-status:
    @echo "Migration status:"
    alembic current
    @echo ""
    @echo "Migration history:"
    alembic history --verbose

dev-down:
    docker-compose down

clean:
    @echo "Cleaning ALL environments..."
    docker-compose down -v
    docker-compose -f docker-compose.test.yml down -v
    docker-compose -f docker-compose.prod.yml down -v
    @echo "All containers and volumes cleaned up"

prod-up:
    @echo "Starting production services..."
    docker-compose -f docker-compose.prod.yml --env-file .env.production up -d

prod-down:
    @echo "Stopping production services..."
    docker-compose -f docker-compose.prod.yml down

prod-restart:
    @echo "Restarting production services..."
    docker-compose -f docker-compose.prod.yml restart

prod-logs:
    @echo "Showing production logs..."
    docker-compose -f docker-compose.prod.yml logs -f

prod-logs-app:
    @echo "Showing app logs..."
    docker-compose -f docker-compose.prod.yml logs -f app

prod-logs-nginx:
    @echo "Showing nginx logs..."
    docker-compose -f docker-compose.prod.yml logs -f nginx

prod-logs-db:
    @echo "Showing database logs..."
    docker-compose -f docker-compose.prod.yml logs -f postgres

prod-status:
    @echo "Production containers status:"
    docker-compose -f docker-compose.prod.yml ps

prod-shell:
    @echo "Opening shell in app container..."
    docker-compose -f docker-compose.prod.yml exec app bash

prod-shell-db:
    @echo "Opening shell in database container..."
    docker-compose -f docker-compose.prod.yml exec postgres psql "${DATABASE_URL}"

prod-build:
    @echo "Building production images..."
    docker-compose -f docker-compose.prod.yml build --no-cache

prod-update:
    @echo "Updating production deployment..."
    docker-compose -f docker-compose.prod.yml down
    docker-compose -f docker-compose.prod.yml build --no-cache
    docker-compose -f docker-compose.prod.yml --env-file .env.production up -d
    @echo "Production deployment updated!"

prod-db-backup:
    @echo "Creating database backup..."
    mkdir -p backup
    docker-compose -f docker-compose.prod.yml exec postgres pg_dump "${DATABASE_URL}" > backup/backup_$(date +%Y%m%d_%H%M%S).sql
    @echo "Backup created in backup/ directory"

prod-db-restore file:
    @echo "Restoring database from {{file}}..."
    docker-compose -f docker-compose.prod.yml exec -T postgres psql "${DATABASE_URL}" < {{file}}
    @echo "Database restored from {{file}}"

prod-db-restore-latest:
    @echo "Restoring from latest backup..."
    docker-compose -f docker-compose.prod.yml exec -T postgres psql "${DATABASE_URL}" < backup/latest.sql
    @echo "Database restored from latest backup"

prod-db-migrate:
    @echo "Running database migrations in production..."
    docker-compose -f docker-compose.prod.yml exec app alembic upgrade head

prod-db-rollback:
    @echo "Rolling back last migration in production..."
    docker-compose -f docker-compose.prod.yml exec app alembic downgrade -1

prod-clean:
    @echo "Cleaning production containers and volumes..."
    docker-compose -f docker-compose.prod.yml down -v
    @echo "Production environment cleaned up"

prod-setup:
    @echo "Setting up production environment for the first time..."
    docker-compose -f docker-compose.prod.yml build
    
    @echo "Starting PostgreSQL and Redis..."
    docker-compose -f docker-compose.prod.yml up -d postgres redis
    
    @echo "Waiting for PostgreSQL to be ready..."
    @until docker exec taskmanager-db-prod pg_isready -U taskmanager_user -d taskmanager_prod > /dev/null 2>&1; do \
        echo "PostgreSQL not ready yet..."; sleep 2; \
    done
    
    @echo "Starting app and nginx..."
    docker-compose -f docker-compose.prod.yml up -d app nginx
    
    @echo "Waiting for app container to be fully running..."
    @until docker ps --filter "name=taskmanager-app-prod" --filter "status=running" | grep -q taskmanager-app-prod; do \
        echo "App container starting..."; sleep 2; \
    done
    
    @echo "Running database migrations..."
    docker-compose -f docker-compose.prod.yml exec app alembic upgrade head
    
    @echo "Production setup complete!"

status:
    @echo "=== Development Environment ==="
    @docker-compose ps 2>/dev/null || echo "Not running"
    @echo ""
    @echo "=== Test Environment ==="
    @docker-compose -f docker-compose.test.yml ps 2>/dev/null || echo "Not running"
    @echo ""
    @echo "=== Production Environment ==="
    @docker-compose -f docker-compose.prod.yml ps 2>/dev/null || echo "Not running"

db-connect-dev:
    @echo "Connecting to development database..."
    psql postgresql://user:password@localhost:5432/taskmanager

db-connect-test:
    @echo "Connecting to test database..."
    psql postgresql://testuser:testpass@localhost:5433/test_taskmanager

db-connect-prod:
    @echo "Connecting to production database..."
    psql "${EXTERNAL_DATABASE_URL}"

backup-list:
    @echo "Available backups:"
    @ls -la backup/ 2>/dev/null || echo "No backups found"

backup-clean:
    @echo "Cleaning old backups..."
    @find backup/ -name "*.sql" -mtime +30 -delete 2>/dev/null || true
    @echo "Backups older than 30 days deleted"

setup-dev:
    @echo "Setting up development environment..."
    docker-compose up -d postgres redis
    sleep 5
    alembic upgrade head
    @echo "Development environment ready! Run 'just dev' to start the server"

setup-prod:
    @echo "Setting up production environment..."
    just prod-setup

help:
    @echo "Available commands:"
    @echo ""
    @echo "Development:"
    @echo "  just dev              - Start development server"
    @echo "  just test             - Run tests"
    @echo "  just dev-down         - Stop development services"
    @echo "  just setup-dev        - Setup development environment"
    @echo ""
    @echo "Database:"
    @echo "  just db-init          - Initialize database"
    @echo "  just db-migrate       - Create new migration"
    @echo "  just db-upgrade       - Apply migrations"
    @echo "  just db-reset         - Reset development database"
    @echo "  just db-status        - Show migration status"
    @echo ""
    @echo "Production:"
    @echo "  just prod-up          - Start production services"
    @echo "  just prod-down        - Stop production services"
    @echo "  just prod-setup       - First-time production setup"
    @echo "  just prod-status      - Show production status"
    @echo "  just prod-logs        - Show production logs"
    @echo "  just prod-update      - Update production deployment"
    @echo ""
    @echo "Backup:"
    @echo "  just prod-db-backup   - Backup production database"
    @echo "  just prod-db-restore  - Restore from backup"
    @echo "  just backup-list      - List available backups"
    @echo ""
    @echo "Maintenance:"
    @echo "  just status           - Show all environments status"
    @echo "  just clean            - Clean all environments"
    @echo "  just help             - Show this help"
