# 源码构建说明 / Build from source

## iOS

当前 iOS 版本 **1.0.9（构建 21）**，与 `App/Info.plist` 一致。按本仓库 `main` 分支源码或 GitHub Actions 的构建产物复现，不混用其他版本的 Swift 文件和资源。 [源码](https://github.com/563617356/OpminiScreen) · [构建记录与 IPA 产物](https://github.com/563617356/OpminiScreen/actions)

需要 Xcode，最低部署目标为 iOS/iPadOS 16.0。源码保留中英文界面、浏览器接收页等上游实现，但当前只开放 DLNA 输出；第三方许可完整保留。

```sh
python3 Tools/generate_project.py
xcodebuild -project TDSCarKit.xcodeproj -scheme TDSCarKit \
  -configuration Release -sdk iphoneos CODE_SIGNING_ALLOWED=NO \
  -derivedDataPath build/source
```

用于自己的设备时，在 Xcode 设置自己的开发团队与 Bundle ID 并签名。生成脚本保留本地选择，也可用 `TDS_DEVELOPMENT_TEAM` 与 `TDS_BUNDLE_IDENTIFIER` 配置。源码的开发团队为空，不包含 Apple 签名材料。

源码不包含配件认证身份、私钥或证书。没有身份仍可编译，但实际本机 CarPlay 连接需要有效身份。可把自己的 `certificate.p7b`、`leaf.cer`、`private.x963` 放到 `App/BundledIdentity/` 后重新生成工程，或通过 `Documents/IdentityImport` 导入 Keychain。云编译产物在配置 `MFI_IDENTITY_B64` 后内置配件身份；这些凭据不包含在公开源码中，也不属于代码许可证的授权范围。不要提交或公开分享私钥。

English: use the `main` source revision and matching bundled resources. Run the commands above for an unsigned arm64 Release build, or configure your own team and bundle identifier for device signing. Accessory credentials and Apple signing material are excluded. The project can compile without credentials, but a working CarPlay session requires a valid accessory identity. Cloud builds inject the identity via the `MFI_IDENTITY_B64` Actions secret; credentials must not be committed to a public repository.

The combined distribution is AGPL-3.0-only. See `LICENSE`, `THIRD_PARTY_NOTICES.txt`, `LICENSES`, `ThirdParty`, `App/KCP-LICENSE.txt` and `App/ANTBMS-LICENSE.txt`.

Public unsigned builds of Opmini screen must specify PRODUCT_BUNDLE_IDENTIFIER=com.opminiscreen; App/Info.plist remains the sole version source.

## 云编译（GitHub Actions）

`.github/workflows/build-ios.yml` 会在 macOS 运行器上生成工程、构建未签名 arm64 Release 包，并把 IPA 上传为 Actions Artifact；推送 `v*` 标签时还会把同一个 IPA 附加到 Release。产物使用 bundle ID `com.opminiscreen`，不携带 Apple 签名材料。手动触发：在 GitHub 仓库 Actions 页面选择 **Build Opmini screen (DLNA, unsigned IPA)** 并点 Run workflow。

MFi 配件身份不会提交到公开仓库。若要让云编译产物内置身份，先在仓库 Actions Secrets 中设置 `MFI_IDENTITY_B64`：内容是把 `certificate.p7b`、`leaf.cer`、`private.x963` 三个文件打包为 tar.gz 后再做 base64（可用 `Tools/convert_diplay_identity.swift` 从 `certificate.p7b` + `identity.pk8` 生成三件套）。设置后工作流会在生成 Xcode 工程前把它们放入 `App/BundledIdentity/`，产物文件名带 `-mfi` 后缀；未设置时仍可正常编译，只是不包含内置身份，需要在 App 内从 Documents/IdentityImport 导入。

## Android

本仓库只维护 iOS 的 DLNA 版本。`android/` 目录是上游 CarWithin 遗留源码，不提供 Android 构建或适配支持。
