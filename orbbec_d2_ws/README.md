# Orbbec D2 深度相机 · ROS 2 Humble

在 ROS 2 中发布 Orbbec Mx6000 TornadoD2 的毫米深度图和可选红外图。包名为 `orbbec_d2_camera`，提供 C++ 取流节点、Python 伪彩预览和话题自检工具。预览通过 ROS 话题获取画面，不重复打开相机，不保存图像。

实测环境为 Ubuntu 22.04 x86_64、ROS 2 Humble、USB 3.0 和深度接口 `2bc5:060d`。标准输出为 **640 × 400，约 30 Hz**。本项目只在 D2 上验证过，未测试 D2 Pro。

## 快速启动

在工作空间根目录执行。首次克隆请先完成下方的[安装与构建](#安装与构建)。

```bash
./start.sh
```

桌面环境默认打开深度预览，无图形会话时只发布话题。白框显示中心 21 × 21 像素中落在标称量程内的读数中位数。近处偏红，远处偏蓝，黑色表示无回波，灰色表示超出 300–1300 毫米的标称量程。按 **Q**、**Esc**、关闭窗口或在终端按 **Ctrl+C** 停止。

下列命令任选一条，同一时间只启动一个驱动。

```bash
# 无窗口，只发布深度
./start.sh preview:=false

# 同时发布深度和红外，显示深度预览
./start.sh enable_ir:=true preview:=true
```

## 安装与构建

### 1. 准备环境

安装 ROS 2 Humble 后，在工作空间根目录运行以下命令。使用系统 Python 3 和支持 C++17 的编译器。

```bash
source /opt/ros/humble/setup.bash
sudo apt install git build-essential cmake python3-colcon-common-extensions \
  python3-numpy python3-opencv libusb-1.0-0 libudev1 \
  ros-humble-ament-cmake ros-humble-rclcpp ros-humble-rclpy \
  ros-humble-rcl-interfaces ros-humble-sensor-msgs ros-humble-ros2launch
lsusb -d 2bc5:060d
```

### 2. 准备 D2 运行库

**Git 仓库不含厂商驱动及本地生成的运行库。** 已有兼容的 D2 x64 运行目录时，将其中的 `include/` 和 `lib/` 放到 `vendor/d2/` 下，确认 `vendor/d2/include/d2sdk.h` 和 `vendor/d2/lib/libd2sdk.so` 存在，然后跳到第 3 步。

首次构建请自行取得并解压 Orbbec 的 **OpenNI SDK ROS2 v1.0.2**。本项目验证的压缩包为 `OpenNI_SDK_ROS2_v1.0.2_20220809_b32e47_linux.tar.zip`，内层为 `.tar.gz`。使用其中 OpenNI **2.3.0.85** 的 x64 库和配套头文件。将下方 `ASTRA` 改为解压后的实际目录。

```bash
ASTRA=/path/to/ros2_astra_camera/astra_camera
ls "$ASTRA/include/openni2/OniCAPI.h" "$ASTRA/openni2_redist/x64/libOpenNI2.so"

git clone https://github.com/NorthQian/Orbbec-D2.git vendor/Orbbec-D2
git -C vendor/Orbbec-D2 checkout --detach af243bea7f2b192d14e82a110619eccf501d1179
git -C vendor/Orbbec-D2 apply "$PWD/tools/openni-x64.patch"
python3 vendor/Orbbec-D2/sdk/package.py --astra-x64 "$ASTRA" --output vendor/d2
cmake -S vendor/Orbbec-D2/sdk -B build/d2-sdk \
  -DD2_PACKAGE="$PWD/vendor/d2" -DCMAKE_BUILD_TYPE=Release
cmake --build build/d2-sdk --target d2sdk -j2
```

[源码补丁](tools/openni-x64.patch)为指定版本的适配器添加 x86_64 支持。打包器核验原库的 SHA-256，在独立副本中把枚举表的旧 PID `0300` 替换成 D2 的 `060d`。原始 SDK、系统库和相机固件均保持不变。输出目录必须尚未创建。若版本不匹配，请使用对应的原包。

### 3. 编译并运行

```bash
./build.sh
./start.sh
```

修改 ROS 包源码后重新执行 `./build.sh` 即可。安装后的节点自带独立的库搜索路径，无需加载其他相机工作空间。

## ROS 2 接口

所有图像均使用 `sensor_msgs/msg/Image` 和 SensorDataQoS。RViz 的 Reliability 请选择 **Best Effort**。

| 话题 | 编码 | 内容与启用条件 |
| --- | --- | --- |
| `/d2/depth/image_raw` | `16UC1` | 默认发布，小端毫米深度，0 为无效值 |
| `/d2/ir/image_raw` | `mono16` | 启用 `enable_ir:=true` 后发布红外强度 |
| `/d2/depth/image_color` | `bgr8` | 运行预览节点且有订阅者时发布无标注的深度伪彩图 |

使用 ROS 2 原生命令时，先在每个终端加载环境。直接调用 launch 默认关闭预览和红外。

```bash
source /opt/ros/humble/setup.bash
source install/local_setup.bash
ros2 launch orbbec_d2_camera d2.launch.py preview:=true enable_ir:=true
```

相机运行时，在工作空间根目录另开终端自检。默认检查 60 帧深度图的格式、接收帧率、非零比例和时间戳。已启用红外或预览时，可分别追加 `--ir` 或 `--color`。

```bash
source /opt/ros/humble/setup.bash
source install/local_setup.bash
ros2 run orbbec_d2_camera d2_check
```

仅运行驱动时，可在加载环境后用 `ros2 run orbbec_d2_camera d2_viewer` 单独打开预览。仅限本机通信时，在各终端启动节点前设置 `export ROS_LOCALHOST_ONLY=1`。

## 使用限制与排查

- 检测不到相机时，确认 `lsusb -d 2bc5:060d` 有输出，当前用户可读写对应的 USB 节点，并关闭其他占用设备的程序。拔插后重新启动节点。
- 出现 USB 线程优先级警告时，可运行 `d2_check` 检查实际接收帧率。画面全黑或全灰时，先将纸箱正对镜头放在约 50 厘米处测试。
- 原始图像保留超量程读数。非零值和量程内读数都可能包含误匹配。伪彩预览不含 RGB 画面。
- 时间戳取主机收到帧时的 ROS 时钟。未验证测距精度、彩深配准、深度与红外的几何对应或曝光同步，当前不发布 `CameraInfo`、TF 或点云。

## 来源与许可

ROS 包和适配代码采用 [MIT 许可](LICENSE)，保留 [Orbbec-D2 上游项目](https://github.com/NorthQian/Orbbec-D2/tree/af243bea7f2b192d14e82a110619eccf501d1179) 的版权声明。Orbbec 的 SDK、驱动及其副本遵循各自的原始许可。
