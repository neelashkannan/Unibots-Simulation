#!/bin/bash
# Unibots Simulation Startup Script
# Builds and starts the Docker container with the simulation

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "================================================"
echo "  Unibots Arena Simulation"
echo "  ROS2 Kilted Kaiju + Gazebo Harmonic + Foxglove"
echo "================================================"
echo ""

cd "$PROJECT_DIR"

# Generate AprilTag textures if they don't exist
if [ ! -f "gazebo/models/arena/materials/textures/tag36h11_0.png" ]; then
    echo "[1/4] Generating AprilTag textures..."
    python3 scripts/generate_apriltags.py
else
    echo "[1/4] AprilTag textures already exist, skipping..."
fi

# Build Docker image
echo ""
echo "[2/4] Building Docker image 'unibots-sim:kilted'..."
docker-compose build

# Stop any existing container
echo ""
echo "[3/4] Stopping any existing 'unibots' container..."
docker-compose down 2>/dev/null || true

# Start the simulation
echo ""
echo "[4/4] Starting simulation..."
docker-compose up -d

echo ""
echo "================================================"
echo "  Simulation Started!"
echo "================================================"
echo ""
echo "  Foxglove WebSocket: ws://localhost:8765"
echo ""
echo "  To view in Foxglove Studio:"
echo "    1. Open https://studio.foxglove.dev"
echo "    2. Click 'Open connection'"
echo "    3. Select 'Foxglove WebSocket'"
echo "    4. Enter: ws://localhost:8765"
echo ""
echo "  Available camera topics:"
echo "    - /arena_camera/image  (isometric view)"
echo "    - /topdown_camera/image (bird's eye view)"
echo ""
echo "  To view logs:  docker-compose logs -f"
echo "  To stop:       docker-compose down"
echo "================================================"
