<p>
<a href="https://github.com/Mr-sanabi/FileHarbor">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/scan-dark.svg">
    <img src="assets/scan-light.svg" width="100%" alt="My GitHub repositories shown as a FileHarbor disk scan">
  </picture>
</a>
</p>

I'm Sanabi. I build tools that dig through messy data: disks, web pages, PDFs.

### FileHarbor 1.0

I used TreeSize whenever a disk filled up, then decided to build my own. FileHarbor reads the NTFS file table directly, so my C: drive with about 1.18 million files opens in roughly 10 seconds.

It started on December 8 as a Python app and moved to Rust and plain Win32 ten days later. An early Rust build needed 1.6 GB of RAM for that drive. I got it down to about 580 MB.

[Download for Windows](https://github.com/Mr-sanabi/FileHarbor/releases/latest) · [Demo, 40 s](https://github.com/Mr-sanabi/FileHarbor/blob/main/docs/demo.md) · [Source](https://github.com/Mr-sanabi/FileHarbor)

### Python tools

- [pdf-price-list-extractor](https://github.com/Mr-sanabi/pdf-price-list-extractor): product table from a PDF page to CSV or Excel
- [product-catalog-data-pipeline](https://github.com/Mr-sanabi/product-catalog-data-pipeline): two catalog sources into one schema, rejected records kept
- [prozorro-tender-monitor](https://github.com/Mr-sanabi/prozorro-tender-monitor): finds new Ukrainian public tenders by keyword and can email them
- [shopify-collection-exporter-lite](https://github.com/Mr-sanabi/shopify-collection-exporter-lite): Shopify collections to CSV, one row per variant
- [website-change-monitor-lite](https://github.com/Mr-sanabi/website-change-monitor-lite): reports which pages changed since the last run

### How I work

I build with AI agents, including Claude Code and Codex. What to build, how it should look and when it's done are my calls. Speed and memory get measured, and the [FileHarbor benchmarks](https://github.com/Mr-sanabi/FileHarbor#m55-scan-memory) include the memory target I missed.

[@sanabidev on X](https://x.com/sanabidev) · [sanabi.dev@proton.me](mailto:sanabi.dev@proton.me)

<sub>The table at the top is real. [A script](scripts/build_card.py) rescans my repositories every Monday.</sub>
