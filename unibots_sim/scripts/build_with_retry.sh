#!/bin/bash
# Build script with retry logic for transient mirror issues
# The Ubuntu/ROS package mirrors sometimes return 400 errors

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_DIR"

echo "================================================"
echo "  Unibots Arena Simulation - Docker Build"
echo "  ROS2 Jazzy + Gazebo Harmonic + Foxglove"
echo "================================================"
echo ""
echo "Note: Package mirrors may be experiencing issues."
echo "This script will retry the build up to 5 times."
echo ""

MAX_ATTEMPTS=5
ATTEMPT=1

while [ $ATTEMPT -le $MAX_ATTEMPTS ]; do
    echo "[Attempt $ATTEMPT/$MAX_ATTEMPTS] Building Docker image..."
    
    if docker compose -f docker-compose.yml build 2>&1; then
        echo ""
        echo "✅ Build successful!"
        echo ""
        echo "To start the simulation:"
        echo "  docker compose up -d"
        echo ""
        echo "Foxglove WebSocket: ws://localhost:8765"
        exit 0
    else
        echo ""
        echo "❌ Build failed (attempt $ATTEMPT)"
        
        if [ $ATTEMPT -lt $MAX_ATTEMPTS ]; then
            WAIT_TIME=$((ATTEMPT * 30))
            echo "Waiting ${WAIT_TIME}s before retry..."
            sleep $WAIT_TIME
        fi
    fi
    
    ATTEMPT=$((ATTEMPT + 1))
done

echo ""
echo "❌ Build failed after $MAX_ATTEMPTS attempts."
echo ""
echo "The package mirrors may be experiencing issues."
echo "Please try again later or check:"
echo "  - https://status.ros.org"
echo "  - https://status.ubuntu.com"
exit 1
