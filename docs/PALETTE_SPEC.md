# WCAG 2.1 Accessibility & Palette Engineering Specification (v2.2.0)

[← 返回中文主页](../README.md) · [← Back to English README](./README.en.md)

本手册由 `python scripts/lucky_ctl.py palette --format markdown` 基于 `themes/*.json` 实时计算生成，完整公开 **World Lucky Charms（寰宇纳福）** 5 套主题的全部表面色（Surfaces）、UI 种子色（UI Seeds）与 18 项 Prism 代码语法高亮色在 **三层真实背景（`background` / `card` / `cardStrong`）** 上的 WCAG 2.1 对比度实测矩阵。

## 设计工程铁律（Non-Regression Baselines）

1. **100% 不透明浮层与卡片**：所有主题的 `card`、`cardStrong`、`background`、`sidebar`、`sidebarStrong` 均为严格 6 位不透明 `#RRGGBB`，彻底杜绝弹窗、下拉菜单与悬浮卡片透出底层文字造成重影。
2. **无界同底融合**：所有主题严格满足 `background === sidebar`，外框分割线使用低透明度同色系微光描边；导出至 Antigravity CLI 时通过 `blend_rgba_over_rgb(cardBorder, background)` 预混为柔和静态边框色（避免终端出现刺眼高亮框线）。
3. **三底色全覆盖对比度门禁**：
   - **正文（`foreground`）**：在 `background`、`card`、`cardStrong` 三层底色上的最低对比度全部 **≥ 11.49:1**（远超 WCAG AAA `7.0:1` 标准）。
   - **交互色、状态色与 18 项语法色**：在三层底色上的最低对比度全部 **≥ 4.72:1**（全面超越 WCAG AA `4.5:1` 标准）。

---

## 5 套主题 Token 与三底色对比度实测矩阵

### 星夜鎏金 · 寰宇纳福 (`gilded-midnight`, `dark`)

- **Surfaces**: `background/sidebar` `#121723` · `card` `#1A2233` · `cardStrong` `#202A40` · `sidebarStrong` `#0F141F` · CLI `border` `#403B2C`
- **Primary CTA**: `#121723` on `#E5B94C` (**9.70:1**) · **Body AAA Floor**: **11.49:1** · **Overall AA Floor**: **4.72:1**

| Category | Token | Hex | vs `background` | vs `card` | vs `cardStrong` | Min CR |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| UI Seed | `foreground` | `#EAE6DC` | 14.37:1 | 12.76:1 | 11.49:1 | **11.49:1** |
| UI Seed | `primary` | `#E5B94C` | 9.70:1 | 8.61:1 | 7.76:1 | **7.76:1** |
| UI Seed | `codeForeground` | `#E5B94C` | 9.70:1 | 8.61:1 | 7.76:1 | **7.76:1** |
| UI Seed | `link` | `#4DA3E0` | 6.51:1 | 5.78:1 | 5.20:1 | **5.20:1** |
| UI Seed | `success` | `#4CC990` | 8.58:1 | 7.62:1 | 6.86:1 | **6.86:1** |
| UI Seed | `warning` | `#E5B94C` | 9.70:1 | 8.61:1 | 7.76:1 | **7.76:1** |
| UI Seed | `error` | `#EB6E5C` | 5.90:1 | 5.24:1 | 4.72:1 | **4.72:1** |
| Syntax | `attrName` | `#E5B94C` | 9.70:1 | 8.61:1 | 7.76:1 | **7.76:1** |
| Syntax | `attrValue` | `#4CC990` | 8.58:1 | 7.62:1 | 6.86:1 | **6.86:1** |
| Syntax | `builtin` | `#5BB0EB` | 7.55:1 | 6.71:1 | 6.04:1 | **6.04:1** |
| Syntax | `className` | `#F0CA6C` | 11.40:1 | 10.12:1 | 9.12:1 | **9.12:1** |
| Syntax | `comment` | `#909AB0` | 6.34:1 | 5.63:1 | 5.07:1 | **5.07:1** |
| Syntax | `constant` | `#E5B94C` | 9.70:1 | 8.61:1 | 7.76:1 | **7.76:1** |
| Syntax | `deleted` | `#EB6E5C` | 5.90:1 | 5.24:1 | 4.72:1 | **4.72:1** |
| Syntax | `function` | `#4DA3E0` | 6.51:1 | 5.78:1 | 5.20:1 | **5.20:1** |
| Syntax | `inserted` | `#4CC990` | 8.58:1 | 7.62:1 | 6.86:1 | **6.86:1** |
| Syntax | `keyword` | `#EE7362` | 6.20:1 | 5.50:1 | 4.95:1 | **4.95:1** |
| Syntax | `number` | `#F0A868` | 8.96:1 | 7.96:1 | 7.16:1 | **7.16:1** |
| Syntax | `operator` | `#DAB670` | 9.30:1 | 8.26:1 | 7.44:1 | **7.44:1** |
| Syntax | `property` | `#5BB0EB` | 7.55:1 | 6.71:1 | 6.04:1 | **6.04:1** |
| Syntax | `punctuation` | `#B0B8C9` | 8.99:1 | 7.99:1 | 7.19:1 | **7.19:1** |
| Syntax | `regex` | `#DE90CA` | 7.63:1 | 6.78:1 | 6.10:1 | **6.10:1** |
| Syntax | `string` | `#4CC990` | 8.58:1 | 7.62:1 | 6.86:1 | **6.86:1** |
| Syntax | `tag` | `#EB6E5C` | 5.90:1 | 5.24:1 | 4.72:1 | **4.72:1** |
| Syntax | `variable` | `#EAE6DC` | 14.37:1 | 12.76:1 | 11.49:1 | **11.49:1** |

