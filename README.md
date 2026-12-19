<div align="center">

<img src="docs/assets/cover.svg" alt="TCAS-I-2017-1308 Sub-1 V Bandgap Reference with ATC Compensation Hero Banner" width="100%" />

<br />

<h1>TCAS-I-2017-1308 · 亚 1 V 带隙基准 + ATC 分段曲率补偿</h1>

<p>
  <strong>为什么加上 ATC 分段曲率补偿后，在开源 GF180MCU 上只到 3.29 ppm/°C 而非论文后仿的 0.2 ppm/°C？<br />
  本仓库公开全套真实器件网表、8 次排错记录与 6 路径消融实验，给出可复跑的定量答案。</strong>
</p>

<p>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache--2.0-007e73?style=for-the-badge" alt="License: Apache-2.0" /></a>
  <a href="https://github.com/google/gf180mcu-pdk"><img src="https://img.shields.io/badge/PDK-GF180MCU_180nm-2563eb?style=for-the-badge" alt="PDK: GF180MCU 180nm" /></a>
  <a href="docs/report.md"><img src="https://img.shields.io/badge/Stage-L1_Pre--Layout-d97706?style=for-the-badge" alt="Stage: L1 Pre-Layout" /></a>
  <a href="https://doi.org/10.1109/TCSI.2017.2658186"><img src="https://img.shields.io/badge/IEEE_TCAS--I-2017_%C2%B7_pp.1308-1e293b?style=for-the-badge" alt="IEEE TCAS-I 2017 pp.1308" /></a>
  <a href="docs/report.md#附资源消耗与成本复盘"><img src="https://img.shields.io/badge/Agent_Cost-%C2%A56.74-10b981?style=for-the-badge" alt="Agent Cost: ¥6.74" /></a>
</p>

<p>
  <a href="docs/report.md"><strong>完整设计报告</strong></a> &nbsp;·&nbsp;
  <a href="#-论文-vs-l1-复现指标总表"><strong>指标总表</strong></a> &nbsp;·&nbsp;
  <a href="#-全温扫描数据-40-c--140-c"><strong>全温数据</strong></a> &nbsp;·&nbsp;
  <a href="#-根因消融六条路径排查汇总"><strong>根因消融</strong></a> &nbsp;·&nbsp;
  <a href="#-核心仿真曲线图鉴"><strong>仿真图鉴</strong></a> &nbsp;·&nbsp;
  <a href="#-快速复跑"><strong>快速复跑</strong></a> &nbsp;·&nbsp;
  <a href="https://github.com/OpenIC-Lab/openic-challenges/tree/main/analog-mixed-signal/TCAS-I-2017-1308/0.2-draft"><strong>OpenIC 赛题</strong></a>
</p>

</div>

---

## ✨ 为什么值得关注

<table>
  <tr>
    <td width="50%" valign="top">
      <strong>🧱 全真实开源器件网表</strong><br />
      采用开源 <code>GF180MCU</code>（Apache-2.0）真实器件：垂直衬底 PNP <code>vpnp_10x10</code>、高阻多晶电阻 <code>npolyf_u</code> 与 <code>nmos_3p3</code>/<code>pmos_3p3</code>，无理想电阻/理想 PNP，零商业 PDK 依赖。
    </td>
    <td width="50%" valign="top">
      <strong>🔬 6 路径定量根因消融</strong><br />
      用实测数据逐一排除电阻温漂、电阻比、镜像权重、运放增益与 PNP 尺寸影响，定量定位 <strong>~6.5× 垂直 PNP 曲率差异</strong>才是 <code>3.29 ppm/°C</code> 下限的真正主因。
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <strong>🛠️ 8 个典型模拟坑完整复盘</strong><br />
      从 <code>par=8</code> 失效、单运放结构无解、零电流简并态冷启动，到 ATC 阈值电阻反序与中温区过补偿，全部问题均给出根因与修复记录。
    </td>
    <td width="50%" valign="top">
      <strong>💰 透明 AI Agent 成本账单</strong><br />
      完整公开 <code>deepseek-flash</code> 执行该题的真实用量与账单对账：<code>507</code> 次请求、<strong>99.51% 缓存命中率</strong>、实付 <strong>¥6.74</strong>，并拆解 token 占比与费用结构。
    </td>
  </tr>
