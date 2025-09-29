# Function to display usage instructions
show_usage() {
    echo "Usage: ./dev_start.sh [command]"
    echo ""
    echo "Available commands:"
    echo "  start       - Start the development environment"
    echo "  stop        - Stop the development environment"
    echo "  restart     - Restart the development environment"
    echo "  rebuild     - Rebuild and start the development environment"
    echo "  logs        - Show logs from all containers"
    echo "  ps          - Show status of containers"
    echo "  clean       - Stop containers and remove volumes"
    echo ""
}

# Path to your compose file
COMPOSE_FILE="docker-compose.yml"

# Check if a command is provided
if [ $# -eq 0 ]; then
    show_usage
    exit 1
fi

# Process commands
case "$1" in
    "start")
        echo "🚀 Starting development environment..."
        docker compose -f "$COMPOSE_FILE" up -d
        ;;
    
    "stop")
        echo "🛑 Stopping development environment..."
        docker compose -f "$COMPOSE_FILE" down
        ;;
    
    "restart")
        echo "🔄 Restarting development environment..."
        docker compose -f "$COMPOSE_FILE" down
        docker compose -f "$COMPOSE_FILE" up -d
        ;;
    
    "rebuild")
        echo "🔨 Rebuilding development environment..."
        docker compose -f "$COMPOSE_FILE" down
        docker compose -f "$COMPOSE_FILE" build --no-cache
        docker compose -f "$COMPOSE_FILE" up -d
        ;;
    
    "logs")
        if [ "$2" ]; then
            echo "📜 Showing logs for service: $2"
            docker compose -f "$COMPOSE_FILE" logs -f "$2"
        else
            echo "📜 Showing logs for all services..."
            docker compose -f "$COMPOSE_FILE" logs -f
        fi
        ;;
    
    "ps")
        echo "📋 Showing container status..."
        docker compose -f "$COMPOSE_FILE" ps
        ;;
    
    "clean")
        echo "🧹 Cleaning up development environment..."
        docker compose -f "$COMPOSE_FILE" down -v
        ;;
    
    *)
        echo "❌ Invalid command: $1"
        show_usage
        exit 1
        ;;
esac
