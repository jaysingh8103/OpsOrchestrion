#!/bin/bash

# OpsOrchestrion Startup Script

echo "🎭 Starting OpsOrchestrion Platform..."
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from template..."
    cp .env.example .env
    echo "✅ Created .env file. Please edit it with your configuration."
    echo ""
    echo "Required:"
    echo "  - OPENAI_API_KEY"
    echo "  - API_SECRET_KEY (min 32 characters)"
    echo ""
    read -p "Press Enter after configuring .env to continue..."
fi

# Start Docker Compose
echo "🐳 Starting Docker containers..."
docker-compose up -d

echo ""
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check health
echo ""
echo "🏥 Checking service health..."

API_HEALTH=$(curl -s http://localhost:8000/health 2>/dev/null)
if [ $? -eq 0 ]; then
    echo "✅ API is healthy"
else
    echo "❌ API is not responding"
fi

# Display access information
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🎉 OpsOrchestrion is running!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📡 Services:"
echo "  • API:        http://localhost:8000"
echo "  • API Docs:   http://localhost:8000/docs"
echo "  • n8n:        http://localhost:5678 (admin/admin)"
echo "  • Prometheus: http://localhost:9090"
echo "  • Grafana:    http://localhost:3000 (admin/admin)"
echo ""
echo "📊 Metrics:     http://localhost:8000/metrics"
echo "🏥 Health:      http://localhost:8000/health"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📚 Next Steps:"
echo "  1. Import n8n workflows from n8n/workflows/"
echo "  2. Test with: python examples/trigger_ci_failure.py"
echo "  3. View logs: docker-compose logs -f api"
echo ""
echo "🛑 To stop: docker-compose down"
echo ""
