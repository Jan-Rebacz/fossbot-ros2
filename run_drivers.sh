#!/bin/bash
source /opt/ros/jazzy/setup.bash

# export LIBGL_ALWAYS_SOFTWARE=1
# export MESA_GL_VERSION_OVERRIDE=3.3

# 1. Uruchomienie kamery USB (jesli podpieta)
ros2 run usb_cam usb_cam_node_exe --ros-args -p pixel_format:=mjpeg2rgb -p image_width:=640 -p image_height:=480 -p framerate:=15.0 &

# 2. Przejscie do workspace symulatora i przebudowanie ze zmiana na ogre1
PKG_XML=$(find /fossbot_sim -path "*/src/*" -name "package.xml" | xargs grep -l "fossbot_educational_description" | head -n 1)
WS_DIR=$(dirname $(dirname $(dirname "$PKG_XML")))
cd "$WS_DIR"

colcon build --symlink-install
source "$WS_DIR/install/setup.bash"

# 3. Automatyczne wcisniecie Play po starcie
(sleep 6 && gz service -s /world/default/control --reqtype gz.msgs.WorldControl --reptype gz.msgs.Boolean --timeout 2000 --req 'pause: false' 2>/dev/null) &

# 4. Uruchomienie symulatora
ros2 launch fossbot_educational_description single.launch.py world:=simple_shapes.sdf
