# Opmini screen

**简体中文** · [English](README.en.md)

灵感来自 DiPlay、特斯拉通过软路由或随身 WiFi 实现车机浏览器导航，以及 CarWithin 开源。现在仅依靠 DLNA，后续支持可能借鉴 OpenXPlay。

Opmini screen 把 iPhone 上的本机 CarPlay 画面投到局域网里的浏览器接收页、DLNA/UPnP 接收端（Linux 车机、Macast、电视盒子等）或 AirPlay 设备（Apple TV、支持的电视/盒子等）。触控和声音留在 iPhone：画面走浏览器低延迟通道或 DLNA/HLS，声音走 iPhone 或蓝牙，避免缓冲拖慢导航语音。源码完整派生自 CarWithin，当前开放 **浏览器**、**DLNA** 和 **AirPlay** 输出；本机显示、无线 CarLife 和兼容仪表的代码保留在源码中，作为后续更新计划。

- 应用显示名：**Opmini screen**
- Bundle ID：`com.opminiscreen`
- 当前版本：1.0.9（未签名 arm64 IPA）

## 它能做什么

- 在同一 Wi-Fi 内通过 SSDP 扫描 `MediaRenderer`，也可手动填写 `http://主机地址:端口` 或完整的 AVTransport 控制地址。
- 把直播地址交给接收端拉取，画面上限 1080p / 30 FPS / H.264；接收端需要能访问 iPhone 的局域网地址，并支持 HLS/MP4 直播。
- 接收端落后时会因旧分片过期（404）重新拉取播放列表追新画面；播放列表窗口压缩到 3 片，关键帧请求间隔约 0.6 秒。实际延迟仍取决于接收端缓冲，通常约 2–3 秒。
- 声音由 iPhone 当前扬声器或蓝牙设备输出，触控在 iPhone 上完成，不经过 DLNA。
- 停止 CarPlay 时会向接收端发送 Stop；少数车机可能保留最后一帧。

## 下载与安装

- 在 [GitHub Actions](https://github.com/563617356/OpminiScreen/actions) 的最近一次成功构建中下载 Artifact，解包得到 `OpminiScreen-1.0.9-dlna-mfi-unsigned.ipa`（文件名带 `-mfi` 表示云编译时已注入配件身份）。后续推送 `v*` 标签时，工作流会把同一 IPA 和 `ios-update.json` 一起附加到 Releases，App 内的“检查更新”即从本仓库读取该清单。
- 用你自己的签名方式侧载安装，并按设备提示信任开发者或开启开发者模式。安装包为未签名 arm64，最低 iOS/iPadOS 16.0；iOS 15 不支持。
- 项目使用 iOS 私有接口，系统升级后可能需要重新验证；实际兼容性取决于设备、系统版本和签名方式。

## 快速开始

1. 让 iPhone 和接收端（车机或电脑）连到同一个 Wi-Fi，网络不需要互联网。
2. 在 App「设置 → 当前输出」选择「DLNA 车机」，点「扫描 DLNA 车机」并选取设备。扫描列表会包含局域网内所有 UPnP/DLNA 设备；MediaServer、手机、路由器等没有 AVTransport 服务的设备会标注「不支持投屏」。
3. 如果扫不到：Macast 不响应主动搜索，只会定时发送 NOTIFY 广播，App 会监听约 6 秒；也可以在「输出设置」里手动填主机地址。Macast 的实际端口是随机的，以它当前显示的地址为准（描述文件是小写 `/description.xml`，填主机地址时 App 会自动解析控制 URL）。
4. 点「启动本机 CarPlay」。接收端开始拉流后即可看到画面；用 iPhone 操作导航，声音从 iPhone 或蓝牙设备出来。
5. 用完在 iPhone 上停止 CarPlay。

## 延迟说明

DLNA/HLS 不是低延迟协议，画面延迟约 2–3 秒，主要来自接收端缓冲和关键帧间隔。本项目已经把播放列表窗口压到 3 片、关键帧请求缩短到约 0.6 秒，并让落后接收端在旧分片 404 后自动追新，但不同接收端差异很大。导航语音仍走 iPhone/蓝牙，毫秒级，不受画面缓冲影响。

## 后续更新计划

本机显示、无线 CarLife、兼容仪表暂时关闭，代码仍保留在源码中，后续按计划逐步开放；新的投屏能力可能借鉴 [OpenXPlay](https://github.com/OpenXPlay/OpenXPlay-Stream)。

## 来源与许可

源码完整派生自 [CarWithin](https://github.com/xmz28/CarWithin)，并保留其第三方声明与许可要求。合并分发按 AGPL-3.0-only 许可；原有 GPL-3.0-or-later 代码及第三方组件保留各自许可，详见 `LICENSE`、`THIRD_PARTY_NOTICES.txt`、`LICENSES`。CarLife 实现移植自 [OpenXPlay-Stream](https://github.com/OpenXPlay/OpenXPlay-Stream)（AGPL-3.0-only）；协议实现参考 [PlayPort](https://github.com/youcci/playport)、[DiPlay](https://github.com/shihabal3amri/DiPlay)、[xcertplay](https://github.com/shilapi/xcertplay)，并使用 MIT 许可的 [BigInt](https://github.com/attaswift/BigInt)。本项目与 Apple 无官方关联。

构建方法见 [SOURCE-BUILD.md](SOURCE-BUILD.md)。
