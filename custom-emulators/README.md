# Strata 云端定制模拟器构建流水线（GitHub Actions）

本目录是专为 **AYN Thor Max + Strata（叠界）** 准备的免本地环境云端编译流水线。无需在电脑上安装庞大的 Android NDK / CMake / Git 编译环境，上传到任意 GitHub 私有或公开仓库即可用 GitHub Actions 免费构建定制 APK。

## 包含的 3 条流水线

1. **`.github/workflows/build-azahar-strata.yml`**（3DS — `azahar-emu/azahar`）
   - 去除双屏启动时重复弹出两次的「按返回键打开菜单」Toast 提示；
   - 给 `EmulationActivity` 注入 `android:excludeFromRecents="true"`，多任务栏仅见 Strata；
   - 注入轻量 `ThorBridgePoller` 轮询 `http://127.0.0.1:47620/command` 实现跨屏一键呼出菜单。
2. **`.github/workflows/build-ppsspp-duo-strata.yml`**（PSP 双屏 — `mkaflowski/PPSSPP-Duo`）
   - 给 `PpssppActivity` 注入 `android:excludeFromRecents="true"`；
   - 注入 `ThorBridgeClient` 推送实时遥测数据至 Strata 下屏仪表盘 / VMU。
3. **`.github/workflows/build-watermelonds-strata.yml`**（NDS 双屏 — `SapphireRhodonite/WatermelonDS`）
   - 给 `EmulatorActivity` 注入 `android:excludeFromRecents="true"`。

## 3 分钟启用步骤

1. 在 GitHub 新建一个仓库（如 `strata-thor-emulators`）。
2. 将本目录 `custom-emulators/` 内的全部内容（注意保留 `.github/workflows/` 路径）上传或 push 到仓库根目录。
3. 打开仓库 **Actions** 页面，选中任意 workflow，点击 **Run workflow** 即可自动完成 `arm64-v8a` 编译并产出 APK 与 `manifest.json`（含 SHA-256 校验码）。
4. 下载产物覆盖安装到 Thor Max，或填入 Strata OTA 更新中心通过 `gh-proxy.org` 镜像一键更新。
