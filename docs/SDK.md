# Lodestar 插件开发指南（SDK v0）

> 一名开发者仅凭本文档应能独立做出可用插件（M2 验收标准）。

## 插件是什么

一个**目录**，内含至少两个文件：

```
my-plugin/
├── manifest.json   # 清单（必需）
└── index.html      # 插件 UI（必需）
```

把目录放进 `%LOCALAPPDATA%\Lodestar\plugins\` 即完成安装——**无需重启**，画布
空白处右键菜单立刻出现"新建<你的插件名>"。（开发期直接把目录放进去，改文件保存即热加载。）

## manifest.json

```json
{
  "id": "my-plugin",
  "name": "我的插件",
  "version": "0.1.0",
  "author": "you",
  "description": "支持 Markdown 的多行描述",
  "permissions": ["notify", "saveImage"],
  "panelStyle": "default"
}
```

### 描述支持 Markdown（市场详情展示）

`description` 支持 Markdown（上限 2000 字符），应用内「插件详情」按白名单渲染：

- **粗体**、*斜体*、`行内代码`、代码块、引用、无序/有序列表、分隔线、`#` 标题
- 链接：`[文字](https://…)`（新窗打开；仅 http(s)）
- 图片：`![说明](https://…/shot.png)`——截图、示意图都走图片语法
  （外链图床自备；图可被替换，请用稳定图床，换图风险自担；收款码不要放在这里，见下文）
- **视频**：单独一行的媒体 URL 自动内嵌播放器——
  `https://…/demo.mp4`（支持 .mp4/.webm/.ogg/.mov）
- 裸 URL 自动转为链接；HTML 原文会被剥除（只认 Markdown 语法，防注入）

收费与打赏：插件是否收费、如何收费由你自行决定并负责——收款、售后、退款、纳税都是你和
用户之间的事，市场不处理支付（见《插件开发者协议》二.5）。**但应用内不放支付元素**：价格、
购买或解锁按钮、支付链接、收款码图片都不要出现在插件面板和描述里（描述会显示在市场的
详情页）。收费和打赏放到你自己的网页，描述里只放主页链接。

### 面板形态（panelStyle）

- `"default"`（缺省）：标题栏 + 背景 + 圆角 + 阴影 + 八向边缘缩放。
- `"bare"`：**无标题栏、无背景、无边框**——卡通形象 / 自由形态插件。
  bare 面板拖动需在插件内声明把手：`desk.setDraggable(document.getElementById('pet'))`，
  被声明元素上的拖拽 = 移动整个面板（音乐播放器把封面当把手、桌宠把本体当把手）。
  缩放仍可用边缘命中区（悬停出现缩放光标）。

### 面板右键菜单（contextMenu）

面板右键菜单 = **插件自定义项**（`desk.panel.setMenu`，在前）+ **系统通用项**（折叠 /
固定屏幕 / 关闭，在后）。bare 面板没有标题栏按钮，右键菜单同时是用户关闭面板的兜底
入口——所以缺省开启。

- `"contextMenu": false`：完全关闭系统右键菜单（脚本运行前即生效，无竞态）。**bare
  面板慎用**：关掉后用户将没有任何关闭/折叠面板的入口，请务必自行提供（并保证
  `desk.setDraggable` 把手可用，否则面板也移不走）。
- 运行时开关：`desk.panel.setContextMenu(false / true)`。
- 插件想在**局部**自管右键（如文本编辑区自己的菜单）：不用关闭整个面板菜单，在目标
  元素上 `stopPropagation()` 即可跳过 SDK 拦截。
- **取消菜单的点击会被系统吞掉**（与原生菜单一致）：菜单开着时，插件内容区 / 画布 /
  按钮上的下一次点击只用于收起菜单，不会传给插件（涂鸦不画点、文本不放光标），Esc
  同理。

### 光标（cursor）

