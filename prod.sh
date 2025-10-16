#!/bin/bash
set -e

# Function to display usage instructions
show_usage() {
    echo "Usage: ./prod.sh [command] [branch]"
    echo ""
    echo "Available commands:"
    echo "  start [branch]   - Checkout branch (default: main) and start environment"
    echo "  stop             - Stop the production environment"
    echo "  restart [branch] - Restart environment (optional branch checkout)"
    echo "  rebuild [branch] - Rebuild environment (optional branch checkout)"
    echo "  logs [service]   - Show logs (specific service optional)"
    echo "  ps               - Show container status"
    echo "  console          - Open an interactive bash shell in the app-shell container"
    echo "  clean            - Stop containers and remove volumes"
    echo ""
}

# Path to your compose file
COMPOSE_FILE="docker-compose.prod.yml"

# Check if a command is provided
if [ $# -eq 0 ]; then
    show_usage
    exit 1
fi

COMMAND=$1
BRANCH=${2:-main}  # Default branch is 'main'

# Function to checkout git branch if needed
checkout_branch_if_needed() {
    if [[ "$COMMAND" == "start" || "$COMMAND" == "restart" || "$COMMAND" == "rebuild" ]]; then
        echo "🔍 Checking out Git branch: $BRANCH"
        git fetch origin "$BRANCH" || true
        git checkout "$BRANCH" || {
            echo "❌ Failed to checkout branch '$BRANCH'"
            exit 1
        }
        echo "⬇️  Pulling latest changes..."
        git pull origin "$BRANCH" || true
        echo "✅ On branch: $(git rev-parse --abbrev-ref HEAD)"
        echo ""
    fi
}

# Process commands
case "$COMMAND" in
    "start")
        checkout_branch_if_needed
        echo "🚀 Starting production environment..."
        docker compose -f "$COMPOSE_FILE" up -d
        ;;
    
    "stop")
        echo "🛑 Stopping production environment..."
        docker compose -f "$COMPOSE_FILE" down
        ;;
    
    "restart")
        checkout_branch_if_needed
        echo "🔄 Restarting production environment..."
        docker compose -f "$COMPOSE_FILE" down
        docker compose -f "$COMPOSE_FILE" up -d
        ;;
    
    "rebuild")
        checkout_branch_if_needed
        echo "🔨 Rebuilding production environment..."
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
        echo "🧹 Cleaning up production environment..."
        docker compose -f "$COMPOSE_FILE" down -v
        ;;
    
    *)
        echo "❌ Invalid command: $COMMAND"
        show_usage
        exit 1
        ;;
esac
