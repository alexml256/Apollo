# Install Apollo

Try the live browser editor in Chrome, Edge, or Firefox. It processes documents on your device and requires no account. [Try Apollo in your browser](https://alexml256.github.io/Apollo/)

Choose the download for your device. [Apollo v0.2.0 release](https://github.com/alexml256/Apollo/releases/tag/v0.2.0)

## Upgrading from an earlier release

1. Close the earlier release.
2. Documents saved in the earlier native format do not open in Apollo. Export them as Word (`.docx`) or plain text from the earlier release first.
3. Install Apollo or open `Apollo.html`. The library, settings, and recovery drafts carry over the first time Apollo starts.

The browser edition keeps its library in the browser profile. Open `Apollo.html` in the browser and profile you used before to carry it over. The hosted editor keeps its library when it moves to the new address.

## Windows

1. Download the [Windows installer](https://github.com/alexml256/Apollo/releases/download/v0.2.0/Apollo-0.2.0-windows-x64-setup.exe).
2. Run it, then open **Apollo** from Start.

The Windows x64 build is unsigned. For a portable copy, extract the ZIP and open `ApolloHome.exe`. [Portable ZIP](https://github.com/alexml256/Apollo/releases/download/v0.2.0/Apollo-0.2.0-windows-x64.zip)

## Linux

On Ubuntu 24.04 x86-64, download the DEB package. Open a terminal in your Downloads folder and run the command below. Then open **Apollo** from Applications. [Ubuntu package](https://github.com/alexml256/Apollo/releases/download/v0.2.0/Apollo-0.2.0-linux-amd64.deb)

~~~sh
sudo apt install ./Apollo-0.2.0-linux-amd64.deb
~~~

For the AppImage, enable execution in the file's Properties and open it. [AppImage download](https://github.com/alexml256/Apollo/releases/download/v0.2.0/Apollo-0.2.0-linux-x86_64.AppImage)

The Linux client needs Vulkan and an X11 or supported Wayland session. The AppImage targets systems compatible with Ubuntu 24.04's glibc.

## Offline browser

1. Extract the [web ZIP](https://github.com/alexml256/Apollo/releases/download/v0.2.0/Apollo-0.2.0-web.zip).
2. Open `Apollo.html` in Chrome, Edge, or Firefox.

Use the downloaded HTML when you want to start Apollo offline. Your browser profile holds drafts. Use **Save file** to keep a `.apollo` copy you can reopen on another device.

GitHub hosts the live page and logs visits for security. Document editing runs inside the browser. [GitHub Pages data collection](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages#data-collection)

## macOS

Desktop support for macOS and compatibility with Safari are planned.

Use the [release checksums](https://github.com/alexml256/Apollo/releases/download/v0.2.0/SHA256SUMS.txt) to verify a download. [Release SBOM](https://github.com/alexml256/Apollo/releases/download/v0.2.0/SBOM.cdx.json) · [User guide](user-guide.md)
