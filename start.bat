@echo off
REM OpsOrchestrion Startup Script for Windows

echo.
echo ========================================
echo   OpsOrchestrion Platform Startup
echo ========================================
echo.

REM Check if .env exists
if not exist .env (
    echo WARNING: .env file not found. Creating from template...
    copy .env.example .env
    echo.
    echo Created .env file. Please edit it with your configuration:
    echo   - OPENAI_API_KEY
    echo   - API_SECRET_KEY (min 32 characters)
    echo.
    pause
)

REM Start Docker Compose
echo Starting Docker containers...
docker-compose up -d

echo.
echo Waiting for services to be ready...
timeout /t 10 /nobreak >nul

REM Display access information
echo.
echo ========================================
echo   OpsOrchestrion is running!
echo ========================================
echo.
echo Services:
echo   - API:        http://localhost:8000
echo   - API Docs:   http://localhost:8000/docs
echo   - n8n:        http://localhost:5678 (admin/admin)
echo   - Prometheus: http://localhost:9090
echo   - Grafana:    http://localhost:3000 (admin/admin)
echo.
echo Metrics:     http://localhost:8000/metrics
echo Health:      http://localhost:8000/health
echo.
echo ========================================
echo.
echo Next Steps:
echo   1. Import n8n workflows from n8n/workflows/
echo   2. Test with: python examples\trigger_ci_failure.py
echo   3. View logs: docker-compose logs -f api
echo.
echo To stop: docker-compose down
echo.
pause
