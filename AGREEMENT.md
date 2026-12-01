# 插件开发者协议（Plugin Developer Agreement）

**北辰 Lodestar 插件市场 · 版本 v1.0 · 生效日期 2026-11-04 · 发布者 CooHub**

向本市场提交插件（包括通过 Issue 提交、或以任何方式请求上架），即表示你已阅读、理解并同意本协议。若你不同意，请勿提交。

## 一、授权

你授予发布者一项**非独占、可撤销、全球范围、免版税**的许可，仅为通过本市场（GitHub 仓库 `cooingwu/lodestar-market` 及其镜像）**存储、分发与展示**你的插件包及提交时提供的名称、描述、作者署名等元信息。本许可不转移你对该插件的任何知识产权。你可随时请求下架；下架后本许可对新用户终止（已下载副本不受影响）。

## 二、你的保证与承诺

1. **权利**：你拥有或已合法取得插件全部内容（代码、图标、素材、名称）的著作权与其他必要权利，不侵犯任何第三方权利（含商标权——插件名称不得冒充官方或使人误认与官方有关）。
2. **无害**：插件不含恶意代码、后门、混淆到不可审核的代码；不未经用户明确操作收集、上传个人信息；不破坏、降级或绕过本应用或操作系统的安全机制。
3. **权限如实**：`manifest.json` 的 `permissions` 如实声明；声明的每项权限在插件内有真实用途；不以任何方式调用未声明的能力。
4. **合规**：插件内容与行为不违反你所在司法辖区及中华人民共和国法律。
5. **定价与交易由你负责**：市场只做索引、审核与分发，不处理支付，也不是你与用户之间任何交易的一方。你的插件免费还是收费、以何种方式收费，由你自行决定；由此产生的收款、售后、退款、开票、纳税等事宜及全部责任由你承担，与发布者无关。**应用内不放支付元素**：无论免费还是收费，你都不得在应用内展示任何支付或购买元素——包括价格、购买或解锁按钮、支付链接、收款码图片；插件面板、插件描述与详情页都算在内。收费、打赏与售后请放到你自己的网页，通过主页链接到达。应用与市场自身不展示任何支付入口。

## 三、审核、下架与隔离

- 上架前经人工审核（清单见 [README.md](README.md)）；审核**不构成**对插件功能、安全性、合法性或兼容性的任何担保。
- **审核方式演进**：随插件规模增长，审核可能引入自动化与 AI 辅助工具。届时若使用第三方 AI 服务，仅以委托处理方式使用（书面约定处理目的与保护措施；提交内容与作者信息不用于训练第三方模型、不保留、不转委托），且上架、下架与封禁决定**不会仅由自动化方式作出**（人工复核终审）。审核方式的实质变更将更新本协议并随索引公告。
- 发布者有权（无需理由）拒绝上架、随时下架（移出 `plugins` 清单）或将确认违规的插件加入 `blocked` 封禁清单——已安装用户的应用会自动停用并隔离该插件（用户数据保留）。
- 下架与封禁的申诉、以及侵权投诉，统一经 cooingwu@foxmail.com。

## 四、责任

- 插件的行为、缺陷及其对用户造成的影响由**你**承担。因你的插件违反本协议或法律使发布者遭受索赔的，你负责抗辩并赔偿发布者的直接损失。
- 市场按「现状」提供，不承诺持续可用、不承诺为特定版本插件提供长期分发。

## 五、其他

- 本协议受中华人民共和国法律管辖。
- 发布者可更新本协议并随索引公布；更新后你继续提交即视为接受新版。
- 联系：cooingwu@foxmail.com。

---

# Plugin Developer Agreement (English)

**Lodestar Plugin Market · v1.0 · Effective 2026-11-04 · Publisher CooHub**

By submitting a plugin to this market you agree to this agreement. If you do not agree, do not submit.

## 1. License

You grant the publisher a non-exclusive, revocable, worldwide, royalty-free license to store, distribute, and display your plugin package and the metadata you submit (name, description, author attribution) through this market (the GitHub repository `cooingwu/lodestar-market` and its mirrors), for distribution purposes only. No intellectual property is transferred. You may request delisting at any time.

## 2. Your warranties

1. **Rights**: you own or are properly licensed for all content in the plugin (code, icons, assets, name) and do not infringe any third-party rights, including trademarks (names must not imply official status).
2. **Harmlessness**: no malware, backdoors, or code obfuscated beyond reviewability; no collection or upload of personal information without explicit user action; no undermining of the app's or the OS's security.
3. **Honest permissions**: `manifest.json` permissions are declared truthfully, each with a real purpose in the plugin.
4. **Lawful**: the plugin complies with the laws of your jurisdiction and of the People's Republic of China.
5. **Pricing and transactions are your responsibility**: the market only indexes, reviews, and distributes plugins. It does not process payments and is not a party to any transaction between you and users. Whether and how you charge for your plugin is your own decision; everything arising from it—collection, customer support, refunds, invoicing, taxation, and all related liability—is yours, not the publisher's. **No payment elements inside the app**: whether your plugin is free or paid, you must not display any payment or purchase element inside the app—prices, buy or unlock buttons, payment links, or payment QR codes; this covers the plugin's panels, its description, and its detail page. Put charging, donations, and after-sales service on your own website, reached through your homepage link. The app and the market themselves display no payment entry point.

## 3. Review, delisting, and blocking

Listing requires human review, which is **not** a warranty of any kind. **Evolution of review methods**: as submissions grow, review may introduce automated and AI-assisted tools. If a third-party AI service is engaged, it will be used solely as an entrusted processor (written agreement on purposes and safeguards; submission content and author information will not be used to train third-party models, retained, or sub-delegated), and listing, delisting, and blocking decisions are **never made solely by automated means** (human review has the final say). Material changes to review methods will be reflected in an updated agreement published with the index. The publisher may refuse, delist, or block (via the `blocked` list, which automatically disables and quarantines the plugin on user machines while preserving user data) any plugin at its discretion. Appeals and infringement notices: cooingwu@foxmail.com.

## 4. Liability

You are responsible for your plugin's behavior and defects, and will indemnify the publisher for direct losses arising from your breach of this agreement or of law. The market is provided "as is".

## 5. Miscellaneous

Governed by the laws of the People's Republic of China. The publisher may update this agreement; continued submissions after an update constitute acceptance. Contact: cooingwu@foxmail.com.
