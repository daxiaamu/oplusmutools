# ROOT 管理器 APK 下载

由 [同步工作流](https://github.com/daxiaamu/oplusmutools/actions/workflows/sync-root-apks.yml) 自动维护。

每 6 小时检查一次，也可在 Actions 页面手动运行。只同步各官方仓库标记的最新正式 Release；排除 debug、Wear 和 spoofed 变体。
优先选择 arm64-v8a 专用 release APK；上游仅提供通用包时，检查 APK 内确实包含 arm64-v8a。
下载时验证上游提供的 SHA-256、文件大小及 APK 完整性。保留历史 APK，下面仅列出最新版本。

第三方加速服务的缓存和可用性可能不同，下载后可核对下方 SHA-256；超过 20 MB 的 APK 不提供 jsDelivr 链接。

| 项目 | 最新正式版本 | APK | 大小 |
| --- | --- | --- | --- |
| KernelSU | [v3.3.2](https://github.com/tiann/KernelSU/releases/tag/v3.3.2) | `KernelSU_v3.3.2_32767-release.apk` | 14.19 MiB |
| BakaSU | [v1.0.0](https://github.com/Baka-SU/BakaSU/releases/tag/v1.0.0) | `BakaSU_v1.0.0_35341-arm64-v8a-release.apk` | 10.64 MiB |
| APatch | [11307](https://github.com/bmax121/APatch/releases/tag/11307) | `APatch_11307_6ccd02f_HEAD-release-signed.apk` | 7.07 MiB |
| Magisk | [v31.1](https://github.com/topjohnwu/Magisk/releases/tag/v31.1) | `Magisk-v31.1.apk` | 10.18 MiB |
| SukiSU-Nova | [v3.0.0](https://github.com/SukiSU-Nova/SukiSU-Nova/releases/tag/v3.0.0) | `SukiSU_Nova_v3.0.0_35000-arm64-v8a-release.apk` | 11.46 MiB |
| KernelSU-Next | [v3.4.2](https://github.com/KernelSU-Next/KernelSU-Next/releases/tag/v3.4.2) | `KernelSU_Next_v3.4.2_33355-release.apk` | 15.91 MiB |

## KernelSU

- 官方发布：[v3.3.2](https://github.com/tiann/KernelSU/releases/tag/v3.3.2)
- 仓库文件：[`Server/kernelsu/KernelSU_v3.3.2_32767-release.apk`](../Server/kernelsu/KernelSU_v3.3.2_32767-release.apk)
- 架构：通用包，包含 arm64-v8a
- SHA-256：`6ec8cf9be90b88328e9298702b43be42c1d12f8843c34dddf8de6bee38115790`

| 下载线路 | 地址 |
| --- | --- |
| GitHub Raw | [下载](https://raw.githubusercontent.com/daxiaamu/oplusmutools/main/Server/kernelsu/KernelSU_v3.3.2_32767-release.apk) |
| gh-proxy | [下载](https://gh-proxy.com/https://raw.githubusercontent.com/daxiaamu/oplusmutools/main/Server/kernelsu/KernelSU_v3.3.2_32767-release.apk) |
| ghproxy.net | [下载](https://ghproxy.net/https://raw.githubusercontent.com/daxiaamu/oplusmutools/main/Server/kernelsu/KernelSU_v3.3.2_32767-release.apk) |
| jsDelivr | [下载](https://cdn.jsdelivr.net/gh/daxiaamu/oplusmutools@main/Server/kernelsu/KernelSU_v3.3.2_32767-release.apk) |

## BakaSU

- 官方发布：[v1.0.0](https://github.com/Baka-SU/BakaSU/releases/tag/v1.0.0)
- 仓库文件：[`Server/bakasu/BakaSU_v1.0.0_35341-arm64-v8a-release.apk`](../Server/bakasu/BakaSU_v1.0.0_35341-arm64-v8a-release.apk)
- 架构：arm64-v8a 专用包
- SHA-256：`5c6bcda2f965bdefbdbb80ed4e9ebe0999c8619985beef4aee1c37bc4932a8da`

| 下载线路 | 地址 |
| --- | --- |
| GitHub Raw | [下载](https://raw.githubusercontent.com/daxiaamu/oplusmutools/main/Server/bakasu/BakaSU_v1.0.0_35341-arm64-v8a-release.apk) |
| gh-proxy | [下载](https://gh-proxy.com/https://raw.githubusercontent.com/daxiaamu/oplusmutools/main/Server/bakasu/BakaSU_v1.0.0_35341-arm64-v8a-release.apk) |
| ghproxy.net | [下载](https://ghproxy.net/https://raw.githubusercontent.com/daxiaamu/oplusmutools/main/Server/bakasu/BakaSU_v1.0.0_35341-arm64-v8a-release.apk) |
| jsDelivr | [下载](https://cdn.jsdelivr.net/gh/daxiaamu/oplusmutools@main/Server/bakasu/BakaSU_v1.0.0_35341-arm64-v8a-release.apk) |

## APatch

- 官方发布：[11307](https://github.com/bmax121/APatch/releases/tag/11307)
- 仓库文件：[`Server/apatch/APatch_11307_6ccd02f_HEAD-release-signed.apk`](../Server/apatch/APatch_11307_6ccd02f_HEAD-release-signed.apk)
- 架构：arm64-v8a 专用包
- SHA-256：`ebe74d0c404d438bae4a3195708463ec70e9e4e54450b51a991cc9e735e57be5`

| 下载线路 | 地址 |
| --- | --- |
| GitHub Raw | [下载](https://raw.githubusercontent.com/daxiaamu/oplusmutools/main/Server/apatch/APatch_11307_6ccd02f_HEAD-release-signed.apk) |
| gh-proxy | [下载](https://gh-proxy.com/https://raw.githubusercontent.com/daxiaamu/oplusmutools/main/Server/apatch/APatch_11307_6ccd02f_HEAD-release-signed.apk) |
| ghproxy.net | [下载](https://ghproxy.net/https://raw.githubusercontent.com/daxiaamu/oplusmutools/main/Server/apatch/APatch_11307_6ccd02f_HEAD-release-signed.apk) |
| jsDelivr | [下载](https://cdn.jsdelivr.net/gh/daxiaamu/oplusmutools@main/Server/apatch/APatch_11307_6ccd02f_HEAD-release-signed.apk) |

## Magisk

- 官方发布：[v31.1](https://github.com/topjohnwu/Magisk/releases/tag/v31.1)
- 仓库文件：[`Server/magisk/Magisk-v31.1.apk`](../Server/magisk/Magisk-v31.1.apk)
- 架构：通用包，包含 arm64-v8a
- SHA-256：`89cefac0a318afa39fb3880c45c87b036c05bc1ebf02a7a715b7f8d7c26ac6e7`

| 下载线路 | 地址 |
| --- | --- |
| GitHub Raw | [下载](https://raw.githubusercontent.com/daxiaamu/oplusmutools/main/Server/magisk/Magisk-v31.1.apk) |
| gh-proxy | [下载](https://gh-proxy.com/https://raw.githubusercontent.com/daxiaamu/oplusmutools/main/Server/magisk/Magisk-v31.1.apk) |
| ghproxy.net | [下载](https://ghproxy.net/https://raw.githubusercontent.com/daxiaamu/oplusmutools/main/Server/magisk/Magisk-v31.1.apk) |
| jsDelivr | [下载](https://cdn.jsdelivr.net/gh/daxiaamu/oplusmutools@main/Server/magisk/Magisk-v31.1.apk) |

## SukiSU-Nova

- 官方发布：[v3.0.0](https://github.com/SukiSU-Nova/SukiSU-Nova/releases/tag/v3.0.0)
- 仓库文件：[`Server/sukisu-ultra/SukiSU_Nova_v3.0.0_35000-arm64-v8a-release.apk`](../Server/sukisu-ultra/SukiSU_Nova_v3.0.0_35000-arm64-v8a-release.apk)
- 架构：arm64-v8a 专用包
- SHA-256：`1202adb835a64d8b3df703da7884a2966f8728c131cffb29fb5f48d31d81ac85`

| 下载线路 | 地址 |
| --- | --- |
| GitHub Raw | [下载](https://raw.githubusercontent.com/daxiaamu/oplusmutools/main/Server/sukisu-ultra/SukiSU_Nova_v3.0.0_35000-arm64-v8a-release.apk) |
| gh-proxy | [下载](https://gh-proxy.com/https://raw.githubusercontent.com/daxiaamu/oplusmutools/main/Server/sukisu-ultra/SukiSU_Nova_v3.0.0_35000-arm64-v8a-release.apk) |
| ghproxy.net | [下载](https://ghproxy.net/https://raw.githubusercontent.com/daxiaamu/oplusmutools/main/Server/sukisu-ultra/SukiSU_Nova_v3.0.0_35000-arm64-v8a-release.apk) |
| jsDelivr | [下载](https://cdn.jsdelivr.net/gh/daxiaamu/oplusmutools@main/Server/sukisu-ultra/SukiSU_Nova_v3.0.0_35000-arm64-v8a-release.apk) |

## KernelSU-Next

- 官方发布：[v3.4.2](https://github.com/KernelSU-Next/KernelSU-Next/releases/tag/v3.4.2)
- 仓库文件：[`Server/kernelsunext/KernelSU_Next_v3.4.2_33355-release.apk`](../Server/kernelsunext/KernelSU_Next_v3.4.2_33355-release.apk)
- 架构：通用包，包含 arm64-v8a
- SHA-256：`774a5511f7034a4930e881114e202319cbdc34c5aaaa5c7c6b6d2902364e4c58`

| 下载线路 | 地址 |
| --- | --- |
| GitHub Raw | [下载](https://raw.githubusercontent.com/daxiaamu/oplusmutools/main/Server/kernelsunext/KernelSU_Next_v3.4.2_33355-release.apk) |
| gh-proxy | [下载](https://gh-proxy.com/https://raw.githubusercontent.com/daxiaamu/oplusmutools/main/Server/kernelsunext/KernelSU_Next_v3.4.2_33355-release.apk) |
| ghproxy.net | [下载](https://ghproxy.net/https://raw.githubusercontent.com/daxiaamu/oplusmutools/main/Server/kernelsunext/KernelSU_Next_v3.4.2_33355-release.apk) |
| jsDelivr | [下载](https://cdn.jsdelivr.net/gh/daxiaamu/oplusmutools@main/Server/kernelsunext/KernelSU_Next_v3.4.2_33355-release.apk) |

SukiSU-Nova（原 SukiSU Ultra）沿用 `Server/sukisu-ultra` 目录。