### 宣纸朱金 · 东方吉运 (`auspicious-ivory`, `light`)

- **Surfaces**: `background/sidebar` `#F6F1E7` · `card` `#FBF8F1` · `cardStrong` `#EDE5D4` · `sidebarStrong` `#EFE8DA` · CLI `border` `#EADBB7`
- **Primary CTA**: `#FAF7F0` on `#B83227` (**5.57:1**) · **Body AAA Floor**: **13.42:1** · **Overall AA Floor**: **4.76:1**

| Category | Token | Hex | vs `background` | vs `card` | vs `cardStrong` | Min CR |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| UI Seed | `foreground` | `#1F1D1A` | 14.94:1 | 15.85:1 | 13.42:1 | **13.42:1** |
| UI Seed | `primary` | `#B83227` | 5.29:1 | 5.62:1 | 4.76:1 | **4.76:1** |
| UI Seed | `codeForeground` | `#9E2A20` | 6.65:1 | 7.06:1 | 5.97:1 | **5.97:1** |
| UI Seed | `link` | `#1E6495` | 5.63:1 | 5.98:1 | 5.06:1 | **5.06:1** |
| UI Seed | `success` | `#246749` | 6.00:1 | 6.36:1 | 5.39:1 | **5.39:1** |
| UI Seed | `warning` | `#7E5C09` | 5.45:1 | 5.79:1 | 4.90:1 | **4.90:1** |
| UI Seed | `error` | `#B83227` | 5.29:1 | 5.62:1 | 4.76:1 | **4.76:1** |
| Syntax | `attrName` | `#7E5C09` | 5.45:1 | 5.79:1 | 4.90:1 | **4.90:1** |
| Syntax | `attrValue` | `#246749` | 6.00:1 | 6.36:1 | 5.39:1 | **5.39:1** |
| Syntax | `builtin` | `#1E6495` | 5.63:1 | 5.98:1 | 5.06:1 | **5.06:1** |
| Syntax | `className` | `#765409` | 6.13:1 | 6.51:1 | 5.51:1 | **5.51:1** |
| Syntax | `comment` | `#685D4C` | 5.72:1 | 6.08:1 | 5.14:1 | **5.14:1** |
| Syntax | `constant` | `#8F500D` | 5.62:1 | 5.96:1 | 5.05:1 | **5.05:1** |
| Syntax | `deleted` | `#B83227` | 5.29:1 | 5.62:1 | 4.76:1 | **4.76:1** |
| Syntax | `function` | `#195682` | 6.92:1 | 7.35:1 | 6.22:1 | **6.22:1** |
| Syntax | `inserted` | `#246749` | 6.00:1 | 6.36:1 | 5.39:1 | **5.39:1** |
| Syntax | `keyword` | `#A62820` | 6.33:1 | 6.72:1 | 5.69:1 | **5.69:1** |
| Syntax | `number` | `#8F500D` | 5.62:1 | 5.96:1 | 5.05:1 | **5.05:1** |
| Syntax | `operator` | `#754615` | 7.06:1 | 7.49:1 | 6.34:1 | **6.34:1** |
| Syntax | `property` | `#1E6495` | 5.63:1 | 5.98:1 | 5.06:1 | **5.06:1** |
| Syntax | `punctuation` | `#50473B` | 8.09:1 | 8.59:1 | 7.27:1 | **7.27:1** |
| Syntax | `regex` | `#86395C` | 6.77:1 | 7.19:1 | 6.09:1 | **6.09:1** |
| Syntax | `string` | `#246749` | 6.00:1 | 6.36:1 | 5.39:1 | **5.39:1** |
| Syntax | `tag` | `#B83227` | 5.29:1 | 5.62:1 | 4.76:1 | **4.76:1** |
| Syntax | `variable` | `#1F1D1A` | 14.94:1 | 15.85:1 | 13.42:1 | **13.42:1** |