- `"theme"`（缺省）：面板加载时自动获得品牌光标样式表——箭头 / 文本 I / 绘图十字 /
  按钮手型 / 拖动抓手随夜空·天光主题自动换装。你的页面与画布不同源，样式表由**页内的
  desk.js** 写入：宿主经 `desk.cursor` 消息发来整张表，desk.js 放进 `<style id="lsb-cursor">`，
  此后随 `{t:'theme'}` 广播改写 `html[data-desk-theme]` 换配色。**需要 desk.js v0.10.3 或
  更新**——旧版不认这条消息，面板里只有浏览器默认光标（功能不受影响）。插件自身 CSS 里
  可直接用变量（建议带系统回退，脱离宿主运行时不失效）：`var(--pc, default)` 箭头、
  `var(--pct, text)` 文本、`var(--pcx, crosshair)` 十字、`var(--pch, pointer)` 手型、
  `var(--pcg, grab)` 抓手。
- `"custom"`：不注入，插件 CSS `cursor` 全权自理——适合自带光标图案的插件
  （游戏准星、绘图笔尖…）。

```json
{ "cursor": "custom" }
```

### 挂载策略（mount）——重插件的离屏卸载

- `"eager"`（缺省）：面板实例在每个显示表面常驻（离屏仅 `display:none` 挂起，见下文）。
- `"lazy"`：面板完全离开某表面的**预挂带**（视口各边外扩 50% ≈ 1.5× 视口）超过 3 分钟
  后，该表面上的 iframe 实例被**卸载**——隐藏实例的 JS 计时器 / 网络 / 内存全部归零
  （`display:none` 只停合成与 rAF，停不了 JS，重插件需要本字段）。视口平移回预挂带
  自动重挂（冷启动几百 ms，带内预挂通常盖住）；瞬移（Home/罗盘/FIT）进区域会看到加载
  spinner——与原生窗口加载语义一致。

```json
{ "mount": "lazy" }
```

### 内容直播快照（liveSnapshot）——离屏丢增量、回屏补全量

- `"liveSnapshot": true`：声明本插件实现了 `desk.live.snapshot`（全量态重发，见
  desk.live 一节）。声明后宿主才敢对**离屏表面**丢弃 `desk.live` 增量省资源；面板
  重新进入某表面视野时宿主自动请求快照补齐。未声明 = 增量无条件全转（零丢失，现状）。
  **契约**：接收端必须把快照消息实现为"整体替换"语义（幂等，重复到达无害）——参考
  notes 插件（直播消息即全文，天然满足）。

```json
{ "liveSnapshot": true }
```

### 内容撤销参与（undoable）——kv 写入进画布撤销栈

- `"undoable": true`：本插件的存储写入（`desk.storage` 实例键 + 全局键）参与画布
  Ctrl+Z 撤销：宿主为每次写入记账旧值（打字连击 3s 内合并为一步），撤销时恢复旧值
  并广播 `plugin.kv.sync`——**插件应订阅该消息刷新界面**（`desk.on('plugin.kv.sync',
  m => ...)`，m.k/m.v 同 storage 语义；不订阅的插件撤销后界面会在重载时才追上）。
- 只给"内容即用户作品"的插件开（notes 已开）；自带撤销栈（scribble）或把 kv 当缓存
  大量机械写入（gallery）的插件勿开——记账会污染撤销栈。

```json
{ "undoable": true }
```

### 折叠形态（collapseStyle）——bare 面板自定义折叠样式

bare 面板折叠时没有标题栏可保留，两种形态任选：

- `"chip"`（缺省）：系统折叠胶囊——`▸ 插件名` 小胶囊（跟随主题），点击展开。插件零代码。
- `"content"`：**插件自绘折叠样式**——折叠时 iframe 不隐藏，缩到 `collapsedW × collapsedH`
  （缺省 200×48，世界像素）保持可见；插件监听状态自绘迷你形态，调
  `desk.panel.setCollapsed(false)` 展开（时钟折叠成表盘、桌宠折叠成睡觉姿势…）。

```json
{
  "id": "pet",
  "name": "桌宠",
  "panelStyle": "bare",
  "collapseStyle": "content",
  "collapsedW": 120,
  "collapsedH": 80
}
```

```js
desk.on('panel.state', m => {
  document.body.classList.toggle('mini', m.collapsed);   // 折叠时换迷你渲染
  if (!m.collapsed) return;
  // 迷你态里的展开出口（也可只靠系统右键菜单的"展开"项）
  petEl.onclick = () => desk.panel.setCollapsed(false);
});
```

