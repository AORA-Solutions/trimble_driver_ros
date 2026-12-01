# Temporary field-test image: applanix_driver + trimble_driver_ros on ROS 2 Humble.
# Build via field_test/compose.yaml (it supplies the additional build contexts).
FROM ros:humble-ros-base

ENV DEBIAN_FRONTEND=noninteractive \
    TRIMBLE_ENABLE_AUTOWARE=1 \
    TRIMBLE_ENABLE_APPLANIX_COMPAT=1

RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
        libboost-system-dev \
        libgeographic-dev \
        libpcap-dev \
        python3-colcon-common-extensions \
        ros-humble-ros2bag \
        ros-humble-rosbag2-storage-default-plugins \
        ros-humble-tf2-geometry-msgs \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /ws
COPY --from=applanix_driver . src/applanix_driver/
COPY --from=autoware_sensing_msgs . src/autoware_sensing_msgs/
COPY gsof_msgs src/trimble_driver_ros_repo/gsof_msgs
COPY trimble_interfaces src/trimble_driver_ros_repo/trimble_interfaces
COPY trimble_driver_ros src/trimble_driver_ros_repo/trimble_driver_ros

RUN apt-get update \
    && rosdep install --from-paths src -i -r -y \
    && rm -rf /var/lib/apt/lists/*

RUN . /opt/ros/humble/setup.sh \
    && colcon build --merge-install \
        --cmake-args -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF

RUN printf '#!/bin/bash\nset -e\nsource /opt/ros/humble/setup.bash\nsource /ws/install/setup.bash\nexec "$@"\n' \
        > /ros_entrypoint.sh \
    && chmod +x /ros_entrypoint.sh
ENTRYPOINT ["/ros_entrypoint.sh"]
