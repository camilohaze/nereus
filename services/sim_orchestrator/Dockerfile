# syntax=docker/dockerfile:1.6
ARG ROS_IMAGE=ros:humble-ros-base
FROM $ROS_IMAGE AS base
ENV DEBIAN_FRONTEND=noninteractive
SHELL ["/bin/bash", "-c"]

FROM base AS builder
RUN apt-get update && apt-get install -y curl --no-install-recommends \
    ros-$ROS_DISTRO-rosbridge-server \
    python3-colcon-common-extensions \
    python3-vcstool \
    python3-rosdep \
    build-essential \
    git \
 && rm -rf /var/lib/apt/lists/*

RUN rosdep init 2>/dev/null || true

WORKDIR /ws
COPY . /ws/src
RUN source /opt/ros/$ROS_DISTRO/setup.bash && \
    rosdep update && \
    rosdep install --from-paths src --ignore-src -y --rosdistro $ROS_DISTRO && \
    colcon build --merge-install --cmake-args -DCMAKE_BUILD_TYPE=Release

FROM base AS entry
RUN printf '%s\n' '#!/bin/bash' \
    'set -e' \
    'source /opt/ros/$ROS_DISTRO/setup.bash' \
    'if [ -f /ws/install/setup.bash ]; then source /ws/install/setup.bash; fi' \
    'exec "$@"' > /ros_entrypoint.sh && chmod +x /ros_entrypoint.sh

FROM base AS dev
COPY --from=builder /ws /ws
COPY --from=entry /ros_entrypoint.sh /ros_entrypoint.sh
WORKDIR /ws
ENV ROS_DOMAIN_ID=${ROS_DOMAIN_ID:-0}
COPY orchestrator_boot.py /usr/local/bin/orchestrator_boot.py
RUN chmod +x /usr/local/bin/orchestrator_boot.py
ENTRYPOINT ["/ros_entrypoint.sh"]

FROM base AS runtime
COPY --from=builder /ws/install /ws/install
COPY --from=entry /ros_entrypoint.sh /ros_entrypoint.sh
WORKDIR /ws
ENV ROS_DOMAIN_ID=${ROS_DOMAIN_ID:-0}
COPY orchestrator_boot.py /usr/local/bin/orchestrator_boot.py
RUN chmod +x /usr/local/bin/orchestrator_boot.py
ENTRYPOINT ["/ros_entrypoint.sh"]