`panel.state` 事件在面板 load 时与每次折叠/固定变化时送达（`m.collapsed / m.pinned /
m.w / m.h`，w/h 为当前视觉尺寸）；迟注册的监听器会自动补发最近一次。

### 主题（themes）——向「设置 · 外观」注入第三方主题

manifest 声明 `themes` 数组即可注册新主题，用户在设置-外观的下拉里选择。**纯主题包无需
index.html**（不会出现在右键「新建」菜单）。每个主题三条通道，均缺省回退内置「默认」主题：

- `canvas`：画布 2D 绘制 token（分组容器、选中框、框选、网格、回退底色…），与默认值合并，
  只写要改的键。字段见官方示例 `plugins/themes/manifest.json`。
- `css`：画布页 DOM 层 CSS 变量覆盖表（右键菜单、空间罗盘、面板、水印…），激活时注入、
  切走时移除。可用变量名见画布页 `index.html` 的 `:root` 与 `body.theme-press` 块。
- `settings`：设置窗口 CSS 变量覆盖表（侧栏、卡片、开关、快捷键表…），机制同上。
  可用变量名见 `settings.html` 的 `:root` 块。

主题 id 全局命名空间为 `插件id/主题id`（如 `themes/celadon`），`desk.appearance.get()` 的
`theme` 字段即此 id——插件面板可据此适配当前主题。声明示例：

```json
{
  "id": "themes",
  "name": "主题示例包",
  "themes": [
    {
      "id": "celadon",
      "name": "青瓷",
      "canvas": { "bg": ["#0e1a17", "#16302a"], "selStroke": "rgba(120,230,190,0.9)" },
      "css": { "--menu-chk": "#7fe0bd", "--panel-bg": "#f2faf6" }
    }
  ]
}
```

### 音频

插件目录里的音频文件（mp3/ogg/wav…）**直接用浏览器原生能力播放**，无需 SDK API：

```js
const audio = new Audio('bgm.mp3');
audio.loop = true;
audio.play();
```

（WebView2 桌面环境允许自动播放。）将来需要"面板删除后继续播放"的后台音频再扩展
宿主侧 API。

### 权限（v0）

- `storage`（desk.storage.get/set）是基础能力，**无需声明**。
- 其余能力都需要声明，否则调用被宿主拦截：
  `notify` `saveImage` `net`（互联网） `clipboard`（剪贴板读写） `system`（电量/内存）
  `icons`（图标列表/移动/换图） `files`（在画布创建文件） `media`（本地媒体选择/枚举/拖入）
  `wallpaper`（换壁纸） `canvas`（画布绘画）
- **声明了 `permissions` 字段的插件首次被发现时会弹安装确认框**（用户允许后记住决定）；
  未声明的传统插件静默信任（官方内置插件即此类）。

### 网络请求（desk.fetch）

```js
const r = await desk.fetch('https://api.example.com/data.json');
if (r.ok) { const data = JSON.parse(r.body); }
```

宿主代理请求（绕浏览器 CORS）；限制：仅 http/https、禁内网地址、10s 超时、5MB 上限。

### 画布涂层（desk.canvas）

```js
desk.canvas.clear();
desk.canvas.draw([
  { op: 'path', pts: [[0,0],[100,50],[200,0]], stroke: '#ff5555', w: 3 },
  { op: 'text', x: 10, y: 80, text: '标注', size: 18, fill: '#fff' },
  { op: 'image', dataUrl: imgDataURL, x: 0, y: 100, w: 60, h: 60 },
]);
```

世界坐标（随画布缩放）；指令追加式，画布不持久化（插件自己用 storage 存，载入时重发）。

### 面板控制（desk.panel）

