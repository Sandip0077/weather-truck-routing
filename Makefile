.PHONY: api web test lint
api:
	cd backend && python3 manage.py runserver
web:
	cd frontend && npm run dev
test:
	cd backend && pytest
lint:
	cd backend && ruff check . && black --check .
	cd frontend && npm run lint && npm run format:check
