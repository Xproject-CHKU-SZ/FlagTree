# XPU 设备断言与访存修复

本分支实现 arch=3 的设备断言展开、SDNN 张量断言处理，以及掩码访存与相关指令 lowering 修复。断言不关闭、不使用空实现，编译失败继续作为失败返回。

设备断言要求匹配的 LLVM19/XTDK clang、目标运行库和本分支构建的原生 Triton XPU 绑定。不得用宿主 libc 的断言或其他 SDK 版本替代。补丁和 clang 身份纳入缓存资格。

本地可运行 `python -m pytest --confcutdir=third_party/xpu/python/test/unit/backends third_party/xpu/python/test/unit/backends/test_device_assert.py`，验证工具调用、错误拒绝与诊断语义。该测试模拟 SDK 进程，不证明设备执行。

同目录的 cf.assert、tensor assert、mulhi、布尔 DMA 和互补掩码测试需要本分支原生编译器；设备用例还要求真实 P800。合法与非法断言测试应使用独立进程和独立缓存，保存同步错误与输出，并在负例后检查设备健康。编译失败或超时不计为设备断言正确触发。