```js
desk.panel.setMenu([                       // 自定义面板右键菜单项（全量替换；[] 清空）
  { label: '刷新', accel: 'Ctrl+R', action: () => refresh() },
  { label: '清空记录', danger: true, action: () => clearAll() },
  { sep: true },
  { label: '导出…', sub: [                 // 子菜单（一层）
    { label: '导出 PNG', action: () => exportPng() },
    { label: '导出 JSON', action: () => exportJson() },
  ] },
]);
desk.panel.setContextMenu(false);          // 运行时关闭系统右键菜单（静态用 manifest）
desk.panel.setCollapsed(true);             // 折叠/展开本面板
desk.on('panel.state', m => { /* m.collapsed / m.pinned / m.w / m.h */ });
```

### 系统字体（desk.fonts，v0.5）

```js
desk.fonts.list();                         // 异步枚举本机已安装字体族（无需权限）
desk.on('plugin.fonts', m => {             // 应答：m.fonts: string[]（本地化族名，宿主已排序）
  buildFontMenu(m.fonts);
});
```

只读系统信息（等价于设置页里能看到的字体列表），不做权限门控；宿主进程内缓存，
重复调用零开销。典型用法：字体选择子菜单（长清单可滚——菜单容器已支持 max-height 滚动）。

### 本地媒体（desk.media，v0.7）

选择/枚举本地图片与视频，**引用原路径展示、不复制文件**。条目统一形态：

```js
{ path, name, kind: 'img'|'video', size, mtime, url }
```

`url` 是宿主为该面板映射的虚拟域地址（如 `https://idk-p1a2b3c4d-1f2e3d4c/one.jpg`），
`<img src>` / `<video src>` 直接引用——沙箱 iframe 的媒体子资源加载不受同源限制，
且虚拟域支持 Range 请求（大视频流式播放）。同一授权跨重启 url 稳定，可存进 kv。

```js
desk.media.pick({ folder: true })          // 选文件夹（宿主原生对话框），返回其媒体清单
  .then(r => { /* r.files: 条目[]，r.folder: {path}，r.truncated */ })
  .catch(e => { /* 'cancel' | 'perm' | 'timeout' */ });

desk.media.pick({ multiple: true })        // 多选文件（同上，r.folder 为 null）

desk.media.list('D:\\Photos')              // 重新枚举已授权文件夹（快照刷新）
  .then(r => { /* r.files, r.truncated */ })
  .catch(e => { /* 'scope'：该文件夹未授权给本面板 */ });

desk.media.onDrop(files => {               // OS 拖入面板的文件（需 manifest acceptDrop）
  files.forEach(f => addImage(f.url));
});

desk.media.onChanged(folder => {           // 实时跟随：授权文件夹内容变化（宿主 watcher 去抖 ~1s）
  return desk.media.list(folder)           //   增删/改名/编辑稳定后触发；文件夹被删也触发一次
    .then(r => applySnapshot(r.files));
});
```

**授权即范围**（安全模型）：插件拿不到任意路径——只有用户亲自 pick（原生对话框）或
亲手拖入面板的文件，其**所在文件夹**才进入该面板实例的宿主侧白名单
（`plugin_media_scope` 表，插件不可写），虚拟域只映射白名单文件夹；`desk.media.list`
凭空给路径只会得到 `scope` 错误。v0 授权粒度=文件夹（单文件 pick/拖入授权其父目录）。

**接收 OS 拖入**（manifest 静态声明，需重启实例生效）：

```json
{ "acceptDrop": ["image/*", "video/*"] }
```

声明后，文件拖到本插件面板上的落点不再落成画布图标，而是引用原路径经
`plugin.drop` 路由进面板；未声明的插件保持既有拖入语义（复制进工作区落图标）。
支持 `image/*` / `video/*` / `*.ext` 三种模式（≤8 条）。

媒体扩展名范围（v0）：图片 jpg/jpeg/png/gif/webp/bmp/svg/avif/ico；视频
mp4/m4v/webm/mov（Chromium `<video>` 实际可播容器；HEIC/HEVC 依赖系统编解码扩展，
mkv/avi 不入册）。单文件夹枚举上限 5000 条（截断置 `truncated: true`）。

菜单项字段：`label`（必填）、`accel`（右侧快捷键读数，纯展示）、`danger`（红色危险态）、
`disabled`（禁用保位）、`check`（✓ 前缀）、`sub`（子菜单）、`action`（点击回调，在插件内
执行）。系统通用项（折叠 / 固定屏幕 / 关闭）始终追加在自定义项之后，插件不可移除——
那是用户管理面板的保底入口。