</table>

> [!IMPORTANT]
> **验证边界声明**　本项目为开源 `GF180MCU`（Apache-2.0）上的 **L1 晶体管级前仿真跨代工厂节点迁移复现**（原论文为商业 0.18 µm 1P6M 工艺）。已实现凸形分支并完成零初值冷启动验证；ATC 后 TC（`3.29 ppm/°C`）落在论文 8 片硅片实测区间（`1.67–10.55 ppm/°C`）内，但未达论文后仿 `0.2 ppm/°C`。本机 Spectre 构建不支持 `noise` 分析，未包含凹形分支、Monte-Carlo、版图与硅片实测。

---

## 🏗️ 架构框图与最终设计点

<p align="center">
  <img src="docs/assets/fig-01.png" alt="亚 1 V 带隙基准与 ATC 分段曲率补偿架构框图" width="100%" />
</p>

| 参数 / 节点 | 最终取值 / 稳态电压 | 说明 |
| :--- | :---: | :--- |
| `R1 / R2 / Rout` | `30 kΩ / 322 kΩ / 47.4 kΩ` | 真实高阻多晶 `npolyf_u`（`318.4 Ω/sq`, `−21%/180 °C`） |
| 镜像权重 `A` (`M5/M1`) / `B` (`M4/M3`) | `3.0` / `3.06` | 一阶配平谷底 |
| ATC 阈值电阻（高温 / 低温） | `268 kΩ` / `480 kΩ` | 独立 PTAT 阈值节点，避免中温区过补偿 |
| 运放沟道长度 / 启动电路 | `L = 16 µm` / `WST = 0.6 µm, Rst = 2 MΩ` | 提高环路增益改善线性调整率 |
| 零初值冷启动验证节点 (`27 °C`) | `Va=Vb=Vc = 0.6627 V`, `g1 = 0.8715 V` | 启动节点 `1.8000 V`（稳态关断）；ATC 注入管 `1.503 / 1.590 V`（中温区关断） |

---

## 📊 论文 vs L1 复现指标总表

