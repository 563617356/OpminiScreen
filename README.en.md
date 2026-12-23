# Opmini screen

**English** · [简体中文](README.md)

Inspired by DiPlay, Tesla head-unit browser navigation over a soft router or portable Wi-Fi, and the open-source CarWithin project. Opmini screen supports browser receiver, DLNA and AirPlay; future support may draw on OpenXPlay.

Opmini screen sends the picture of a local CarPlay session on iPhone to a browser receiver page, a DLNA/UPnP receiver on the same LAN — a Linux head unit, Macast, a TV box, and so on — or to an AirPlay device such as an Apple TV or a supported TV/box. Touch input and audio stay on the iPhone: only video goes through the streaming protocol, so navigation voice is never delayed by buffering. The source is derived in full from CarWithin; **browser**, **DLNA** and **AirPlay** outputs are enabled today. Same-device display, wireless CarLife and compatible dashboard implementations remain in the source tree as follow-up plans.

- Display name: **Opmini screen**
- Bundle ID: `com.opminiscreen`
- Current version: 1.0.9 (unsigned arm64 IPA)

## What it does

- Discovers `MediaRenderer` devices on the same Wi-Fi via SSDP, or accepts a manual `http://host:port` address / full AVTransport control URL.
- Hands a live-stream URL to the receiver; video is capped at 1080p / 30 FPS / H.264. The receiver must be able to reach the iPhone over the LAN and support HLS/MP4 live playback.
- When the receiver falls behind, expired segments return 404 and it re-fetches the playlist to catch up. The playlist window is kept to 3 segments and keyframe requests are about 0.6 s apart. Real latency depends on the receiver buffer and is typically around 2–3 seconds.
- Audio uses the iPhone's current speaker or Bluetooth device and touch stays on the iPhone; neither goes through DLNA.
- Sends Stop to the receiver when CarPlay ends, although some head units keep the last frame.

## Download and install

- Download the artifact from the latest successful [GitHub Actions](https://github.com/563617356/OpminiScreen/actions) run and unzip `OpminiScreen-1.0.9-dlna-mfi-unsigned.ipa` (the `-mfi` suffix means the accessory identity was injected during the cloud build). Future `v*` tags will attach the same IPA and `ios-update.json` to Releases; the in-app update checker reads that manifest from this repository.
- Sideload and sign it with your own setup, then trust the developer or enable Developer Mode as prompted. The build is unsigned arm64, requires iOS/iPadOS 16.0 or newer; iOS 15 is not supported.
- The project uses private iOS interfaces, so OS updates may require re-validation. Actual compatibility depends on the device, OS version, and signing setup.

## Quick start

1. Connect the iPhone and the receiver to the same Wi-Fi. No internet access is required.
2. In Settings → Current output, choose DLNA, tap Scan, and pick a device. The list contains every UPnP/DLNA device on the LAN; devices without AVTransport (MediaServer, phones, routers) are marked as unsupported for projection.
3. If nothing is found: Macast does not answer M-SEARCH, it only sends periodic NOTIFY advertisements — the app listens for about 6 seconds. You can also enter the host address manually under Output settings. Macast uses a random TCP port, so use the address it currently shows; the description path is lowercase `/description.xml`, and a bare host address is resolved automatically.
4. Tap Start local CarPlay. Once the receiver starts pulling the stream, the picture appears. Navigate on the iPhone; audio comes from the iPhone or a Bluetooth device.
5. Stop CarPlay on the iPhone when finished.

## Latency

DLNA/HLS is not a low-latency protocol. Expect roughly 2–3 seconds of video delay, mostly from receiver buffering and keyframe spacing. This build narrows the playlist to 3 segments, shortens keyframe requests to about 0.6 s, and makes lagging receivers catch up after a 404 on an expired segment; results still vary a lot between receivers. Navigation voice stays on the iPhone/Bluetooth at millisecond latency and is unaffected by video buffering.

## Planned updates

Same-device display, wireless CarLife and compatible dashboards are turned off for now, with their code retained in the source tree for later releases. New projection capabilities may draw on [OpenXPlay](https://github.com/OpenXPlay/OpenXPlay-Stream).

## Origin and license

Derived in full from [CarWithin](https://github.com/xmz28/CarWithin), with its third-party notices and license requirements preserved. The combined distribution is AGPL-3.0-only; underlying GPL-3.0-or-later code and third-party components keep their own licenses — see `LICENSE`, `THIRD_PARTY_NOTICES.txt` and `LICENSES`. The CarLife implementation is adapted from [OpenXPlay-Stream](https://github.com/OpenXPlay/OpenXPlay-Stream) (AGPL-3.0-only). Protocol work draws on [PlayPort](https://github.com/youcci/playport), [DiPlay](https://github.com/shihabal3amri/DiPlay), and [xcertplay](https://github.com/shilapi/xcertplay), with the MIT-licensed [BigInt](https://github.com/attaswift/BigInt) library. This project has no official affiliation with Apple.

Build instructions: [SOURCE-BUILD.md](SOURCE-BUILD.md).
