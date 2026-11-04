// sync-assets.mjs — 把主仓 sdk/ 的资产同步进 npm 包（sdk/npm/cli/assets/）与模板
// 运行：node sdk/npm/sync-assets.mjs（改 desk.js/dev.html/template 后、发包前执行）
import { copyFile, mkdir, cp, rm } from 'node:fs/promises';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));       // sdk/npm/
const sdk = resolve(here, '..');                            // sdk/
const assets = resolve(here, 'cli', 'assets');              // sdk/npm/cli/assets/

// 模板带上 dev.html：复制模板即得"目录 + 任意静态服务器"的预览能力
await copyFile(resolve(sdk, 'dev.html'), resolve(sdk, 'template', 'dev.html'));

// npm 包资产：template（含 desk.js/dev.html）+ 调试器 + 运行时与类型
await rm(assets, { recursive: true, force: true });
await mkdir(assets, { recursive: true });
await cp(resolve(sdk, 'template'), resolve(assets, 'template'), { recursive: true });
await copyFile(resolve(sdk, 'dev.html'), resolve(assets, 'dev.html'));
await copyFile(resolve(sdk, 'desk.js'), resolve(assets, 'desk.js'));
await copyFile(resolve(sdk, 'desk.d.ts'), resolve(assets, 'desk.d.ts'));

console.log(`assets 已同步 → ${assets}（template/ + dev.html + desk.js + desk.d.ts）`);