原论文：Chen et al., *IEEE TCAS-I 2017*, Vol. 64, No. 6, pp. 1308–1317（DOI [`10.1109/TCSI.2017.2658186`](https://doi.org/10.1109/TCSI.2017.2658186)）。下表完整对照全部 **12 项报告指标**（`VDD = 1.8 V`, `−40…140 °C`, `tt` 角）：

| 指标 | 论文参考值 | 本次 L1 结果 (`GF180MCU`) | 状态与差异说明 |
| :--- | :---: | :---: | :--- |
| `VREF @ 1.8 V, 27 °C` | `0.5471 V` | **`0.546738 V`**（`−0.066%`） | ✅ 达标 |
| `IQ @ 1.8 V` | `28 µA` | **`24.32 µA`** | 🏆 超越（更低静态功耗） |
| `1.3–1.8 V` 输出变化 (`ΔVREF`) | `0.4 mV` | **`0.4315 mV`**（`0.546829 → 0.547260 V`） | ✅ 达标 |
| 启动电路 | 有 | **有（零初值冷启动已验证）** | ✅ 达标（稳态启动支路 `1.8000 V` 关断） |
| 线性调整率 | `< 0.08 %/V` | **`0.161 %/V`** | ⚠️ 口径差异（见下 Note 1） |
| 无补偿核心 TC | `1.483 ppm/°C` | **`9.93 ppm/°C`** | ❌ 未达（工艺 PNP 曲率差异 ~6.5×） |
| ATC 后 TC | `0.2 ppm/°C` | **`3.29 ppm/°C`** | ❌ 未达（较核心改善 **2.9×**） |
| ATC 后全温压差 | `0.036 mV` | **`0.324 mV`** | ❌ 未达 |
| 论文硅片实测 TC 区间对照 | `1.67–10.55 ppm/°C`（8 片） | **`3.29 ppm/°C`** | ✅ 落入实测区间内 |
| 噪声 @ `700 Hz` | `356.5 nV` | 无法测量 | ⏸️ 受仿真器构建限制（见下 Note 2） |
| 八片样本输出范围 | `545.7–549.1 mV` | 未测 | — 未做 Monte-Carlo |
| 凹形分支全部指标 | 论文 Fig. 8 变体 | 未实现 | — 仅实现凸形分支 |

> [!NOTE]
> **注 1（线性调整率口径）**：论文自报 `0.4 mV / 0.5 V` 按 `0.547 V` 折合为 `0.146 %/V`，与其 `< 0.08 %/V` 的表述本身不一致（赛题任务书亦已指出）。按端点绝对压差对标，本次 `0.4315 mV` 已接近论文 `0.4 mV`。
>
> **注 2（噪声）**：本机 Spectre 构建不支持 `noise` 分析——已用 `1 kΩ / 1 kΩ` 电阻分压器最小电路复现相同报错，确认属仿真器构建限制而非电路问题。

---

## 🌡️ 全温扫描数据（`−40 °C ～ 140 °C`）

数据取自 [`results/FINAL_R.csv`](results/FINAL_R.csv)（`VDD = 1.8 V`，11 点扫描，全温压差 **`0.324 mV`**，**`TC = 3.29 ppm/°C`**）：

| `T (°C)` | -40 | -20 | 0 | 20 | 27 | 40 | 60 | 80 | 100 | 120 | 140 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`VREF (V)`** | `0.546791` | `0.546765` | `0.546569` | `0.546705` | `0.546738` | `0.546781` | `0.546801` | `0.546893` | `0.546879` | `0.546760` | `0.546577` |
| **`IQ (µA)`** | `20.82` | `21.84` | `22.87` | `23.94` | `24.32` | `25.02` | `26.11` | `27.21` | `28.31` | `29.39` | `30.45` |

---

## 🔬 根因消融：六条路径排查汇总

全部 6 条可能影响 TC 的路径均经实测验证（详见 [`docs/report.md`](docs/report.md)）：

| 排查路径 | 尝试内容 | 实测结论 |
| :--- | :--- | :--- |
| 电阻实现 | 理想电阻 / N+ 扩散 (`+27%/180 °C`) / 高阻多晶 (`−21%/180 °C`) | 核心 TC 分别为 `9.50` / — / `9.7` ppm/°C，**下限几乎不变** |
| 电阻比 `R1/R2` | `5 kΩ / 53.65 kΩ` 放大至 `30 kΩ / 322 kΩ` | 仅移动配平点，不影响曲率 |
| 镜像权重 `A / B` | `A` 放开至 `3.0`，`B/A` 扫至 `3.05` 谷底 | 一阶配平已到极限 |
| 运放增益 | 沟道长度 `1 µm` 增至 `16 µm` | 线性调整率 `1.08 → 0.161 %/V`，TC 几乎不动 |
| PNP 尺寸 | `5×5 µm` 与 `10×10 µm` 对比 | `5×5` 明显更差（`90–118 ppm/°C`），`10×10` 最优 |
| ATC 分段补偿 | 阈值、注入强度、独立 PTAT 阈值节点 | **`9.93 → 3.29 ppm/°C`**（改善 **2.9 倍**） |

> **关键对照**：换成真实高阻多晶电阻后核心 TC 下限仍为 `9.7 ppm/°C`（与理想电阻 `9.50 ppm/°C` 几乎相同），证明剩余曲率残差由垂直 PNP `VEB` 高阶温度曲率的工艺差异主导（约 **6.5×**：本 PDK 核心 `9.93` vs 论文 `1.483 ppm/°C`）。

---

## 📈 核心仿真曲线图鉴

<table>
  <tr>
    <td width="33.3%" align="center" valign="top">
      <a href="docs/assets/fig-02.png"><img src="docs/assets/fig-02.png" alt="VREF 随温度的变化" width="100%" /></a><br />
      <sub><strong>图 1 · <code>VREF</code> 温度曲线</strong><br />全温压差 <code>0.324 mV</code>，<code>TC = 3.29 ppm/°C</code>。</sub>
    </td>
    <td width="33.3%" align="center" valign="top">
      <a href="docs/assets/fig-03.png"><img src="docs/assets/fig-03.png" alt="静态电流随温度的变化" width="100%" /></a><br />
      <sub><strong>图 2 · 静态电流 <code>IQ</code> 曲线</strong><br /><code>27 °C</code> 时为 <code>24.32 µA</code>（论文 <code>28 µA</code>）。</sub>
    </td>
    <td width="33.3%" align="center" valign="top">
      <a href="docs/assets/fig-04.png"><img src="docs/assets/fig-04.png" alt="线性调整率曲线" width="100%" /></a><br />
      <sub><strong>图 3 · 线性调整率曲线</strong><br /><code>1.3–1.8 V</code> 下 <code>ΔVREF = 0.4315 mV</code>。</sub>
    </td>
  </tr>
</table>

---

## 🚀 快速复跑

```bash
# 依赖：Cadence Spectre（或兼容 Spectre 语法的仿真器）、开源 GF180MCU PDK、Python 3 (numpy, matplotlib)
git clone https://github.com/xiaohangguo/tcas-i-2017-1308-atc-bandgap.git
cd tcas-i-2017-1308-atc-bandgap
export GF180_SPECTRE_MODEL=/path/to/gf180mcu_spectre.scs
bash scripts/run_atc.sh FINAL_R
python3 scripts/figs.py
```

<details>
<summary><strong>🐛 展开：调试过程中定位并修复的 8 个实质缺陷</strong></summary>

<br />

| # | 现象 | 根因 | 修复 |
| :---: | :--- | :--- | :--- |
| 1 | 环路跑飞，`IQ = 218 µA` | 偏置电阻接在电源侧，二极管接法 PMOS 无 `VGS` | 电阻改接 VSS，`Vbp` 回到 `0.854 V` |
| 2 | `ΔVEB` 仅 `8 mV`（应 `54 mV`） | `par=8` 并未产生 8 倍发射极面积 | 改为 8 只器件显式并联 |
| 3 | 环路整流方向相反 | 差分对输入接反 | 恢复正确接法 |
| 4 | 单运放结构无解 | `R3` 跨在 `Q1` 上使 `Va=Vb` 与镜像比矛盾 | 改为论文的双运放结构 |
| 5 | `OP2` 输出被推到 `1.68 V` | `OP2` 输出侧栅极接错 | 输出侧栅接 `c`，节点回到 `0.69 V` |
| 6 | DC 解落在零电流简并态 | 电流模式带隙固有多解 | 增加 `2× VTH` 串联 NMOS 自启动电路 |
| 7 | ATC 反使 TC 恶化到 `13.8` | 阈值电阻顺序反了（`R` 越大交叉温度越低） | 低温侧用大电阻、高温侧用小电阻 |
| 8 | 中温区被过度补偿 | 两个比较器共用同一阈值，交叉点重合 | 增加独立的 PTAT 阈值节点 |

</details>

<details>
<summary><strong>💰 展开：AI Agent 复现成本与资源复盘（实付 ¥6.74）</strong></summary>

<br />

| 统计项 | 数值 | 说明 |
| :--- | :---: | :--- |
| 模型 / 提供方 | `deepseek-flash` (`DeepSeek-V4.1-Flash-1017`) | 思考模式，`reasoning effort = max` |
| 交互轮次 / Agent 步数 / API 请求 | `27` / `444` / `507` 次 | 峰值上下文占用约 `436K`（约 `44%`） |
| 缓存命中 / 未命中 / 输出 tokens | `178.41 M` / `0.89 M` / `0.49 M` | 缓存命中率 **`99.51%`** |
| 实际计费 tokens / **实付金额** | `182,204,518` / **`¥6.74`** | 空闲价估算 `¥6.41`、高峰价 `¥12.82`，自洽 |

> 费用结构亮点：**输出只占 `0.27%` 的 token，却占了 `30.5%` 的费用**（单价是缓存命中输入的 200 倍）。

</details>

<details>
<summary><strong>📂 展开：完整仓库目录结构</strong></summary>

```text
tcas-i-2017-1308-atc-bandgap/
├── docs/
│   ├── report.md                # 完整中文 L1 复现报告（缺陷修复、根因与成本复盘）
│   └── assets/
│       ├── cover.svg            # 仓库矢量头图
│       └── fig-01..04.png       # 架构框图、温度曲线、IQ 与线性调整率图
├── netlist/
│   ├── bg_core.scs              # 双运放电流模式核心 + ATC + 启动电路网表
│   ├── bg_line.scs              # 电源扫描测试网表
│   ├── bg_noise.scs             # 噪声分析网表（供支持 noise 的仿真器复跑）
│   └── core_char.scs            # 核心开环表征网表
├── scripts/
│   ├── run_bg.sh                # 基础带隙温度扫描脚本
│   ├── run_atc.sh               # ATC 参数扫描脚本
│   ├── nutascii.py              # Nutmeg ASCII 输出解析工具
│   └── figs.py                  # 图表生成脚本
├── results/
│   ├── FINAL_R.csv              # 最终 11 点温度扫描数据
│   ├── REAL1.csv                # 对照组温度扫描数据
│   └── line.csv                 # 线性调整率扫描数据
├── LICENSE                      # Apache-2.0
└── README.md
```

</details>

<details>
<summary><strong>📚 展开：BibTeX 引用原论文</strong></summary>

```bibtex
@article{Chen2017ATCBandgap,
  author  = {Chen, Hou-Ming and Lee, Chang-Chi and Jheng, Shih-Han and Chen, Wei-Chih and Lee, Bo-Yi},
  title   = {A Sub-1 ppm/$^\circ${C} Precision Bandgap Reference With Adjusted-Temperature-Curvature Compensation},
  journal = {IEEE Transactions on Circuits and Systems I: Regular Papers},
  volume  = {64},
  number  = {6},
  pages   = {1308--1317},
  month   = jun,
  year    = {2017},
  doi     = {10.1109/TCSI.2017.2658186}
}
```

</details>

---

## 🔗 相关复现与社区

- 同系列模拟电源开源复现：[**TCAS-I-2022-599 · 0.6 V / 6.74 nA 无片外电容体驱动 LDO**](https://github.com/xiaohangguo/tcas-i-2022-599-bulk-driven-ldo)
- 平台与赛题库：[**OpenIC · 芯火燎原**](https://openic.tech) · [**OpenIC-Lab/openic-challenges**](https://github.com/OpenIC-Lab/openic-challenges)

<div align="center">
  <sub>本仓库仅包含基于开源 <strong>GF180MCU（Apache-2.0）</strong> 的 L1 前仿真网表、扫描脚本、汇总 CSV 与脱敏图表，不含受版权保护的论文 PDF、商业 PDK、原始 <code>.raw</code> 仿真库或任何本机私密信息。<br />
  Released under the <a href="LICENSE">Apache License 2.0</a> · Built by <strong>@xiaohangguo</strong></sub>
</div>