### 图标 / 文件 / 剪贴板 / 系统 / 壁纸

```js
desk.icons.list();                        // → desk.on('icons.list', m => m.icons)
desk.icons.move(path, x, y);
desk.icons.override(path, dataUrl);       // 只换显示图，不动真实文件
desk.files.write('笔记.txt', '内容', x, y);        // 画布上创建真实文件
desk.files.write('图.png', dataUrl, x, y);        // dataUrl 自动转二进制
desk.clipboard.set('文本');
desk.clipboard.get();                     // → desk.on('clipboard.result', m => m.text)
desk.system.info();                       // → desk.on('system.info', m => m.info)
desk.wallpaper.set(dataUrl);              // 立即生效（fixed/zoom 模式均跟随）
```

## 运行环境（安全模型）

- 你的 `index.html` 运行在画布页内的**沙箱 iframe**里，且与画布**不同源**：插件页独占源
  `https://plugins`（画布页在 `https://applocal`）。**碰不到画布 DOM、碰不到宿主桥**——
  `top.chrome.webview`、`parent.document` 之类一律 `SecurityError`；本质就是个普通网页。
- 沙箱放行脚本、同源（保住插件自己的源与存储）、表单、模态框；**不放行**顶层导航、
  弹窗（`window.open` / `target="_blank"`）与下载（保存图片请用 `desk.saveImage`）。
  剪贴板读写与全屏保留（需要时仍受浏览器的权限提示约束）。
- 与宿主的唯一通道是 `postMessage`（SDK 已封装），每条能力按 manifest `permissions` 校验；
  直接往画布窗口发 `plugin.*` 以外的消息不会被执行。
- 所有插件共用 `https://plugins` 这一个源：`localStorage` 可用，但与其它插件共享源级存储，
  持久数据请用 `desk.storage`（按面板实例隔离）。
- 一个插件可以在画布上放多个面板实例，每个实例有独立的持久化命名空间。
- URL 参数 `?instance=<面板id>` 标识当前面板实例。

## SDK（desk.js）

把 [sdk/desk.js](../sdk/desk.js) 复制进你的插件目录，页面里 `<script src="desk.js"></script>`。
TypeScript 类型定义：`sdk/desk.d.ts`。

```js
desk.version            // '0.9.0'
desk.instance           // 当前面板实例 id

desk.storage.get('key')            // 异步读；结果经事件送达
desk.storage.set('key', 'value')   // 写（string；对象请 JSON.stringify）

desk.storage.global.get('key')     // 插件级全局命名空间读（v0.9，见下节）
desk.storage.global.set('key', v)  // 写；成功即向本插件全部面板实例广播
desk.storage.global.del('key')     // 删；广播 v=null

desk.on('plugin.kv', m => {        // 订阅宿主事件
  // m.k = 键名, m.v = string | null（实例命名空间应答）
})
desk.on('plugin.gkv', m => {       // 全局命名空间应答（结构同上）
  // m.k 含相册键时形如 'a:<相册id>:items'
})
desk.on('plugin.kv.sync', m => {   // 跨面板同步广播（实例键与 g: 前缀全局键共用此事件）
  // m.k = 键名；全局键冠 'g:' 前缀；m.v = string | null
})
```

典型读写模式：

```js
// 读
desk.storage.get('text');
desk.on('plugin.kv', m => { if (m.k === 'text' && m.v) input.value = m.v; });

// 写（去抖）
let timer;
input.addEventListener('input', () => {
  clearTimeout(timer);
  timer = setTimeout(() => desk.storage.set('text', input.value), 400);
});
```

**存储配额**：每插件 5MB（k+v 字符总量，跨其全部面板实例 **+ 全局命名空间** 合计）。
超限写入被宿主拒绝（数据不落库，console 出 `[desk] 插件存储已满` 警告，宿主日志同时
留痕）——大对象请压缩或改用 `desk.saveImage` / `desk.files.write` 落成文件。

### 插件级全局命名空间（desk.storage.global，v0.9）

