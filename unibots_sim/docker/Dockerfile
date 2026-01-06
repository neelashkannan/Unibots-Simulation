# Unibots Simulation Environment
# ROS2 Jazzy with Gazebo Harmonic and Foxglove Bridge
# Using Jazzy (stable LTS) instead of Kilted due to package availability

FROM osrf/ros:jazzy-desktop

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive
ENV ROS_DISTRO=jazzy
ENV GZ_VERSION=harmonic

# Install Gazebo and ROS-Gazebo bridge packages with retry logic
RUN for i in 1 2 3 4 5; do \
        apt-get update && \
        apt-get install -y --fix-missing \
            ros-${ROS_DISTRO}-ros-gz \
            ros-${ROS_DISTRO}-foxglove-bridge \
            ros-${ROS_DISTRO}-tf2-ros \
            ros-${ROS_DISTRO}-robot-state-publisher \
            ros-${ROS_DISTRO}-xacro \
            ros-${ROS_DISTRO}-image-transport \
        && break || { \
            echo "Retry $i..."; \
            apt-get clean; \
            rm -rf /var/lib/apt/lists/*; \
            sleep $((i * 10)); \
        }; \
    done && rm -rf /var/lib/apt/lists/*

# Create workspace
WORKDIR /ros2_ws
RUN mkdir -p src

# Copy simulation package
COPY ros2_ws/src/unibots_gazebo /ros2_ws/src/unibots_gazebo

# Copy Gazebo models and worlds
COPY gazebo/models /usr/share/gz/gz-sim8/models
COPY gazebo/worlds /usr/share/gz/gz-sim8/worlds

# Build workspace
RUN /bin/bash -c "source /opt/ros/${ROS_DISTRO}/setup.bash && \
    cd /ros2_ws && \
    colcon build --symlink-install"

# Create entrypoint script
RUN echo '#!/bin/bash\n\
set -e\n\
source /opt/ros/${ROS_DISTRO}/setup.bash\n\
source /ros2_ws/install/setup.bash\n\
exec "$@"' > /entrypoint.sh && chmod +x /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]
CMD ["bash"]
