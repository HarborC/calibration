# stereo_10frames 编译与测试报告

测试日期：2026-08-17  
环境：`worldwarp`（Python 3.12.12）  
Detector：NN-Detector  
执行设备：GPU（`CUDAExecutionProvider`）

## 结论

- `kalibrlib` 的 534 个构建目标全部编译并安装成功。
- 图像序列、ROS1 bag、ROS2 bag 三种输入均完成 NN 检测、Datawash 和原生 Kalibr 标定。
- 每次测试均读取 20 张图像，形成并选中 10 个双目共视组；cam0 和 cam1 各使用 10 帧。
- Kalibr 每次均使用 10/10 组图像，移除 0 个异常角点。
- sequence 与 ROS1 标定结果一致；ROS2 结果仅存在约 `1e-6` 量级的浮点差异。

## 输出目录

- `stereo_10frames_sequence/`：图像序列测试结果。
- `stereo_10frames_ros1/`：ROS1 bag 测试结果。
- `stereo_10frames_ros2/`：ROS2 bag 测试结果。
- `logs/`：环境安装、编译、模块导入和三次完整运行日志。

每个测试结果目录包含：

```text
stereo_10frames_<input>/
├── datawash/
│   ├── calibration_clean.bag
│   ├── selected_roles.csv
│   └── summary.json
├── kalibr/
│   ├── calibration.bag
│   ├── calibration-camchain.yaml
│   └── calibration-results-cam.txt
└── summary.json
```

## 代表性标定结果

图像序列结果：

- cam0 intrinsics：`[1.7339048165, 729.6988660, 730.4917494, 640.2785272, 353.8079656]`
- cam1 intrinsics：`[1.7704373722, 743.5315315, 744.0319749, 640.6238813, 354.8020415]`
- cam0 重投影误差标准差：`[1.128582, 1.119608] px`
- cam1 重投影误差标准差：`[0.431236, 0.683118] px`
- cam1 相对 cam0 平移：`[-0.01551015, 0.00030072, -0.01587567] m`

## 复现方式

```bash
eval "$(/data/cjg/micromamba/micromamba shell hook --shell bash --root-prefix /data/cjg/micromamba)"
micromamba activate worldwarp
export KALIBR_NO_REPORT=1

omnicalib run \
  --input examples/stereo_10frames/sequence \
  --rig configs/rig_stereo.yaml \
  --datawash configs/datawash.yaml \
  --target configs/target_aprilgrid_6x6.yaml \
  --output examples/test/stereo_10frames_sequence \
  --detector NN-Detector \
  --device gpu \
  --overwrite
```

## 环境说明

项目依赖要求 NumPy `<2`，因此本次将 `worldwarp` 中 NumPy 调整为 1.26.4。该环境原有的 `rerun-sdk`、`opencv-contrib-python 5` 和 `kokoro-onnx` 声明要求 NumPy 2，`pip check` 会报告这些与本项目无关的已有依赖冲突；本次标定链路的实际导入、GPU 推理和三种端到端测试均通过。