同插件的**全部面板实例共享**的持久化命名空间（相册插件的多相册数据基座）：

- 实例命名空间（`desk.storage.get/set`）按面板隔离——面板关闭即闲置；
  全局命名空间的生命周期跟插件走，与面板无关。
- **写入/删除即广播**：宿主向本插件全部活跃面板发 `plugin.kv.sync`（键冠 `g:`
  前缀）。各面板比对采用（与本地一致=自家回声，跳过），实现"一处写处处收敛"。
  两个实例同时写同键=后写胜出（最终一致）。
- 全局键对**其他插件不可见**（按插件隔离），storage 基础能力范畴，无需权限声明。
- 典型用法（相册）：注册表键 `albums` + 内容键 `a:<相册id>:items/folders/view/fx`；
  面板实例 kv 只存 `albumId` 绑定指针——多面板绑同一相册即同显同一份数据，
  翻页/放映进度（view）也随相册广播（两屏直播放映锁步）。

### 屏幕与多屏分发（desk.screens / desk.panel.toScreen，v0.9）

```js
desk.screens().then(list => {       // [{mon, primary, w, h}]（只读系统信息，免权限）
  // mon = 屏幕序号（传给 toScreen）
})
desk.panel.toScreen(1)              // 在屏幕 1 视口中心新建一块本插件面板：
                                    //   宿主复制本面板实例 kv（绑定指针随行）——
                                    //   配合 storage.global 即「多屏分显同一实体」
```

新面板不自动固定屏幕（跟随画布缩放语义）。仅在真面板（页面内 iframe 环境）可用。

### 工作区分发（desk.spaces / desk.panel.toSpace，v0.9.1）

```js
desk.spaces().then(list => {        // [{id, name, current}]（current=本面板所在工作区）
  // id 传给 toSpace；过滤 current 后列「发送到工作区 ▾」
})
desk.panel.toSpace(2)               // 在工作区 2 新建一块本插件面板（视口中心）：
                                    //   绑定指针随行——跨工作区同显同一实体
                                    //   （storage.global 本就跨工作区共享）
```

落位三级回退：正在显示该工作区的屏幕视口 → 该 (屏, 工作区) 的存档视口 → 默认视口。
仅真面板可用；本面板未绑定全局数据（无相册类指针）时宿主拒绝。

### 双屏内容直播（desk.live，需渲染级别=实时）

同一工作区显示在多台显示器时，把本面板内容增量实时发到其他屏的**同 id 面板**（宿主
排除源屏转发，无回声）。不落库——持久化仍走 `desk.storage.set`。

```js
desk.live.send('ch', data)          // 发增量（任意可结构化克隆的值）
desk.live.on('ch', d => { ... })    // 收其他屏发来的增量
desk.live.snapshot('ch', () => 全量) // 注册快照（配合 manifest "liveSnapshot": true）
```

**离屏门控**（2026-10-22）：声明了 `liveSnapshot` 且注册了 snapshot 的插件，面板在某
表面视野外时其增量**不再转发**到该表面（省资源）；面板重新进入视野（或懒挂载完成）时
宿主发 `plugin.live.resync`，SDK 自动调 snapshot 生成全量按常规直播重发。接收端把快照
消息按"整体替换"处理即可（notes 插件是参考实现：直播即全文，天然幂等）。

**快照就绪契约（必读）**：快照在插件自身状态加载完成前（如 kv 回执未到）必须返回
`undefined`——SDK 会跳过发送。否则重挂/重载早期的 resync 会把**空态**当全量广播出去，
按替换语义清空其他屏的内容（notes 真机踩过：`desk.storage.get` 是异步往返，`load` 即
resync 时 textarea 还是空的）。

```js
let ready = false;
desk.on('plugin.kv', m => { if (m.k === 'text') { ready = true; /* ...填充... */ } });
desk.live.snapshot('text', () => ready ? currentText : undefined);
```

## 面板行为（宿主提供，插件零代码）