### 翡翠四叶 · 凯尔特林语 (`emerald-clover`, `dark`)

- **Surfaces**: `background/sidebar` `#0F1A17` · `card` `#162621` · `cardStrong` `#1C302A` · `sidebarStrong` `#0C1512` · CLI `border` `#3A3B29`
- **Primary CTA**: `#0F1A17` on `#3FC18A` (**7.80:1**) · **Body AAA Floor**: **11.89:1** · **Overall AA Floor**: **4.78:1**

| Category | Token | Hex | vs `background` | vs `card` | vs `cardStrong` | Min CR |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| UI Seed | `foreground` | `#E6EFEA` | 15.16:1 | 13.42:1 | 11.89:1 | **11.89:1** |
| UI Seed | `primary` | `#3FC18A` | 7.80:1 | 6.90:1 | 6.11:1 | **6.11:1** |
| UI Seed | `codeForeground` | `#D9B86C` | 9.34:1 | 8.27:1 | 7.32:1 | **7.32:1** |
| UI Seed | `link` | `#56B8D4` | 7.80:1 | 6.90:1 | 6.11:1 | **6.11:1** |
| UI Seed | `success` | `#3FC18A` | 7.80:1 | 6.90:1 | 6.11:1 | **6.11:1** |
| UI Seed | `warning` | `#D9B86C` | 9.34:1 | 8.27:1 | 7.32:1 | **7.32:1** |
| UI Seed | `error` | `#EC7364` | 6.10:1 | 5.40:1 | 4.78:1 | **4.78:1** |
| Syntax | `attrName` | `#D9B86C` | 9.34:1 | 8.27:1 | 7.32:1 | **7.32:1** |
| Syntax | `attrValue` | `#52D19A` | 9.27:1 | 8.21:1 | 7.27:1 | **7.27:1** |
| Syntax | `builtin` | `#5CC4DF` | 8.82:1 | 7.81:1 | 6.92:1 | **6.92:1** |
| Syntax | `className` | `#E8CA82` | 11.18:1 | 9.90:1 | 8.77:1 | **8.77:1** |
| Syntax | `comment` | `#8DA69B` | 6.83:1 | 6.05:1 | 5.35:1 | **5.35:1** |
| Syntax | `constant` | `#D9B86C` | 9.34:1 | 8.27:1 | 7.32:1 | **7.32:1** |
| Syntax | `deleted` | `#EC7364` | 6.10:1 | 5.40:1 | 4.78:1 | **4.78:1** |
| Syntax | `function` | `#56B8D4` | 7.80:1 | 6.90:1 | 6.11:1 | **6.11:1** |
| Syntax | `inserted` | `#3FC18A` | 7.80:1 | 6.90:1 | 6.11:1 | **6.11:1** |
| Syntax | `keyword` | `#EE7A6A` | 6.46:1 | 5.72:1 | 5.07:1 | **5.07:1** |
| Syntax | `number` | `#E8A96B` | 8.74:1 | 7.74:1 | 6.85:1 | **6.85:1** |
| Syntax | `operator` | `#C8B682` | 8.87:1 | 7.85:1 | 6.95:1 | **6.95:1** |
| Syntax | `property` | `#5CC4DF` | 8.82:1 | 7.81:1 | 6.92:1 | **6.92:1** |
| Syntax | `punctuation` | `#A8BEB4` | 9.06:1 | 8.02:1 | 7.10:1 | **7.10:1** |
| Syntax | `regex` | `#D694C9` | 7.57:1 | 6.70:1 | 5.94:1 | **5.94:1** |
| Syntax | `string` | `#52D19A` | 9.27:1 | 8.21:1 | 7.27:1 | **7.27:1** |
| Syntax | `tag` | `#EC7364` | 6.10:1 | 5.40:1 | 4.78:1 | **4.78:1** |
| Syntax | `variable` | `#E6EFEA` | 15.16:1 | 13.42:1 | 11.89:1 | **11.89:1** |

