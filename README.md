# Unibots Arena Simulation

A complete simulation environment for the Unibots competition arena using:
- **ROS2 Jazzy** - Stable ROS2 LTS distribution
- **Gazebo Harmonic** - Modern physics simulation (headless mode)
- **Foxglove Bridge** - Web-based visualization

> **Note**: The Docker build uses `osrf/ros:jazzy-desktop` as the base image. If you encounter 400 errors during build, the package mirrors may be experiencing temporary issues - try again later.

## Arena Specifications (from Rulebook)

| Feature | Specification |
|---------|---------------|
| Floor | 2000mm × 2000mm, white |
| Walls | 150mm tall, black |
| Scoring Zones | 800mm wide nets, 200mm deep |
| Wall Colors | North=Yellow, East=Orange, South=Purple, West=Green |
| AprilTags | 24 tags (36h11 family), 100×100mm, IDs 0-23 |
| Line Tracks | 4 rounded-square tracks, 19mm black tape |

### AprilTag Layout
- **North Wall (Y=+1.0)**: Tags 0-5
- **East Wall (X=+1.0)**: Tags 6-11
- **South Wall (Y=-1.0)**: Tags 12-17
- **West Wall (X=-1.0)**: Tags 18-23

## Quick Start

```bash
# Make the start script executable
chmod +x scripts/start_sim.sh

# Start the simulation
./scripts/start_sim.sh
```

## Manual Setup

### 1. Generate AprilTag Textures
```bash
python3 scripts/generate_apriltags.py
```

### 2. Build Docker Image
```bash
docker-compose build
```

### 3. Start Simulation
```bash
docker-compose up -d
```

## Viewing in Foxglove

1. Open [Foxglove Studio](https://studio.foxglove.dev)
2. Click **Open connection**
3. Select **Foxglove WebSocket**
4. Enter: `ws://localhost:8765`

### Available Topics
| Topic | Description |
|-------|-------------|
| `/arena_camera/image` | Isometric view of arena |
| `/topdown_camera/image` | Bird's eye view |
| `/clock` | Simulation clock |
| `/tf` | Transform frames |

## Docker Commands

```bash
# View logs
docker-compose logs -f

# Stop simulation
docker-compose down

# Rebuild after changes
docker-compose build --no-cache

# Shell into container
docker exec -it unibots bash
```

## File Structure

```
unibots_sim/
├── docker/
│   └── Dockerfile              # ROS2 Kilted + Gazebo Harmonic
├── docker-compose.yml          # Container orchestration
├── gazebo/
│   ├── models/
│   │   └── arena/
│   │       ├── model.config
│   │       ├── model.sdf       # Arena model with walls, tags, tracks
│   │       └── materials/
│   │           └── textures/   # AprilTag PNG textures
│   └── worlds/
│       └── unibots_arena.sdf   # World with cameras and lighting
├── ros2_ws/
│   └── src/
│       └── unibots_gazebo/
│           ├── launch/
│           │   └── arena_sim.launch.py
│           ├── config/
│           │   └── foxglove_layout.json
│           ├── package.xml
│           └── CMakeLists.txt
├── scripts/
│   ├── generate_apriltags.py   # AprilTag texture generator
│   └── start_sim.sh            # Quick start script
└── README.md
```

## Camera Views

### Isometric Camera (`/arena_camera/image`)
- Position: (2.5, -2.5, 3.0)
- Looking at arena center from corner
- 1280×720 resolution, 30 FPS

### Top-Down Camera (`/topdown_camera/image`)
- Position: (0, 0, 4.0)
- Direct overhead view
- 1024×1024 resolution, 30 FPS

## Troubleshooting

### No image in Foxglove
- Ensure Gazebo is running: `docker-compose logs unibots`
- Check topics: `docker exec -it unibots ros2 topic list`

### Container won't start
- Check Docker is running
- Ensure port 8765 is free: `lsof -i :8765`

### Rebuild from scratch
```bash
docker-compose down
docker rmi unibots-sim:kilted
docker-compose build --no-cache
docker-compose up -d
```
