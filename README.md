# 小米平板 6 的 UniXNU 云端编译实验

在 GitHub Actions 的标准 macOS 运行器上为 pipa（SM8250-AC）编译驱动主机测试和 macOS 27.3 的 XNU 内核。实验阶段，无可刷镜像。

## 运行
在公开仓库的 Actions 页面选择 Pipa macOS kernel，手动运行 test 分支。默认使用标准 macos-26，勾选 Intel 时使用标准 macos-26-intel 交叉编译。单次上限 65 分钟。工作流不启用缓存、不上传二进制文件、不读取设备或个人凭据。运行日志公开。

## 验证
在临时源码中，align_patch.py 将设备的第 14 个补丁对齐到上游现有目录列表，保留 libexec，并让 ArmCpu 构建脚本匹配上游的 intid 变量。媒体测试单独链接 macOS IOKit，着色器缓存测试启用 Darwin 的函数声明。运行器复用预装的 LLVM 20。

独立的 Pipa CoreAudio 工作流使用标准 macos-26-intel 交叉编译 ARM64e 音频插件，验证签名和架构，并在主机上执行音频板级测试。上限 12 分钟。它与内核构建分别计结果。

查看驱动测试输出和内核步骤的文件类型、SHA-256。只有两者通过才算成功。工具链或外部依赖失败时查看第一个失败步骤。运行结束后临时文件随运行器一起销毁。

layout.py 使用 [pipa 设备仓库](https://github.com/DevEslam1/UniXNU-pipa-macos27) 的 256 GB 模拟布局，仅在临时源码副本修改两项地址。请勿将模拟值直接用于设备。构建基于 [UniXNU](https://github.com/UniXNU/UniXNU)，版本固定在工作流中。成功编译不代表已具备固件、APFS 系统卷、Data 初始化镜像或真机启动能力。