- 用户从右键菜单"新建<插件名>"创建面板（默认 260×200，可建任意多个）。
- 面板标题栏拖动 = 画布上移动；右下角手柄 = 缩放；点击 = 置顶；× = 删除（实例数据一并删除）。
- **面板右键菜单**：自定义项（`desk.panel.setMenu`）+ 折叠/固定屏幕/关闭。default 形态
  折叠 = 收成标题栏；bare 形态折叠 = 系统胶囊或插件自绘（见上文 collapseStyle）。
- 面板随画布平移/缩放（面板外框几何跟随；**iframe 内容像素大小随面板缩放**——
  做画图类内容请用归一化坐标（0–1）存储，参考涂鸦插件）。
- **离屏挂起**：面板被平移出当前视口后自动 `display:none`——iframe 渲染与 rAF 暂停
  （省资源），回到视口恢复、内容不丢。不要依赖"离屏期间仍每帧执行的 rAF"做逻辑。
  更进一步：`mount:"lazy"` 时离**预挂带**超时直接卸载 iframe 实例（见上文挂载策略）；
  JS 计时器/网络在挂起态仍会运行，重插件请用 lazy。
- **视口事件**：`desk.on('viewport', m => { /* m.x, m.y, m.scale */ })`——画布平移/缩放
  时广播（80ms 节流）。变化通知语义：面板刚创建/加载时没有初始事件，插件自己记住
  最近一次即可。`panel.state` 同理（迟订阅自动补发最近一次）。

## 调试

1. 目录放入 plugins → 画布右键新建面板。
2. 改文件保存 → 面板自动重载（热加载）。
3. **DevTools**：设置 → 外观 → 开发者模式 → 开启并重启应用（或启动加 `--devtools`
   参数）；然后访问 `http://127.0.0.1:9223/json` / Chrome 的 `chrome://inspect`——
   画布页与各插件 iframe 都是可调试 target，console、断点、元素检查全可用（配额
   警告等 desk.js 输出在插件 iframe 的 console 里）。
4. 宿主日志：`%LOCALAPPDATA%\Lodestar\logs\`（面板生命周期、权限拦截、配额
   拒绝均有留痕）。

## 分发

两条通道（2026-11-04 起实装）：

- **插件市场**（推荐）：设置 → 插件 → 插件市场。目录来自官方索引（独立仓库
  `cooingwu/lodestar-market` 的 `index.json`），上架前经人工审核；市场不处理支付，插件
  是否收费由作者自行决定；安装/更新
  走「下载 → SHA-256 校验 → 安全解压 → 热加载」管线。提交方式与《插件开发者协议》
  见仓库 [README.md](../README.md)。
- **手动安装**：zip 包（市场不可达时的兜底）——设置 → 插件 →「导入 zip 包…」，
  或解压后把文件夹放进 `%LOCALAPPDATA%\Lodestar\plugins\`。zip 规范与市场
  一致：顶层为插件 id 同名文件夹、目录平铺、manifest.json 必需。

manifest 建议**总是写 `"permissions": []`**（哪怕为空）：声明过 permissions 的插件
按清单最小授权运行；不写 = 传统信任模式（官方内置插件兼容行为）。

## 官方示例（源码即文档）

- `src/Host/Lodestar/plugins/notes/` — 便签：最小读写示例（随应用安装目录分发，可对照）
- `src/Host/Lodestar/plugins/scribble/` — 涂鸦：canvas 绘制 + 归一化坐标 + 工具栏
- `src/Host/Lodestar/plugins/gallery/` — 相册：desk.media（选择/枚举/拖入）+ 网格/大图/放映
- [src/clock/](../src/clock/) — 时钟（市场首发示例）：零权限 bare 面板 + content 折叠自绘 +
  desk.setDraggable 把手；上架打包见 `tools/market-pack.py`
- `sdk/template/` — 脚手架模板（复制即用）

## Roadmap

- ✅ `desk.notify(title, body)`、`desk.on('viewport')`、存储配额（5MB）、离屏挂起 —— 已交付
- ✅ `desk.media.pick/list/onDrop` + manifest `acceptDrop`（引用式本地媒体，v0.7）—— 已交付
- 独立插件调试器（免装 Lodestar 本体的浏览器预览 harness）
- npm 包（类型 + `npm create` 脚手架 + `desk-plugin` CLI）