### 爱琴蓝眼 · 地中海守护 (`aegean-nazar`, `dark`)

- **Surfaces**: `background/sidebar` `#0E1726` · `card` `#162238` · `cardStrong` `#1C2B47` · `sidebarStrong` `#0B121F` · CLI `border` `#1B3650`
- **Primary CTA**: `#0E1726` on `#4BA3E3` (**6.54:1**) · **Body AAA Floor**: **12.10:1** · **Overall AA Floor**: **4.92:1**

| Category | Token | Hex | vs `background` | vs `card` | vs `cardStrong` | Min CR |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| UI Seed | `foreground` | `#E8EEF5` | 15.38:1 | 13.62:1 | 12.10:1 | **12.10:1** |
| UI Seed | `primary` | `#4BA3E3` | 6.54:1 | 5.79:1 | 5.15:1 | **5.15:1** |
| UI Seed | `codeForeground` | `#E3B341` | 9.23:1 | 8.17:1 | 7.26:1 | **7.26:1** |
| UI Seed | `link` | `#5CB4F2` | 7.92:1 | 7.02:1 | 6.24:1 | **6.24:1** |
| UI Seed | `success` | `#4CC99A` | 8.66:1 | 7.67:1 | 6.82:1 | **6.82:1** |
| UI Seed | `warning` | `#E3B341` | 9.23:1 | 8.17:1 | 7.26:1 | **7.26:1** |
| UI Seed | `error` | `#EE7463` | 6.26:1 | 5.54:1 | 4.92:1 | **4.92:1** |
| Syntax | `attrName` | `#E3B341` | 9.23:1 | 8.17:1 | 7.26:1 | **7.26:1** |
| Syntax | `attrValue` | `#4CC99A` | 8.66:1 | 7.67:1 | 6.82:1 | **6.82:1** |
| Syntax | `builtin` | `#66B9F5` | 8.40:1 | 7.44:1 | 6.61:1 | **6.61:1** |
| Syntax | `className` | `#EFC969` | 11.31:1 | 10.02:1 | 8.90:1 | **8.90:1** |
| Syntax | `comment` | `#90A0B8` | 6.76:1 | 5.99:1 | 5.32:1 | **5.32:1** |
| Syntax | `constant` | `#E3B341` | 9.23:1 | 8.17:1 | 7.26:1 | **7.26:1** |
| Syntax | `deleted` | `#EE7463` | 6.26:1 | 5.54:1 | 4.92:1 | **4.92:1** |
| Syntax | `function` | `#5CB4F2` | 7.92:1 | 7.02:1 | 6.24:1 | **6.24:1** |
| Syntax | `inserted` | `#4CC99A` | 8.66:1 | 7.67:1 | 6.82:1 | **6.82:1** |
| Syntax | `keyword` | `#F07B6B` | 6.63:1 | 5.87:1 | 5.22:1 | **5.22:1** |
| Syntax | `number` | `#F0A86C` | 9.00:1 | 7.97:1 | 7.08:1 | **7.08:1** |
| Syntax | `operator` | `#D6B76E` | 9.29:1 | 8.23:1 | 7.31:1 | **7.31:1** |
| Syntax | `property` | `#66B9F5` | 8.40:1 | 7.44:1 | 6.61:1 | **6.61:1** |
| Syntax | `punctuation` | `#AEBBD0` | 9.25:1 | 8.20:1 | 7.28:1 | **7.28:1** |
| Syntax | `regex` | `#DB94CF` | 7.82:1 | 6.93:1 | 6.16:1 | **6.16:1** |
| Syntax | `string` | `#4CC99A` | 8.66:1 | 7.67:1 | 6.82:1 | **6.82:1** |
| Syntax | `tag` | `#EE7463` | 6.26:1 | 5.54:1 | 4.92:1 | **4.92:1** |
| Syntax | `variable` | `#E8EEF5` | 15.38:1 | 13.62:1 | 12.10:1 | **12.10:1** |

### 极光晴雪 · 北欧晨曦 (`nordic-mist`, `light`)

- **Surfaces**: `background/sidebar` `#F2F6FA` · `card` `#FFFFFF` · `cardStrong` `#E5EDF5` · `sidebarStrong` `#E6EEF6` · CLI `border` `#CAD9E5`
- **Primary CTA**: `#F7FAFD` on `#1D5B8C` (**6.85:1**) · **Body AAA Floor**: **13.74:1** · **Overall AA Floor**: **4.98:1**

| Category | Token | Hex | vs `background` | vs `card` | vs `cardStrong` | Min CR |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| UI Seed | `foreground` | `#18212C` | 14.96:1 | 16.24:1 | 13.74:1 | **13.74:1** |
| UI Seed | `primary` | `#1D5B8C` | 6.61:1 | 7.17:1 | 6.07:1 | **6.07:1** |
| UI Seed | `codeForeground` | `#1A517D` | 7.68:1 | 8.34:1 | 7.06:1 | **7.06:1** |
| UI Seed | `link` | `#18598A` | 6.82:1 | 7.41:1 | 6.27:1 | **6.27:1** |
| UI Seed | `success` | `#1C6B54` | 5.89:1 | 6.40:1 | 5.42:1 | **5.42:1** |
| UI Seed | `warning` | `#7F5B0B` | 5.68:1 | 6.17:1 | 5.22:1 | **5.22:1** |
| UI Seed | `error` | `#B5352B` | 5.51:1 | 5.98:1 | 5.06:1 | **5.06:1** |
| Syntax | `attrName` | `#7F5B0B` | 5.68:1 | 6.17:1 | 5.22:1 | **5.22:1** |
| Syntax | `attrValue` | `#1C6B54` | 5.89:1 | 6.40:1 | 5.42:1 | **5.42:1** |
| Syntax | `builtin` | `#18598A` | 6.82:1 | 7.41:1 | 6.27:1 | **6.27:1** |
| Syntax | `className` | `#6E4F0A` | 6.94:1 | 7.54:1 | 6.38:1 | **6.38:1** |
| Syntax | `comment` | `#566678` | 5.42:1 | 5.89:1 | 4.98:1 | **4.98:1** |
| Syntax | `constant` | `#8A530E` | 5.82:1 | 6.32:1 | 5.34:1 | **5.34:1** |
| Syntax | `deleted` | `#B5352B` | 5.51:1 | 5.98:1 | 5.06:1 | **5.06:1** |
| Syntax | `function` | `#16507D` | 7.80:1 | 8.48:1 | 7.17:1 | **7.17:1** |
| Syntax | `inserted` | `#1C6B54` | 5.89:1 | 6.40:1 | 5.42:1 | **5.42:1** |
| Syntax | `keyword` | `#9E2E26` | 6.73:1 | 7.31:1 | 6.18:1 | **6.18:1** |
| Syntax | `number` | `#8A530E` | 5.82:1 | 6.32:1 | 5.34:1 | **5.34:1** |
| Syntax | `operator` | `#5A4B78` | 7.13:1 | 7.74:1 | 6.55:1 | **6.55:1** |
| Syntax | `property` | `#18598A` | 6.82:1 | 7.41:1 | 6.27:1 | **6.27:1** |
| Syntax | `punctuation` | `#465566` | 7.03:1 | 7.63:1 | 6.46:1 | **6.46:1** |
| Syntax | `regex` | `#7E3A63` | 7.24:1 | 7.86:1 | 6.65:1 | **6.65:1** |
| Syntax | `string` | `#1C6B54` | 5.89:1 | 6.40:1 | 5.42:1 | **5.42:1** |
| Syntax | `tag` | `#B5352B` | 5.51:1 | 5.98:1 | 5.06:1 | **5.06:1** |
| Syntax | `variable` | `#18212C` | 14.96:1 | 16.24:1 | 13.74:1 | **13.74:1** |
