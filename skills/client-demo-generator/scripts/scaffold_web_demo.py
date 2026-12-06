#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
客户业务系统 Web Demo 脚手架生成器 (scaffold_web_demo.py - v3.0.0)

设计准则：
1. 清爽现代浅色企业级 SaaS 界面（参照 Google Cloud ge-demo-generator viewer.html 视觉规范）：
   - 背景色 #F5F6F8，纯白卡片 #FFFFFF，品牌主色 #4F46E5，等宽数字对齐。
   - 经典双栏应用布局：左侧 228px 业务模块导航栏 + 右侧全宽业务工作区 + 滑出式详情抽屉与模态框。
2. 零废话噪音（Zero-Noise Policy）：
   - 严禁生成任何销售话术剧本、路演提示栏或商业代价转译卡片。
   - 严禁在界面上暴露内部 PRD 章节/流程代号（如 WF01、WF02A、AC13、Q01）。
3. 真实业务数据与完整状态闭环：
   - 支持全局甲方项目切换、五类业务角色权限联动、关键字搜索、状态筛选、抽屉穿透、
     A/B 分案负载沙箱重算、双向对账差异裁定、报表双口径实时重算、CSV 导出与 localStorage 持久化。
"""

import argparse
import sys
from pathlib import Path
from typing import Any, Dict

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from synthesize_demo_data import generate_dataset, parse_prd_document, write_outputs


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>__SYSTEM_TITLE__</title>
  <style>
    :root {
      --bg: #F5F6F8;
      --surface: #FFFFFF;
      --surface-subtle: #F8FAFC;
      --surface-hover: #F1F5F9;
      --border: #E2E8F0;
      --border-strong: #CBD5E1;
      --text-main: #0F172A;
      --text-secondary: #475569;
      --text-muted: #526075;
      --primary: __PRIMARY_COLOR__;
      --primary-hover: __PRIMARY_HOVER__;
      --primary-light: __PRIMARY_LIGHT__;
      --success: #15803D;
      --success-bg: #DCFCE7;
      --warning: #B45309;
      --warning-bg: #FEF3C7;
      --danger: #B91C1C;
      --danger-bg: #FEE2E2;
      --info: #0369A1;
      --info-bg: #E0F2FE;
      --radius-sm: 6px;
      --radius-md: 10px;
      --radius-lg: 12px;
      --text-heading: 18px;
      --text-body: 14px;
      --text-sm: 13px;
      --shadow-xs: 0 1px 2px rgba(15, 23, 42, 0.04);
      --shadow-sm: 0 6px 22px -8px rgba(15, 23, 42, 0.08), 0 2px 6px -2px rgba(15, 23, 42, 0.04);
      --shadow-lg: 0 14px 32px -6px rgba(15, 23, 42, 0.14), 0 6px 12px -4px rgba(15, 23, 42, 0.06);
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    body {
      font-family: -apple-system, BlinkMacSystemFont, "Inter", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
      background-color: var(--bg);
      color: var(--text-main);
      font-size: var(--text-body);
      line-height: 1.55;
      -webkit-font-smoothing: antialiased;
    }

    .num {
      font-variant-numeric: tabular-nums;
      font-feature-settings: "tnum";
    }

    /* 整体单栏居中高呼吸感 SaaS 骨架 (融合 gemini-frontend-design Masthead 范式) */
    .app-shell {
      display: flex;
      flex-direction: column;
      min-height: 100vh;
    }

    /* 顶部单行 Masthead 导航栏 */
    .sidebar {
      position: sticky;
      top: 0;
      z-index: 30;
      background: rgba(255, 255, 255, 0.94);
      backdrop-filter: blur(8px);
      border-bottom: 1px solid var(--border);
      width: 100%;
    }

    .masthead-inner {
      max-width: 1400px;
      margin: 0 auto;
      padding: 0 28px;
      min-height: 60px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 20px;
    }

    .brand-header {
      flex-shrink: 0;
    }

    .brand-logo-row {
      display: flex;
      align-items: center;
      gap: 10px;
    }

    .brand-icon {
      width: 32px;
      height: 32px;
      border-radius: 8px;
      background: linear-gradient(135deg, var(--primary) 0%, var(--primary-hover) 100%);
      color: #FFFFFF;
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 700;
      font-size: var(--text-body);
      box-shadow: 0 2px 8px color-mix(in srgb, var(--primary) 28%, transparent);
      flex-shrink: 0;
    }

    .brand-title {
      font-size: var(--text-heading);
      font-weight: 700;
      color: var(--text-main);
      letter-spacing: -0.025em;
      white-space: nowrap;
    }

    .brand-sub {
      display: none;
    }

    .nav-list {
      list-style: none;
      display: flex;
      align-items: center;
      gap: 4px;
      flex: 1;
      justify-content: center;
      overflow-x: auto;
      scrollbar-width: none;
    }

    .nav-list::-webkit-scrollbar {
      display: none;
    }

    .nav-item {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 7px 13px;
      border: none;
      background: transparent;
      border-radius: 7px;
      color: var(--text-secondary);
      font-size: var(--text-body);
      font-weight: 500;
      cursor: pointer;
      white-space: nowrap;
      transition: background-color 0.16s cubic-bezier(0.22, 1, 0.36, 1), color 0.16s cubic-bezier(0.22, 1, 0.36, 1);
    }

    .nav-item:hover {
      background: var(--surface-hover);
      color: var(--text-main);
    }

    .nav-item.active {
      background: var(--primary-light);
      color: var(--primary);
      font-weight: 600;
    }

    .nav-item-left {
      display: flex;
      align-items: center;
      gap: 6px;
    }

    .nav-badge {
      font-size: var(--text-sm);
      font-weight: 600;
      color: var(--text-muted);
      white-space: nowrap;
      flex-shrink: 0;
    }

    .nav-badge:empty {
      display: none;
    }

    .nav-item.active .nav-badge {
      color: var(--primary);
    }

    .nav-badge.warn {
      color: var(--warning);
    }

    .account-menu-wrap {
      position: relative;
      flex-shrink: 0;
    }

    .account-trigger {
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 5px 8px;
      border: 1px solid transparent;
      border-radius: var(--radius-sm);
      background: transparent;
      cursor: pointer;
      text-align: left;
      transition: background-color 0.16s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.16s cubic-bezier(0.22, 1, 0.36, 1);
    }

    .account-trigger:hover {
      background: var(--surface-hover);
      border-color: var(--border);
    }

    .account-avatar {
      width: 30px;
      height: 30px;
      border-radius: 50%;
      background: var(--primary-light);
      color: var(--primary);
      font-weight: 700;
      font-size: var(--text-sm);
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }

    .account-meta {
      min-width: 0;
      max-width: 140px;
    }

    .role-pill-current {
      display: block;
      font-size: var(--text-sm);
      font-weight: 600;
      color: var(--text-main);
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .role-pill-label {
      display: block;
      font-size: var(--text-sm);
      color: var(--text-muted);
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .account-popover {
      position: absolute;
      right: 0;
      top: 48px;
      width: 240px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      box-shadow: var(--shadow-lg);
      padding: 10px;
      z-index: 40;
      display: none;
    }

    .account-popover.open {
      display: block;
    }

    .account-popover-title {
      font-size: var(--text-sm);
      font-weight: 600;
      color: var(--text-muted);
      padding: 4px 8px 8px;
    }

    .account-option {
      display: block;
      width: 100%;
      text-align: left;
      padding: 8px 10px;
      border: none;
      background: transparent;
      border-radius: var(--radius-sm);
      font-size: var(--text-sm);
      color: var(--text-main);
      cursor: pointer;
    }

    .account-option:hover {
      background: var(--surface-hover);
    }

    .account-option.active {
      background: var(--primary-light);
      color: var(--primary);
      font-weight: 600;
    }

    .account-divider {
      height: 1px;
      background: var(--border);
      margin: 6px 0;
    }

    /* 居中主工作区容器 */
    .main-area {
      flex: 1;
      display: flex;
      flex-direction: column;
      min-width: 0;
      max-width: 1400px;
      width: 100%;
      margin: 0 auto;
      padding: 22px 28px 52px;
    }

    /* 工作区上下文标题与筛选行 */
    .topbar {
      padding: 0 0 18px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }

    .topbar-left {
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: nowrap;
      min-width: 0;
    }

    .page-heading {
      font-size: 20px;
      font-weight: 700;
      color: var(--text-main);
      white-space: nowrap;
      letter-spacing: -0.025em;
    }

    .control-group {
      display: flex;
      align-items: center;
      gap: 6px;
    }

    .control-label {
      font-size: var(--text-sm);
      color: var(--text-secondary);
      font-weight: 500;
      white-space: nowrap;
    }

    .select-input, .text-input {
      height: 34px;
      padding: 0 10px;
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      background: var(--surface);
      color: var(--text-main);
      font-size: var(--text-sm);
      outline: none;
      max-width: 220px;
      transition: border-color 0.15s cubic-bezier(0.22, 1, 0.36, 1);
    }

    .select-input:focus, .text-input:focus {
      border-color: var(--primary);
      box-shadow: 0 0 0 3px color-mix(in srgb, var(--primary) 16%, transparent);
    }

    button:focus-visible, select:focus-visible, input:focus-visible {
      outline: 2px solid var(--primary);
      outline-offset: 2px;
    }

    .search-input {
      width: 185px;
    }

    .topbar-right {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: nowrap;
      flex-shrink: 0;
    }

    /* 通用按钮体系 */
    .btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      height: 34px;
      padding: 0 13px;
      border-radius: var(--radius-sm);
      font-size: 13px;
      font-weight: 500;
      cursor: pointer;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text-main);
      transition: background-color 0.16s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.16s cubic-bezier(0.22, 1, 0.36, 1), color 0.16s cubic-bezier(0.22, 1, 0.36, 1);
      white-space: nowrap;
    }

    .btn:hover {
      background: var(--surface-hover);
      border-color: var(--border-strong);
    }

    .btn-primary {
      background: var(--primary);
      border-color: var(--primary);
      color: #FFFFFF;
    }

    .btn-primary:hover {
      background: var(--primary-hover);
      border-color: var(--primary-hover);
    }

    .btn-success {
      background: var(--success);
      border-color: var(--success);
      color: #FFFFFF;
    }

    .btn-success:hover {
      opacity: 0.92;
    }

    .btn-danger-outline {
      color: var(--danger);
      border-color: #FECACA;
      background: #FFF5F5;
    }

    .btn-danger-outline:hover {
      background: var(--danger-bg);
    }

    .btn-xs {
      height: 28px;
      padding: 0 10px;
      font-size: var(--text-sm);
      border-radius: 5px;
    }

    /* 内容容器 */
    .workspace-body {
      padding: 0;
      width: 100%;
    }

    /* 一体化无重框 Hairline 指标带（Whitespace + 1px 竖线分割） */
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-lg);
      margin-bottom: 22px;
      overflow: hidden;
    }

    .kpi-card {
      padding: 20px 22px;
      position: relative;
      transition: background-color 0.16s cubic-bezier(0.22, 1, 0.36, 1);
    }

    .kpi-card + .kpi-card::before {
      content: "";
      position: absolute;
      left: 0;
      top: 18px;
      bottom: 18px;
      width: 1px;
      background: var(--border);
    }

    .kpi-card:hover {
      background: var(--surface-subtle);
    }

    .kpi-label {
      font-size: var(--text-sm);
      color: var(--text-secondary);
      font-weight: 500;
      display: flex;
      align-items: center;
      justify-content: space-between;
    }

    .kpi-value {
      font-size: 26px;
      font-weight: 700;
      color: var(--text-main);
      margin: 8px 0 6px;
      letter-spacing: -0.03em;
      line-height: 1.15;
    }

    .kpi-sub {
      font-size: var(--text-sm);
      color: var(--text-muted);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
    }

    /* 通用白底卡片（品牌竖条锚点 + 轻弥散双层阴影） */
    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-lg);
      box-shadow: var(--shadow-sm);
      margin-bottom: 22px;
      overflow: hidden;
      transition: border-color 0.18s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.18s cubic-bezier(0.22, 1, 0.36, 1);
    }

    .card:hover {
      border-color: var(--border-strong);
    }

    .card-header {
      padding: 16px 22px;
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
    }

    .card-title-group {
      display: flex;
      flex-direction: column;
      gap: 2px;
    }

    .card-title {
      font-size: var(--text-heading);
      font-weight: 600;
      letter-spacing: -0.02em;
      color: var(--text-main);
      display: inline-flex;
      align-items: center;
      gap: 9px;
    }

    .card-title::before {
      content: "";
      width: 3px;
      height: 14px;
      border-radius: 999px;
      background: var(--border-strong);
      flex-shrink: 0;
    }

    .visual-stage .card-title::before {
      background: var(--primary);
    }

    .card-subtitle {
      font-size: var(--text-sm);
      color: var(--text-muted);
    }

    .card-body {
      padding: 20px 22px;
    }

    .grid-2 {
      display: grid;
      grid-template-columns: 1.35fr 1fr;
      gap: 16px;
      margin-bottom: 18px;
    }

    /* 二级頁签切换栏 */
    .subtab-bar {
      display: inline-flex;
      background: #E2E8F0;
      padding: 3px;
      border-radius: 8px;
      margin-bottom: 16px;
      gap: 3px;
    }

    .subtab-btn {
      border: none;
      background: transparent;
      padding: 7px 15px;
      border-radius: 6px;
      font-size: var(--text-sm);
      font-weight: 500;
      color: var(--text-secondary);
      cursor: pointer;
      transition: background-color 0.16s cubic-bezier(0.22, 1, 0.36, 1), color 0.16s cubic-bezier(0.22, 1, 0.36, 1);
    }

    .subtab-btn.active {
      background: var(--surface);
      color: var(--primary);
      font-weight: 600;
      box-shadow: var(--shadow-xs);
    }

    /* 连通式分段控制器 (Segmented Control，替代独立边框按钮墙) */
    .filter-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
      margin-bottom: 14px;
    }

    .chip-group, .segmented {
      display: inline-flex;
      align-items: center;
      background: #EEF2F6;
      padding: 3px;
      border-radius: 8px;
      gap: 2px;
      flex-wrap: wrap;
    }

    .filter-chip, .segmented-btn {
      border: none;
      background: transparent;
      color: var(--text-secondary);
      padding: 5px 12px;
      border-radius: 6px;
      font-size: var(--text-sm);
      font-weight: 500;
      cursor: pointer;
      transition: background-color 0.15s cubic-bezier(0.22, 1, 0.36, 1), color 0.15s cubic-bezier(0.22, 1, 0.36, 1);
      white-space: nowrap;
    }

    .filter-chip:hover, .segmented-btn:hover {
      color: var(--text-main);
    }

    .filter-chip.active, .segmented-btn.active {
      background: var(--surface);
      color: var(--primary);
      font-weight: 600;
      box-shadow: var(--shadow-xs);
    }

    /* 语义状态标签（仅限数据表状态列使用） */
    .badge {
      display: inline-flex;
      align-items: center;
      padding: 2px 9px;
      border-radius: 999px;
      font-size: var(--text-sm);
      font-weight: 600;
      white-space: nowrap;
    }

    .badge-success { background: var(--success-bg); color: var(--success); }
    .badge-warning { background: var(--warning-bg); color: var(--warning); }
    .badge-danger { background: var(--danger-bg); color: var(--danger); }
    .badge-info { background: var(--info-bg); color: var(--info); }
    .badge-neutral { background: #F1F5F9; color: #475569; }
    .badge-indigo { background: var(--primary-light); color: var(--primary); }

    /* 数据表格 */
    .table-wrap {
      width: 100%;
      overflow-x: auto;
    }

    table.data-table {
      width: 100%;
      border-collapse: collapse;
      text-align: left;
      font-size: 13px;
    }

    table.data-table th {
      background: var(--surface-subtle);
      color: var(--text-secondary);
      font-weight: 600;
      font-size: var(--text-sm);
      padding: 10px 12px;
      border-bottom: 1px solid var(--border);
      white-space: nowrap;
    }

    table.data-table td {
      padding: 11px 12px;
      border-bottom: 1px solid var(--border);
      color: var(--text-main);
      vertical-align: middle;
    }

    table.data-table tbody tr:hover {
      background-color: #F8FAFC;
    }

    table.data-table tbody tr.clickable-row {
      cursor: pointer;
    }

    .svg-interactive {
      cursor: pointer;
      transition: opacity 0.15s cubic-bezier(0.22, 1, 0.36, 1);
    }

    .svg-interactive:hover {
      opacity: 0.82;
    }

    .cell-muted {
      color: var(--text-muted);
      font-size: var(--text-sm);
    }

    .highlight-risk {
      background: #FEE2E2;
      color: #B91C1C;
      padding: 1px 5px;
      border-radius: 4px;
      font-weight: 600;
    }

    .empty-state {
      padding: 36px 16px;
      text-align: center;
      color: var(--text-muted);
    }

    .empty-state-title {
      font-size: var(--text-body);
      font-weight: 600;
      color: var(--text-main);
      margin-bottom: 6px;
    }

    /* 侧滑详情抽屉 (Drawer) */
    .drawer-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(15, 23, 42, 0.35);
      z-index: 50;
      display: none;
      justify-content: flex-end;
    }

    .drawer-backdrop.open {
      display: flex;
    }

    .drawer-panel {
      width: 580px;
      max-width: 92vw;
      background: var(--surface);
      height: 100vh;
      box-shadow: var(--shadow-lg);
      display: flex;
      flex-direction: column;
      border-left: 1px solid var(--border);
    }

    .drawer-header {
      padding: 16px 20px;
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
    }

    .drawer-title {
      font-size: var(--text-heading);
      font-weight: 700;
      color: var(--text-main);
      letter-spacing: -0.02em;
    }

    .drawer-body {
      padding: 20px;
      overflow-y: auto;
      flex: 1;
    }

    .drawer-footer {
      padding: 14px 20px;
      border-top: 1px solid var(--border);
      background: var(--surface-subtle);
      display: flex;
      justify-content: flex-end;
      gap: 10px;
    }

    .kv-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 12px;
      background: var(--surface-subtle);
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      padding: 14px;
      margin-bottom: 16px;
    }

    .kv-item-label {
      font-size: var(--text-sm);
      color: var(--text-muted);
    }

    .kv-item-val {
      font-size: var(--text-body);
      font-weight: 600;
      color: var(--text-main);
      margin-top: 2px;
    }

    /* 模态弹窗 (Modal) */
    .modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(15, 23, 42, 0.4);
      z-index: 60;
      display: none;
      align-items: center;
      justify-content: center;
      padding: 20px;
    }

    .modal-backdrop.open {
      display: flex;
    }

    .modal-card {
      width: 520px;
      max-width: 95vw;
      background: var(--surface);
      border-radius: var(--radius-lg);
      box-shadow: var(--shadow-lg);
      border: 1px solid var(--border);
      overflow: hidden;
    }

    .form-row {
      margin-bottom: 14px;
    }

    .form-row label {
      display: block;
      font-size: var(--text-sm);
      font-weight: 600;
      color: var(--text-secondary);
      margin-bottom: 5px;
    }

    .form-row input, .form-row select, .form-row textarea {
      width: 100%;
      padding: 8px 11px;
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      font-size: 13px;
      font-family: inherit;
    }

    /* 顶部轻提示 Toast */
    .toast-container {
      position: fixed;
      bottom: 24px;
      right: 24px;
      z-index: 80;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }

    .toast-msg {
      background: #0F172A;
      color: #FFFFFF;
      padding: 11px 16px;
      border-radius: 8px;
      font-size: 13px;
      box-shadow: var(--shadow-lg);
      display: flex;
      align-items: center;
      gap: 8px;
      max-width: 420px;
    }

    .mobile-menu-btn {
      display: none;
    }

    .pagination-bar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 12px 18px;
      border-top: 1px solid var(--border);
      background: var(--surface-subtle);
      font-size: var(--text-sm);
      color: var(--text-secondary);
      flex-wrap: wrap;
      gap: 10px;
    }

    .pagination-controls {
      display: flex;
      align-items: center;
      gap: 6px;
    }

    .svg-chart-wrap {
      width: 100%;
      overflow-x: auto;
      position: relative;
    }

    .source-compare-box {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 14px;
      margin-bottom: 14px;
    }

    .source-raw-panel {
      background: #F8FAFC;
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 12px 14px;
      font-size: var(--text-sm);
      line-height: 1.65;
      color: var(--text-secondary);
    }

    .btn-locked {
      opacity: 0.48;
      cursor: not-allowed;
      background: var(--surface-subtle);
      color: var(--text-muted);
    }

    /* 抽屉无边框分段区块（零 card-in-card 嵌套） */
    .drawer-section {
      border-top: 1px solid var(--border);
      padding-top: 16px;
      margin-top: 16px;
    }

    .drawer-section-title {
      font-size: var(--text-body);
      font-weight: 700;
      color: var(--text-main);
      margin-bottom: 10px;
    }

    .chart-grid-2 {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 16px;
      margin-bottom: 18px;
    }

    /* 全景业务流水线视觉舞台 (Visual Stage - 呼应标杆悬浮卡片+虚线锚点美学) */
    .visual-stage {
      position: relative;
      background: radial-gradient(circle at 1px 1px, #E2E8F0 1px, transparent 0) 0 0 / 22px 22px, linear-gradient(180deg, #F8FAFC 0%, #FFFFFF 100%);
      border: 1px solid var(--border);
      border-radius: var(--radius-lg);
      box-shadow: var(--shadow-sm);
      padding: 20px 22px;
      margin-bottom: 22px;
      overflow: hidden;
    }

    .visual-stage-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 8px 12px;
      margin-bottom: 18px;
    }

    .visual-stage-nodes {
      position: relative;
      display: grid;
      grid-template-columns: repeat(5, minmax(0, 1fr));
      gap: 14px;
      z-index: 2;
    }

    .visual-stage-nodes.cols-4 {
      grid-template-columns: repeat(4, minmax(0, 1fr));
    }

    .stage-node-card {
      position: relative;
      background: rgba(255, 255, 255, 0.94);
      backdrop-filter: blur(8px);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 14px 16px;
      box-shadow: 0 4px 16px -6px rgba(15, 23, 42, 0.08);
      cursor: pointer;
      text-align: left;
      transition: transform 0.18s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.18s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.18s cubic-bezier(0.22, 1, 0.36, 1);
    }

    .stage-node-card:hover {
      transform: translateY(-2px);
      border-color: var(--primary);
      box-shadow: 0 10px 24px -8px color-mix(in srgb, var(--primary) 24%, transparent);
    }

    .stage-node-top {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      margin-bottom: 8px;
    }

    .stage-node-step {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      font-size: var(--text-sm);
      font-weight: 600;
      color: var(--text-secondary);
    }

    .stage-node-dot {
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: #CBD5E1;
      flex-shrink: 0;
    }

    .stage-node-dot.focus {
      background: var(--primary);
      box-shadow: 0 0 0 3px var(--primary-light);
    }

    .stage-node-dot.warn {
      background: var(--warning);
      box-shadow: 0 0 0 3px var(--warning-bg);
    }

    .stage-node-val {
      font-size: 20px;
      font-weight: 700;
      color: var(--text-main);
      letter-spacing: -0.02em;
      margin-bottom: 4px;
    }

    .stage-node-meta {
      font-size: var(--text-sm);
      color: var(--text-muted);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .stage-connector {
      width: 100%;
      height: 22px;
      display: block;
      margin-bottom: -8px;
    }

    .chart-grid-bento {
      display: grid;
      grid-template-columns: 1.42fr 1fr;
      gap: 18px;
      margin-bottom: 22px;
    }

    @keyframes panelFadeIn {
      from { opacity: 0; transform: translateY(4px); }
      to { opacity: 1; transform: translateY(0); }
    }

    .module-enter {
      animation: panelFadeIn 0.18s cubic-bezier(0.22, 1, 0.36, 1);
    }

    /* 毛玻璃图表浮动提示框 (Floating Tooltip) */
    .chart-tooltip {
      position: fixed;
      z-index: 90;
      pointer-events: none;
      display: none;
      min-width: 150px;
      max-width: 260px;
      padding: 10px 12px;
      border-radius: 9px;
      background: rgba(15, 23, 42, 0.90);
      backdrop-filter: blur(10px);
      border: 1px solid rgba(255, 255, 255, 0.12);
      box-shadow: 0 12px 28px -6px rgba(15, 23, 42, 0.32);
      color: #F8FAFC;
      font-size: var(--text-sm);
    }

    .chart-tooltip-title {
      color: #CBD5E1;
      font-size: var(--text-sm);
      margin-bottom: 3px;
    }

    .chart-tooltip-val {
      font-size: 16px;
      font-weight: 700;
      color: #FFFFFF;
      line-height: 1.3;
    }

    .chart-tooltip-meta {
      color: #94A3B8;
      font-size: var(--text-sm);
      margin-top: 3px;
    }

    /* Cmd+K 全局快捷命令面板 */
    .cmd-backdrop {
      position: fixed;
      inset: 0;
      z-index: 80;
      background: rgba(15, 23, 42, 0.42);
      backdrop-filter: blur(3px);
      display: none;
      align-items: flex-start;
      justify-content: center;
      padding-top: 10vh;
    }

    .cmd-backdrop.open {
      display: flex;
    }

    .cmd-card {
      width: 580px;
      max-width: calc(100vw - 28px);
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-lg);
      box-shadow: var(--shadow-lg);
      overflow: hidden;
    }

    .cmd-input-row {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 14px 16px;
      border-bottom: 1px solid var(--border);
    }

    .cmd-input {
      flex: 1;
      border: none;
      outline: none;
      background: transparent;
      font-size: var(--text-body);
      color: var(--text-main);
    }

    .cmd-list {
      max-height: 360px;
      overflow-y: auto;
      padding: 8px;
    }

    .cmd-group-label {
      font-size: var(--text-sm);
      font-weight: 600;
      color: var(--text-muted);
      padding: 6px 10px 4px;
    }

    .cmd-item {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      width: 100%;
      padding: 9px 12px;
      border: none;
      border-radius: var(--radius-sm);
      background: transparent;
      color: var(--text-main);
      font-size: var(--text-body);
      text-align: left;
      cursor: pointer;
      transition: background-color 0.12s cubic-bezier(0.22, 1, 0.36, 1);
    }

    .cmd-item:hover, .cmd-item.selected {
      background: var(--primary-light);
      color: var(--primary);
    }

    .cmd-item-sub {
      font-size: var(--text-sm);
      color: var(--text-muted);
      flex-shrink: 0;
    }

    .kpi-top-row {
      display: flex;
      align-items: flex-end;
      justify-content: space-between;
      gap: 10px;
    }

    .table-cell-ellipsis {
      max-width: 210px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        transition-duration: 0.01ms !important;
        animation-duration: 0.01ms !important;
      }
    }

    @media (max-width: 1100px) {
      .masthead-inner {
        padding: 10px 16px;
        flex-wrap: wrap;
        gap: 10px;
      }
      .nav-list {
        order: 3;
        flex: 0 0 100%;
        width: 100%;
        justify-content: flex-start;
        padding-bottom: 2px;
      }
      .main-area {
        padding: 18px 16px 40px;
      }
      .kpi-grid, .collector-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
      }
      .kpi-card:nth-child(3)::before {
        display: none;
      }
      .kpi-card:nth-child(n+3) {
        border-top: 1px solid var(--border);
      }
      .grid-2, .chart-grid-2, .chart-grid-bento, .source-compare-box {
        grid-template-columns: 1fr;
      }
      .visual-stage-nodes, .visual-stage-nodes.cols-4 {
        grid-template-columns: repeat(2, minmax(0, 1fr));
      }
      .stage-connector {
        display: none;
      }
      .topbar {
        flex-wrap: wrap;
        gap: 10px;
      }
      .topbar-left {
        flex-wrap: wrap;
        width: 100%;
      }
      .topbar-right {
        width: 100%;
        justify-content: flex-start;
      }
      .search-input {
        flex: 1;
        min-width: 140px;
        width: auto;
      }
    }

    @media (max-width: 640px) {
      .main-area, .card, .kpi-grid {
        min-width: 0;
        max-width: 100%;
      }
      .main-area {
        padding: 14px 12px 28px;
      }
      .account-meta {
        display: none;
      }
      .brand-title {
        font-size: var(--text-body);
        max-width: 210px;
        overflow: hidden;
        text-overflow: ellipsis;
      }
      .topbar-left .control-group {
        flex: 1 1 100%;
        width: 100%;
      }
      .topbar-left .select-input, .topbar-left .search-input {
        width: 100%;
        max-width: 100%;
      }
      .topbar-right {
        flex-wrap: wrap;
        justify-content: flex-start;
      }
      .card-header {
        flex-wrap: wrap;
        gap: 8px;
        padding: 14px 16px;
      }
      .card-body {
        padding: 16px;
      }
      .segmented {
        max-width: 100%;
        overflow-x: auto;
      }
      .kpi-grid, .collector-grid, .kv-grid, .visual-stage-nodes, .visual-stage-nodes.cols-4 {
        grid-template-columns: 1fr;
      }
      .kpi-card + .kpi-card::before {
        display: none;
      }
      .kpi-card + .kpi-card {
        border-top: 1px solid var(--border);
      }
      .select-input, .text-input {
        max-width: 100%;
      }
      .drawer-panel {
        width: 100vw;
        max-width: 100vw;
      }
      .pagination-bar {
        flex-direction: column;
        align-items: flex-start;
        gap: 8px;
      }
    }
  </style>
</head>
<body>
  <div class="app-shell">
    <!-- 顶部单行 Masthead 导航栏 (融合 gemini-frontend-design 空间呼吸感) -->
    <header class="sidebar" id="appSidebar">
      <div class="masthead-inner">
        <div class="brand-header">
          <div class="brand-logo-row">
            <div class="brand-icon" id="brandIcon">业</div>
            <div>
              <div class="brand-title" id="brandTitle">__SYSTEM_TITLE__</div>
              <div class="brand-sub" id="brandSub">智能业务工作台</div>
            </div>
          </div>
        </div>

        <ul class="nav-list" id="sidebarNav"></ul>

        <!-- 右上角账号区（角色切换与工作区重置收拢于弹出菜单） -->
        <div class="account-menu-wrap">
          <div class="account-popover" id="accountPopover"></div>
          <button class="account-trigger" onclick="toggleAccountPopover(event)">
            <div class="account-avatar" id="accountAvatar">管</div>
            <div class="account-meta">
              <span class="role-pill-current" id="sidebarRoleName">张建华</span>
              <span class="role-pill-label" id="sidebarRoleDesc">数据中心管理员</span>
            </div>
            <span style="color:var(--text-muted);font-size:13px">⌄</span>
          </button>
        </div>
      </div>
    </header>

    <!-- 居中主工作区 -->
    <div class="main-area">
      <!-- 页面上下文标题与筛选行 -->
      <div class="topbar">
        <div class="topbar-left">
          <h1 class="page-heading" id="currentModuleTitle">工作台总览</h1>
          <div class="control-group">
            <select id="globalProjectSelect" class="select-input" onchange="handleProjectChange(this.value)">
              <option value="ALL">全部获准项目</option>
            </select>
          </div>
          <div class="control-group" style="position:relative">
            <input
              type="text"
              id="globalSearchInput"
              class="text-input search-input"
              style="padding-right:26px"
              placeholder="搜索单号 / 名称 / 负责人..."
              oninput="handleSearchInputDebounced(this.value)"
            />
            <button
              type="button"
              id="clearSearchBtn"
              aria-label="清空搜索"
              onclick="clearGlobalSearch()"
              style="display:none;position:absolute;right:6px;border:none;background:transparent;color:var(--text-muted);cursor:pointer;font-size:13px;padding:2px 4px"
            >✕</button>
          </div>
        </div>

        <div class="topbar-right">
          <button class="btn" id="cmdKBtn" onclick="openCmdPalette()" title="快捷命令面板 (⌘K / Ctrl+K)" style="gap:6px;color:var(--text-secondary)">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
            <span>快捷跳转</span>
            <kbd style="font-family:inherit;font-size:var(--text-sm);color:var(--text-muted);background:var(--surface-hover);padding:0 5px;border-radius:4px;border:1px solid var(--border)">⌘K</kbd>
          </button>
          <button class="btn" id="exportCsvBtn" onclick="exportCurrentViewCsv()" style="gap:6px">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
            <span>导出明细 CSV</span>
          </button>
        </div>
      </div>

      <!-- 主内容渲染容器（直接进入业务画布） -->
      <main class="workspace-body">
        <div id="moduleViewport"></div>
      </main>
    </div>
  </div>

  <!-- 侧滑详情抽屉 (用于查看清洗字段映射、通话转写详情、双向对账凭证、尽调评估报告) -->
  <div class="drawer-backdrop" id="detailDrawerBackdrop" onclick="handleBackdropClick(event, 'detailDrawerBackdrop')">
    <div class="drawer-panel" onclick="event.stopPropagation()">
      <div class="drawer-header">
        <div class="drawer-title" id="drawerTitle">详情查阅</div>
        <button class="btn btn-xs" onclick="closeDrawer()">✕ 关闭</button>
      </div>
      <div class="drawer-body" id="drawerBody"></div>
      <div class="drawer-footer" id="drawerFooter">
        <button class="btn" onclick="closeDrawer()">关闭窗口</button>
      </div>
    </div>
  </div>

  <!-- 模态弹窗 (用于登记新资料批次、新增规则版本配置) -->
  <div class="modal-backdrop" id="actionModalBackdrop" onclick="handleBackdropClick(event, 'actionModalBackdrop')">
    <div class="modal-card" onclick="event.stopPropagation()">
      <div class="drawer-header">
        <div class="drawer-title" id="modalTitle">新增操作</div>
        <button class="btn btn-xs" onclick="closeModal()">✕</button>
      </div>
      <div class="drawer-body" id="modalBody"></div>
      <div class="drawer-footer" id="modalFooter"></div>
    </div>
  </div>

  <!-- 轻提示容器 -->
  <div class="toast-container" id="toastContainer"></div>

  <!-- 全局毛玻璃图表 Floating Tooltip 与 Cmd+K 命令面板 -->
  <div class="chart-tooltip" id="chartTooltip">
    <div class="chart-tooltip-title" id="ttTitle"></div>
    <div class="chart-tooltip-val num" id="ttVal"></div>
    <div class="chart-tooltip-meta" id="ttMeta"></div>
  </div>

  <div class="cmd-backdrop" id="cmdPaletteBackdrop" onclick="handleBackdropClick(event, 'cmdPaletteBackdrop')">
    <div class="cmd-card" role="dialog" aria-modal="true" aria-label="快捷命令面板">
      <div class="cmd-input-row">
        <span style="color:var(--text-muted);display:inline-flex">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
        </span>
        <input type="text" id="cmdPaletteInput" class="cmd-input" placeholder="输入模块名称、专案、角色、案件号或债务人快速跳转..." oninput="filterCmdPalette(this.value)" onkeydown="handleCmdInputKeydown(event)" />
        <button class="btn btn-xs" onclick="closeCmdPalette()">ESC</button>
      </div>
      <div class="cmd-list" id="cmdPaletteList"></div>
    </div>
  </div>

  <!-- 引入种子数据脚本 -->
  <script src="demo_data.js"></script>
  <script>
    // =========================================================================
    // 状态管理、动态 Schema 驱动与真联动计算引擎 (v3.1.0)
    // =========================================================================
    const SCHEMA_VERSION = "3.1.0";

    // 统一轻量化线性 SVG 图标集（16px Lucide 风格，彻底取代系统 Emoji）
    const ICONS = {
      overview: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect width="7" height="9" x="3" y="3" rx="1"/><rect width="7" height="5" x="14" y="3" rx="1"/><rect width="7" height="9" x="14" y="12" rx="1"/><rect width="7" height="5" x="3" y="16" rx="1"/></svg>',
      inbox: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 16 12 14 15 10 15 8 12 2 12"/><path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/></svg>',
      scale: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="m16 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="m2 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="M7 21h10"/><path d="M12 3v18"/><path d="M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2"/></svg>',
      shield: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10"/><path d="m9 12 2 2 4-4"/></svg>',
      receipt: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 2v20l2-1 2 1 2-1 2 1 2-1 2 1 2-1 2 1V2l-2 1-2-1-2 1-2-1-2 1-2-1-2 1Z"/><path d="M16 8h-6a2 2 0 1 0 0 4h4a2 2 0 1 1 0 4H8"/><path d="M12 17.5v-11"/></svg>',
      chart: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-3 3"/></svg>',
      archive: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect width="20" height="5" x="2" y="3" rx="1"/><path d="M4 8v11a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8"/><path d="M10 12h4"/></svg>',
      alert: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>',
      file: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/><polyline points="14 2 14 8 20 8"/></svg>',
      sliders: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><line x1="4" x2="4" y1="21" y2="14"/><line x1="4" x2="4" y1="10" y2="3"/><line x1="12" x2="12" y1="21" y2="12"/><line x1="12" x2="12" y1="8" y2="3"/><line x1="20" x2="20" y1="21" y2="16"/><line x1="20" x2="20" y1="12" y2="3"/><line x1="2" x2="6" y1="14" y2="14"/><line x1="10" x2="14" y1="8" y2="8"/><line x1="18" x2="22" y1="16" y2="16"/></svg>',
      search: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>'
    };

    const COLLECTION_MODULES = [
      { key: "overview", label: "工作台", icon: ICONS.overview, title: "工作台总览" },
      { key: "ingestion", label: "资料入库", icon: ICONS.inbox, title: "多源资料入库与标准化清洗", badgeId: "badgeIngestion", badgeWarn: true },
      { key: "assignment", label: "分案与合规", icon: ICONS.scale, title: "案件准入、智能分案与合规复核", badgeId: "badgeAssignment", badgeWarn: true },
      { key: "reconciliation", label: "对账与风险", icon: ICONS.receipt, title: "财务双向对账核算与风险跟进", badgeId: "badgeReconciliation", badgeWarn: true },
      { key: "reports", label: "经营报表", icon: ICONS.chart, title: "多口径经营报表与发布中心", badgeId: "badgeReports" },
      { key: "archive", label: "历史尽调", icon: ICONS.archive, title: "历史数据留存、尽调匹配与规则配置" }
    ];

    let appState = {
      activeModule: "overview",
      selectedProjectId: "ALL",
      selectedRoleId: "admin",
      searchKeyword: "",
      pageSize: 15,
      overviewPage: 1,
      assignmentPage: 1,
      genericPage: 1,
      genericStatusFilter: "ALL",
      // 催收专业模块内部二级状态
      overviewCaseFilter: "ALL",
      overviewChartCaliber: "project_default",
      ingestionChannelFilter: "ALL",
      assignmentSubTab: "sandbox", // sandbox | compliance
      assignmentAdmissionFilter: "ALL",
      activeScheme: "A",
      customCapDelta: 0,
      complianceStatusFilter: "ALL",
      reconcileSubTab: "ledger", // ledger | risk
      reconcileCategoryFilter: "ALL",
      riskStatusFilter: "ALL",
      reportStageFilter: "ALL",
      reportCaliberOverride: "project_default",
      archiveSubTab: "history", // history | duediligence | rules
      historyQueryInput: "",
      historyAdoptVer: "monthly_final",
      historyCompareCaliber: "principal",
      historyQueryResult: "",
      data: null
    };

    function getStorageKey() {
      const seed = window.__DEMO_SEED_DATA__ || {};
      if (seed.ui_schema && seed.ui_schema.storage_key) {
        return seed.ui_schema.storage_key + "_v31";
      }
      const meta = seed.meta || {};
      const client = (meta.client_name || "enterprise").replace(/\s+/g, "_");
      const ind = meta.industry || "collection-datacenter";
      return "demo_state_" + client + "_" + ind + "_v31";
    }

    function isCollectionMode() {
      const d = appState.data || {};
      return !d.meta || d.meta.industry === "collection-datacenter";
    }

    function cloneDeep(obj) {
      return JSON.parse(JSON.stringify(obj));
    }

    function getNowTimeStr() {
      const now = new Date();
      const pad = function(n) { return n < 10 ? "0" + n : String(n); };
      return now.getFullYear() + "-" + pad(now.getMonth() + 1) + "-" + pad(now.getDate()) + " " + pad(now.getHours()) + ":" + pad(now.getMinutes());
    }

    function loadInitialState() {
      const seed = window.__DEMO_SEED_DATA__ || {};
      const key = getStorageKey();
      try {
        const cachedRaw = localStorage.getItem(key);
        if (cachedRaw) {
          const parsed = JSON.parse(cachedRaw);
          if (parsed && parsed.meta && (parsed.meta.schema_version === SCHEMA_VERSION || parsed.meta.schema_version === "3.0.0")) {
            appState.data = parsed;
            syncDerivedMetrics();
            return;
          }
        }
      } catch (err) {
        console.warn("读取本地缓存状态失败，使用默认种子数据：", err);
      }
      appState.data = cloneDeep(seed);
      syncDerivedMetrics();
    }

    function saveState() {
      syncDerivedMetrics();
      try {
        localStorage.setItem(getStorageKey(), JSON.stringify(appState.data));
      } catch (err) {
        console.warn("保存本地状态失败：", err);
      }
    }

    // 统一真联动聚合引擎：所有报表、坐席负荷与阻断开关均由基础明细实时计算
    function syncDerivedMetrics() {
      const d = appState.data;
      if (!d || !isCollectionMode()) return;

      const cases = d.cases || [];
      const recons = d.reconciliations || [];
      const reports = d.reports || [];
      const collectors = d.collectors || [];

      // 1. 实时同步坐席当前在手有效案件数
      collectors.forEach(function(col) {
        col.current_cases = cases.filter(function(c) {
          return c.assigned_collector === col.name && c.admission_status !== "硬性阻断";
        }).length;
      });

      // 2. 实时同步报表中心分子/分母与差异阻断状态
      reports.forEach(function(rp) {
        const subset = cases.filter(function(c) {
          return rp.project_id === "ALL" || c.project_id === rp.project_id;
        });
        let pSum = 0, tSum = 0, rSum = 0, pendSum = 0;
        subset.forEach(function(c) {
          pSum += Number(c.principal_amount || 0);
          tSum += Number(c.total_debt_amount || 0);
          rSum += Number(c.repaid_amount || 0);
          pendSum += Number(c.pending_reconcile_amount || 0);
        });
        rp.total_cases = subset.length;
        rp.principal_sum = Math.round(pSum * 100) / 100;
        rp.total_debt_sum = Math.round(tSum * 100) / 100;
        rp.confirmed_repaid_sum = Math.round(rSum * 100) / 100;
        rp.pending_repaid_sum = Math.round(pendSum * 100) / 100;

        // 检查项目是否存在未裁定的重大对账差异
        if (rp.project_id !== "ALL") {
          const pendingProjRecons = recons.filter(function(rc) {
            return rc.project_id === rp.project_id && rc.status === "待人工裁定" && Number(rc.diff_amount || 0) !== 0;
          });
          if (pendingProjRecons.length === 0 && rp.publish_status === "存在未决差异阻断") {
            rp.stage_status = "已核算终版(对账后)";
            rp.publish_status = "待主管审核";
            rp.publisher = "已完成对账核销，待主管签发";
          }
        }
      });
    }

    function showToast(message, type) {
      const container = document.getElementById("toastContainer");
      if (!container) return;
      while (container.children && container.children.length >= 3) {
        container.removeChild(container.firstChild);
      }
      const msgStr = String(message || "");
      const resolvedType = type || ((msgStr.indexOf("权限") !== -1 || msgStr.indexOf("拦截") !== -1 || msgStr.indexOf("失败") !== -1 || msgStr.indexOf("阻断") !== -1) ? "warning" : "success");
      const icon = resolvedType === "warning" ? "⚠️" : (resolvedType === "error" ? "❌" : "✅");
      const item = document.createElement("div");
      item.className = "toast-msg";
      if (resolvedType === "warning") item.style.borderLeft = "3px solid var(--warning)";
      else if (resolvedType === "error") item.style.borderLeft = "3px solid var(--danger)";
      item.innerHTML = "<span>" + icon + "</span><span>" + escapeHtml(msgStr) + "</span>";
      container.appendChild(item);
      setTimeout(function() {
        if (item.parentNode) item.parentNode.removeChild(item);
      }, 3200);
    }

    function renderEmptyTableRow(colSpan, descText) {
      return '<tr><td colspan="' + colSpan + '"><div class="empty-state">' +
        '<div class="empty-state-title">' + escapeHtml(descText || "暂无符合当前筛选条件的业务记录") + '</div>' +
        '<div style="margin-top:8px"><button class="btn btn-xs" onclick="resetTableFilters()">重置筛选与搜索</button></div>' +
      '</div></td></tr>';
    }

    function resetTableFilters() {
      appState.searchKeyword = "";
      appState.overviewCaseFilter = "ALL";
      appState.ingestionChannelFilter = "ALL";
      appState.assignmentAdmissionFilter = "ALL";
      appState.complianceStatusFilter = "ALL";
      appState.reconcileCategoryFilter = "ALL";
      appState.riskStatusFilter = "ALL";
      appState.reportStageFilter = "ALL";
      appState.genericStatusFilter = "ALL";
      appState.overviewPage = 1;
      appState.assignmentPage = 1;
      appState.genericPage = 1;
      const si = document.getElementById("globalSearchInput");
      if (si) si.value = "";
      const cb = document.getElementById("clearSearchBtn");
      if (cb) cb.style.display = "none";
      renderCurrentModule();
    }

    function escapeHtml(str) {
      if (str === null || str === undefined) return "";
      return String(str)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }

    function csvEscape(val) {
      const s = val === null || val === undefined ? "" : String(val);
      if (s.indexOf(",") !== -1 || s.indexOf('"') !== -1 || s.indexOf("\n") !== -1) {
        return '"' + s.replace(/"/g, '""') + '"';
      }
      return s;
    }

    function formatMoney(val) {
      const num = Number(val || 0);
      return "¥" + num.toLocaleString("zh-CN", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    }

    function formatWan(val) {
      const num = Number(val || 0) / 10000;
      return num.toLocaleString("zh-CN", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + " 万";
    }

    function toggleMobileSidebar() {
      const sb = document.getElementById("appSidebar");
      if (sb) sb.classList.toggle("mobile-open");
    }

    function getCurrentRole() {
      const roles = (appState.data && appState.data.roles) || [];
      return roles.find(function(r) { return r.role_id === appState.selectedRoleId; }) || roles[0] || {
        role_id: "admin",
        role_name: "系统管理员",
        permissions: ["all"],
        scope_desc: ""
      };
    }

    function hasPermission(permKey) {
      const role = getCurrentRole();
      const perms = role.permissions || [];
      return perms.indexOf("all") !== -1 || perms.indexOf(permKey) !== -1;
    }

    function matchesGlobalFilter(item) {
      if (appState.selectedProjectId !== "ALL" && item.project_id && item.project_id !== "ALL") {
        if (item.project_id !== appState.selectedProjectId) return false;
      }
      if (appState.selectedRoleId === "collector_agent") {
        if (item.assigned_collector && item.assigned_collector !== "王强") return false;
        if (item.collector_name && item.collector_name !== "王强") return false;
      }
      const kw = (appState.searchKeyword || "").trim().toLowerCase();
      if (!kw) return true;
      const text = JSON.stringify(item).toLowerCase();
      return text.indexOf(kw) !== -1;
    }

    // 动态读取当前行业主题主色，确保 SVG 图表与界面视觉统一
    function getThemePrimary() {
      try {
        const val = getComputedStyle(document.documentElement).getPropertyValue("--primary").trim();
        return val || "#1E40AF";
      } catch (e) {
        return "#1E40AF";
      }
    }

    // 全局图表毛玻璃 Floating Tooltip 控制器（零延迟且防视口越界）
    function showChartTooltip(evt, el) {
      const tip = document.getElementById("chartTooltip");
      if (!tip || !el) return;
      const title = el.getAttribute("data-tt-title") || "";
      const val = el.getAttribute("data-tt-val") || "";
      const meta = el.getAttribute("data-tt-meta") || "";
      document.getElementById("ttTitle").textContent = title;
      document.getElementById("ttVal").textContent = val;
      const metaEl = document.getElementById("ttMeta");
      metaEl.textContent = meta;
      metaEl.style.display = meta ? "block" : "none";
      tip.style.display = "block";
      moveChartTooltip(evt);
    }

    function moveChartTooltip(evt) {
      const tip = document.getElementById("chartTooltip");
      if (!tip || tip.style.display !== "block" || !evt) return;
      const pad = 14;
      const w = tip.offsetWidth || 180;
      const h = tip.offsetHeight || 70;
      let left = evt.clientX + pad;
      let top = evt.clientY - h - 10;
      if (left + w > window.innerWidth - 12) left = evt.clientX - w - pad;
      if (top < 12) top = evt.clientY + pad;
      tip.style.left = Math.max(8, left) + "px";
      tip.style.top = Math.max(8, top) + "px";
    }

    function hideChartTooltip() {
      const tip = document.getElementById("chartTooltip");
      if (tip) tip.style.display = "none";
    }

    // 通用原生 SVG 分组柱状图（渐变质感 + Floating Tooltip，零外部依赖）
    function renderSvgGroupedBarChart(items, labelA, labelB, isPercent) {
      if (!items || items.length === 0) return '<div class="cell-muted">暂无可展示的对比数据</div>';
      const primaryColor = getThemePrimary();
      const gradId = "gradBarPrimary_" + Math.random().toString(36).slice(2, 7);
      const gradGreenId = "gradBarGreen_" + Math.random().toString(36).slice(2, 7);
      const w = 600, h = 234, padL = 48, padR = 18, padT = 28, padB = 48;
      const plotW = w - padL - padR;
      const plotH = h - padT - padB;
      let maxVal = 0;
      items.forEach(function(it) {
        maxVal = Math.max(maxVal, Number(it.valA || 0), Number(it.valB || 0));
      });
      if (maxVal <= 0) maxVal = 10;
      maxVal = maxVal * 1.18;

      let svg = '<div class="svg-chart-wrap"><svg viewBox="0 0 ' + w + ' ' + h + '" style="width:100%;height:auto;max-height:245px;display:block">' +
        '<defs>' +
          '<linearGradient id="' + gradId + '" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="' + primaryColor + '" stop-opacity="0.82"/><stop offset="100%" stop-color="' + primaryColor + '" stop-opacity="0.52"/></linearGradient>' +
          '<linearGradient id="' + gradGreenId + '" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#CBD5E1" stop-opacity="0.9"/><stop offset="100%" stop-color="#E2E8F0" stop-opacity="0.7"/></linearGradient>' +
        '</defs>';
      // 图例（柔雾主色 + 极浅冷灰，克制不刺眼）
      svg += '<rect x="' + padL + '" y="6" width="10" height="10" rx="2" fill="' + primaryColor + '" fill-opacity="0.82" />' +
             '<text x="' + (padL + 15) + '" y="15" font-size="12" fill="#475569">' + escapeHtml(labelA) + '</text>' +
             '<rect x="' + (padL + 145) + '" y="6" width="10" height="10" rx="2" fill="#CBD5E1" />' +
             '<text x="' + (padL + 160) + '" y="15" font-size="12" fill="#475569">' + escapeHtml(labelB) + '</text>';

      // 横向网格线
      for (let g = 0; g <= 4; g++) {
        const y = padT + plotH - (plotH * g / 4);
        const tickVal = (maxVal * g / 4);
        const tickText = isPercent ? tickVal.toFixed(1) + "%" : (tickVal >= 10000 ? (tickVal / 10000).toFixed(0) + "万" : tickVal.toFixed(0));
        svg += '<line x1="' + padL + '" y1="' + y.toFixed(1) + '" x2="' + (w - padR) + '" y2="' + y.toFixed(1) + '" stroke="#E2E8F0" stroke-dasharray="3 3" />' +
               '<text x="' + (padL - 6) + '" y="' + (y + 4).toFixed(1) + '" text-anchor="end" font-size="11.5" fill="#526075">' + tickText + '</text>';
      }

      const groupW = plotW / items.length;
      const barW = Math.min(24, groupW * 0.28);
      items.forEach(function(it, idx) {
        const cx = padL + idx * groupW + groupW / 2;
        const hA = Math.max(2, (Number(it.valA || 0) / maxVal) * plotH);
        const hB = Math.max(2, (Number(it.valB || 0) / maxVal) * plotH);
        const yA = padT + plotH - hA;
        const yB = padT + plotH - hB;
        const txtA = isPercent ? Number(it.valA || 0).toFixed(1) + "%" : (it.valA >= 10000 ? (it.valA / 10000).toFixed(1) + "w" : Number(it.valA || 0).toFixed(0));
        const txtB = isPercent ? Number(it.valB || 0).toFixed(1) + "%" : (it.valB >= 10000 ? (it.valB / 10000).toFixed(1) + "w" : Number(it.valB || 0).toFixed(0));

        svg += '<rect class="svg-interactive" x="' + (cx - barW - 3).toFixed(1) + '" y="' + yA.toFixed(1) + '" width="' + barW.toFixed(1) + '" height="' + hA.toFixed(1) + '" rx="5" fill="url(#' + gradId + ')"' +
                 ' data-tt-title="' + escapeHtml(it.name) + ' · ' + escapeHtml(labelA) + '" data-tt-val="' + escapeHtml(txtA) + '" data-tt-meta="' + escapeHtml(it.subLabel || "") + '"' +
                 ' onmouseenter="showChartTooltip(event, this)" onmousemove="moveChartTooltip(event)" onmouseleave="hideChartTooltip()"></rect>' +
               '<text x="' + (cx - barW / 2 - 3).toFixed(1) + '" y="' + (yA - 4).toFixed(1) + '" text-anchor="middle" font-size="11.5" fill="' + primaryColor + '" font-weight="600">' + txtA + '</text>' +
               '<rect class="svg-interactive" x="' + (cx + 3).toFixed(1) + '" y="' + yB.toFixed(1) + '" width="' + barW.toFixed(1) + '" height="' + hB.toFixed(1) + '" rx="5" fill="url(#' + gradGreenId + ')"' +
                 ' data-tt-title="' + escapeHtml(it.name) + ' · ' + escapeHtml(labelB) + '" data-tt-val="' + escapeHtml(txtB) + '" data-tt-meta="' + escapeHtml(it.subLabel || "") + '"' +
                 ' onmouseenter="showChartTooltip(event, this)" onmousemove="moveChartTooltip(event)" onmouseleave="hideChartTooltip()"></rect>' +
               '<text x="' + (cx + barW / 2 + 3).toFixed(1) + '" y="' + (yB - 4).toFixed(1) + '" text-anchor="middle" font-size="11.5" fill="#475569" font-weight="600">' + txtB + '</text>' +
               '<text x="' + cx.toFixed(1) + '" y="' + (h - 23) + '" text-anchor="middle" font-size="12" fill="#334155" font-weight="600">' + escapeHtml(it.shortName || it.name) + '</text>' +
               '<text x="' + cx.toFixed(1) + '" y="' + (h - 8) + '" text-anchor="middle" font-size="11.5" fill="#526075">' + escapeHtml(it.subLabel || "") + '</text>';
      });

      svg += '</svg></div>';
      return svg;
    }

    // 原生 SVG 环形占比图 (Donut Chart，支持扇区点击联动过滤 + Floating Tooltip)
    function renderSvgDonutChart(segments, centerValue, centerLabel, clickFnName) {
      const total = segments.reduce(function(acc, s) { return acc + Number(s.value || 0); }, 0);
      if (total <= 0) return '<div class="cell-muted">暂无分布数据</div>';
      const primaryColor = getThemePrimary();
      const size = 184, cx = 92, cy = 92, r = 68, strokeW = 16;
      const circumference = 2 * Math.PI * r;
      let offset = 0;

      let svg = '<div style="display:flex;align-items:center;gap:20px;flex-wrap:wrap">' +
        '<svg viewBox="0 0 ' + size + ' ' + size + '" style="width:180px;height:180px;flex-shrink:0">' +
        '<circle cx="' + cx + '" cy="' + cy + '" r="' + r + '" fill="none" stroke="#F1F5F9" stroke-width="' + strokeW + '" />';

      segments.forEach(function(seg) {
        const val = Number(seg.value || 0);
        if (val <= 0) return;
        const pct = ((val / total) * 100).toFixed(1) + "%";
        const dash = (val / total) * circumference;
        const clickAttr = clickFnName && seg.filterKey ? ' onclick="' + clickFnName + '(\'' + escapeHtml(seg.filterKey) + '\')"' : '';
        svg += '<circle class="svg-interactive" cx="' + cx + '" cy="' + cy + '" r="' + r + '" fill="none" stroke="' + (seg.color || primaryColor) + '" stroke-width="' + strokeW + '"' +
          ' stroke-dasharray="' + dash.toFixed(2) + ' ' + circumference.toFixed(2) + '"' +
          ' stroke-dashoffset="-' + offset.toFixed(2) + '"' +
          ' transform="rotate(-90 ' + cx + ' ' + cy + ')"' +
          ' data-tt-title="' + escapeHtml(seg.label) + '" data-tt-val="' + val + ' (' + pct + ')" data-tt-meta="' + (clickFnName && seg.filterKey ? "点击筛选下方明细" : "") + '"' +
          ' onmouseenter="showChartTooltip(event, this)" onmousemove="moveChartTooltip(event)" onmouseleave="hideChartTooltip()"' + clickAttr + '></circle>';
        offset += dash;
      });

      svg += '<text x="' + cx + '" y="' + (cy - 2) + '" text-anchor="middle" font-size="20" font-weight="700" fill="#0F172A" class="num">' + escapeHtml(centerValue) + '</text>' +
             '<text x="' + cx + '" y="' + (cy + 16) + '" text-anchor="middle" font-size="12" fill="#526075">' + escapeHtml(centerLabel) + '</text>' +
             '</svg>';

      svg += '<div style="flex:1;min-width:150px;display:flex;flex-direction:column;gap:8px">';
      segments.forEach(function(seg) {
        const pct = ((Number(seg.value || 0) / total) * 100).toFixed(1);
        const clickAttr = clickFnName && seg.filterKey ? ' class="svg-interactive" style="display:flex;align-items:center;justify-content:space-between;gap:8px;padding:4px 6px;border-radius:6px" onclick="' + clickFnName + '(\'' + escapeHtml(seg.filterKey) + '\')"' : ' style="display:flex;align-items:center;justify-content:space-between;gap:8px;padding:4px 6px"';
        svg += '<div' + clickAttr + '>' +
          '<div style="display:flex;align-items:center;gap:8px">' +
            '<span style="width:10px;height:10px;border-radius:3px;background:' + (seg.color || primaryColor) + ';flex-shrink:0"></span>' +
            '<span style="font-size:13px;color:var(--text-main)">' + escapeHtml(seg.label) + '</span>' +
          '</div>' +
          '<span class="num" style="font-size:13px;font-weight:600;color:var(--text-secondary)">' + seg.value + ' (' + pct + '%)</span>' +
        '</div>';
      });
      svg += '</div></div>';
      return svg;
    }

    // 原生 SVG 横向条形图（支持警戒阈值虚线、点击下钻与 Floating Tooltip）
    function renderSvgHorizontalBarChart(items, thresholdVal, unitLabel, clickFnName) {
      if (!items || items.length === 0) return '<div class="cell-muted">暂无条形图数据</div>';
      const primaryColor = getThemePrimary();
      const rowH = 34, padL = 112, padR = 54, padT = 16, padB = 18;
      const w = 580, h = padT + padB + items.length * rowH;
      const plotW = w - padL - padR;
      let maxV = thresholdVal ? Number(thresholdVal) : 0;
      items.forEach(function(it) { maxV = Math.max(maxV, Number(it.value || 0)); });
      if (maxV <= 0) maxV = 10;
      maxV = maxV * 1.15;

      let svg = '<div class="svg-chart-wrap"><svg viewBox="0 0 ' + w + ' ' + h + '" style="width:100%;height:auto;display:block">';
      items.forEach(function(it, idx) {
        const y = padT + idx * rowH;
        const val = Number(it.value || 0);
        const bw = Math.max(4, (val / maxV) * plotW);
        const barColor = it.color || (thresholdVal && val > thresholdVal ? "#B91C1C" : primaryColor);
        const clickAttr = clickFnName && it.filterKey ? ' onclick="' + clickFnName + '(\'' + escapeHtml(it.filterKey) + '\')"' : '';
        svg += '<g class="svg-interactive"' +
          ' data-tt-title="' + escapeHtml(it.label) + '" data-tt-val="' + val + (unitLabel || "") + '" data-tt-meta="' + (thresholdVal ? ("警戒阈值 " + thresholdVal + (unitLabel || "")) : "") + '"' +
          ' onmouseenter="showChartTooltip(event, this)" onmousemove="moveChartTooltip(event)" onmouseleave="hideChartTooltip()"' + clickAttr + '>' +
          '<text x="' + (padL - 10) + '" y="' + (y + 17) + '" text-anchor="end" font-size="12" fill="#334155" font-weight="500">' + escapeHtml(it.label) + '</text>' +
          '<rect x="' + padL + '" y="' + (y + 4) + '" width="' + plotW + '" height="18" rx="5" fill="#F1F5F9" />' +
          '<rect x="' + padL + '" y="' + (y + 4) + '" width="' + bw.toFixed(1) + '" height="18" rx="5" fill="' + barColor + '"></rect>' +
          '<text x="' + (padL + bw + 8).toFixed(1) + '" y="' + (y + 17) + '" font-size="12" font-weight="600" fill="#0F172A">' + val + (unitLabel || "") + '</text>' +
        '</g>';
      });
      if (thresholdVal && thresholdVal > 0) {
        const tx = padL + (thresholdVal / maxV) * plotW;
        svg += '<line x1="' + tx.toFixed(1) + '" y1="' + (padT - 4) + '" x2="' + tx.toFixed(1) + '" y2="' + (h - padB) + '" stroke="#B45309" stroke-width="1.5" stroke-dasharray="4 3" />' +
               '<text x="' + tx.toFixed(1) + '" y="' + (padT - 6) + '" text-anchor="middle" font-size="11.5" fill="#B45309" font-weight="600">上限 ' + thresholdVal + (unitLabel || "") + '</text>';
      }
      svg += '</svg></div>';
      return svg;
    }

    // 原生 SVG 转化漏斗图（带 Floating Tooltip）
    function renderSvgFunnelChart(steps, clickFnName) {
      if (!steps || steps.length === 0) return "";
      const primaryColor = getThemePrimary();
      const maxVal = Math.max.apply(null, steps.map(function(s) { return Number(s.value || 0); })) || 1;
      const w = 520, rowH = 34, padL = 104, padR = 64, padT = 10;
      const h = padT + steps.length * rowH + 8;
      const plotW = w - padL - padR;

      let svg = '<div class="svg-chart-wrap"><svg viewBox="0 0 ' + w + ' ' + h + '" style="width:100%;height:auto;display:block">';
      steps.forEach(function(st, idx) {
        const y = padT + idx * rowH;
        const val = Number(st.value || 0);
        const ratio = val / maxVal;
        const bw = Math.max(12, ratio * plotW);
        const x = padL + (plotW - bw) / 2;
        const pctTxt = (ratio * 100).toFixed(1) + "%";
        const clickAttr = clickFnName && st.filterKey ? ' onclick="' + clickFnName + '(\'' + escapeHtml(st.filterKey) + '\')"' : '';
        svg += '<g class="svg-interactive"' +
          ' data-tt-title="' + escapeHtml(st.label) + '" data-tt-val="' + val.toLocaleString("zh-CN") + ' (' + pctTxt + ')" data-tt-meta="点击筛选对应批次状态"' +
          ' onmouseenter="showChartTooltip(event, this)" onmousemove="moveChartTooltip(event)" onmouseleave="hideChartTooltip()"' + clickAttr + '>' +
          '<text x="' + (padL - 10) + '" y="' + (y + 18) + '" text-anchor="end" font-size="12" fill="#334155" font-weight="500">' + escapeHtml(st.label) + '</text>' +
          '<rect x="' + x.toFixed(1) + '" y="' + (y + 4) + '" width="' + bw.toFixed(1) + '" height="20" rx="5" fill="' + (st.color || primaryColor) + '"></rect>' +
          '<text x="' + (padL + plotW + 10) + '" y="' + (y + 18) + '" font-size="12" font-weight="600" fill="#0F172A">' + val.toLocaleString("zh-CN") + ' (' + pctTxt + ')</text>' +
        '</g>';
      });
      svg += '</svg></div>';
      return svg;
    }

    // 原生 SVG 迷你趋势线 (KPI Sparkline，带 30%->0% 面积渐变与末端亮点)
    function renderSvgSparkline(values, color) {
      if (!values || values.length < 2) return "";
      const strokeColor = color || getThemePrimary();
      const gradId = "spGrad_" + Math.random().toString(36).slice(2, 7);
      const w = 82, h = 30, pad = 4;
      const minV = Math.min.apply(null, values);
      const maxV = Math.max.apply(null, values);
      const span = Math.max(1, maxV - minV);
      const coords = values.map(function(v, i) {
        const x = pad + (i * (w - pad * 2)) / (values.length - 1);
        const y = h - pad - ((v - minV) / span) * (h - pad * 2);
        return { x: x, y: y };
      });
      const pts = coords.map(function(c) { return c.x.toFixed(1) + "," + c.y.toFixed(1); }).join(" ");
      const areaPts = coords[0].x.toFixed(1) + "," + (h - 2) + " " + pts + " " + coords[coords.length - 1].x.toFixed(1) + "," + (h - 2);
      const last = coords[coords.length - 1];
      return '<svg viewBox="0 0 ' + w + ' ' + h + '" style="width:82px;height:30px;flex-shrink:0">' +
        '<defs><linearGradient id="' + gradId + '" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="' + strokeColor + '" stop-opacity="0.28"/><stop offset="100%" stop-color="' + strokeColor + '" stop-opacity="0"/></linearGradient></defs>' +
        '<polygon fill="url(#' + gradId + ')" points="' + areaPts + '" />' +
        '<polyline fill="none" stroke="' + strokeColor + '" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" points="' + pts + '" />' +
        '<circle cx="' + last.x.toFixed(1) + '" cy="' + last.y.toFixed(1) + '" r="2.8" fill="' + strokeColor + '" />' +
      '</svg>';
    }

    // 通用原生 SVG 折线面积趋势图（带 32%->0% 渐变填充与 Floating Tooltip）
    function renderSvgLineChart(points, titleText) {
      if (!points || points.length === 0) return '<div class="cell-muted">暂无月度趋势数据</div>';
      const primaryColor = getThemePrimary();
      const gradId = "areaGrad_" + Math.random().toString(36).slice(2, 7);
      const w = 640, h = 184, padL = 48, padR = 28, padT = 26, padB = 34;
      const plotW = w - padL - padR;
      const plotH = h - padT - padB;
      let minV = Infinity, maxV = -Infinity;
      points.forEach(function(p) {
        minV = Math.min(minV, Number(p.value));
        maxV = Math.max(maxV, Number(p.value));
      });
      if (!isFinite(minV)) { minV = 0; maxV = 20; }
      const lo = Math.max(0, Math.floor(minV - 2));
      const hi = Math.ceil(maxV + 2);
      const span = Math.max(1, hi - lo);

      let svg = '<div class="svg-chart-wrap"><svg viewBox="0 0 ' + w + ' ' + h + '" style="width:100%;height:auto;max-height:195px;display:block">' +
        '<defs><linearGradient id="' + gradId + '" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="' + primaryColor + '" stop-opacity="0.30"/><stop offset="100%" stop-color="' + primaryColor + '" stop-opacity="0"/></linearGradient></defs>';
      svg += '<text x="' + padL + '" y="14" font-size="12" fill="#475569" font-weight="600">' + escapeHtml(titleText) + '</text>';
      for (let g = 0; g <= 3; g++) {
        const y = padT + plotH - (plotH * g / 3);
        const v = lo + (span * g / 3);
        svg += '<line x1="' + padL + '" y1="' + y.toFixed(1) + '" x2="' + (w - padR) + '" y2="' + y.toFixed(1) + '" stroke="#E2E8F0" stroke-dasharray="3 3" />' +
               '<text x="' + (padL - 6) + '" y="' + (y + 4).toFixed(1) + '" text-anchor="end" font-size="11.5" fill="#526075">' + v.toFixed(1) + '%</text>';
      }

      const coords = points.map(function(p, idx) {
        const x = points.length === 1 ? padL + plotW / 2 : padL + (plotW * idx) / (points.length - 1);
        const y = padT + plotH - ((Number(p.value) - lo) / span) * plotH;
        return { x: x, y: y, label: p.label, value: Number(p.value) };
      });
      if (coords.length > 1) {
        const baseY = (padT + plotH).toFixed(1);
        const dPath = coords.map(function(c, i) { return (i === 0 ? "M" : "L") + c.x.toFixed(1) + " " + c.y.toFixed(1); }).join(" ");
        const areaPath = dPath + " L" + coords[coords.length - 1].x.toFixed(1) + " " + baseY + " L" + coords[0].x.toFixed(1) + " " + baseY + " Z";
        svg += '<path d="' + areaPath + '" fill="url(#' + gradId + ')" />';
        svg += '<path d="' + dPath + '" fill="none" stroke="' + primaryColor + '" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" />';
      }
      coords.forEach(function(c) {
        svg += '<circle class="svg-interactive" cx="' + c.x.toFixed(1) + '" cy="' + c.y.toFixed(1) + '" r="5" fill="#FFFFFF" stroke="' + primaryColor + '" stroke-width="2.5"' +
                 ' data-tt-title="' + escapeHtml(c.label) + '" data-tt-val="' + c.value.toFixed(2) + '%" data-tt-meta="' + escapeHtml(titleText) + '"' +
                 ' onmouseenter="showChartTooltip(event, this)" onmousemove="moveChartTooltip(event)" onmouseleave="hideChartTooltip()"></circle>' +
               '<text x="' + c.x.toFixed(1) + '" y="' + (c.y - 10).toFixed(1) + '" text-anchor="middle" font-size="11.5" fill="' + primaryColor + '" font-weight="700">' + c.value.toFixed(2) + '%</text>' +
               '<text x="' + c.x.toFixed(1) + '" y="' + (h - 10) + '" text-anchor="middle" font-size="11.5" fill="#475569">' + escapeHtml(c.label) + '</text>';
      });
      svg += '</svg></div>';
      return svg;
    }

    // 通用分页器组件
    function renderPaginationBar(totalItems, currentPage, pageSize, pageFnName) {
      const totalPages = Math.max(1, Math.ceil(totalItems / pageSize));
      const safePage = Math.min(Math.max(1, currentPage), totalPages);
      const startIdx = totalItems === 0 ? 0 : (safePage - 1) * pageSize + 1;
      const endIdx = Math.min(totalItems, safePage * pageSize);

      return '<div class="pagination-bar">' +
        '<div class="num">显示第 ' + startIdx + ' - ' + endIdx + ' 条，共 <strong>' + totalItems + '</strong> 条（第 ' + safePage + ' / ' + totalPages + ' 页）</div>' +
        '<div class="pagination-controls">' +
          '<select class="select-input" style="padding:4px 8px;font-size:var(--text-sm)" onchange="changeGlobalPageSize(this.value)">' +
            '<option value="10" ' + (pageSize === 10 ? "selected" : "") + '>10 条/页</option>' +
            '<option value="15" ' + (pageSize === 15 ? "selected" : "") + '>15 条/页</option>' +
            '<option value="30" ' + (pageSize === 30 ? "selected" : "") + '>30 条/页</option>' +
            '<option value="100" ' + (pageSize === 100 ? "selected" : "") + '>全部展示</option>' +
          '</select>' +
          '<button class="btn btn-xs" ' + (safePage <= 1 ? 'disabled style="opacity:0.45"' : 'onclick="' + pageFnName + '(' + (safePage - 1) + ')"') + '>上一页</button>' +
          '<button class="btn btn-xs" ' + (safePage >= totalPages ? 'disabled style="opacity:0.45"' : 'onclick="' + pageFnName + '(' + (safePage + 1) + ')"') + '>下一页</button>' +
        '</div>' +
      '</div>';
    }

    function changeGlobalPageSize(sz) {
      appState.pageSize = Number(sz) || 15;
      appState.overviewPage = 1;
      appState.assignmentPage = 1;
      appState.genericPage = 1;
      renderCurrentModule();
    }

    function setOverviewPage(p) { appState.overviewPage = Math.max(1, p); renderCurrentModule(); }
    function setAssignmentPage(p) { appState.assignmentPage = Math.max(1, p); renderCurrentModule(); }
    function setGenericPage(p) { appState.genericPage = Math.max(1, p); renderCurrentModule(); }

    // =========================================================================
    // 顶部、侧栏导航与全局上下文初始化
    // =========================================================================
    function getActiveModulesList() {
      if (isCollectionMode()) return COLLECTION_MODULES;
      const schema = (appState.data && appState.data.ui_schema) || {};
      const genIcons = [ICONS.overview, ICONS.receipt, ICONS.sliders, ICONS.archive];
      return (schema.modules || [{ key: "overview", label: "工作台总览" }]).map(function(m, idx) {
        return { key: m.key, label: m.label, icon: genIcons[idx % genIcons.length], title: m.label };
      });
    }

    function initSelectors() {
      const d = appState.data || {};
      const meta = d.meta || {};
      const schema = d.ui_schema || {};

      // 动态设置品牌标题、Icon 与搜索提示
      const brandTitle = document.getElementById("brandTitle");
      const brandIcon = document.getElementById("brandIcon");
      const brandSub = document.getElementById("brandSub");
      const searchInput = document.getElementById("globalSearchInput");
      if (brandTitle) brandTitle.textContent = meta.system_title || "业务数据工作台";
      if (brandIcon && meta.client_name) brandIcon.textContent = meta.client_name.charAt(0);
      if (brandSub) brandSub.textContent = isCollectionMode() ? "一期数据中心" : "企业级工作台";
      if (searchInput) {
        searchInput.placeholder = isCollectionMode()
          ? "搜索案件号 / 债务人 / 坐席..."
          : (schema.search_placeholder || "搜索单号 / 名称 / 负责人...");
      }

      // 动态渲染左侧导航栏
      const navEl = document.getElementById("sidebarNav");
      if (navEl) {
        const mods = getActiveModulesList();
        if (!mods.some(function(m) { return m.key === appState.activeModule; })) {
          appState.activeModule = mods[0].key;
        }
        let navHtml = "";
        mods.forEach(function(m) {
          const activeCls = appState.activeModule === m.key ? " active" : "";
          const badgeHtml = m.badgeId
            ? '<span class="nav-badge ' + (m.badgeWarn ? 'warn' : '') + '" id="' + m.badgeId + '">' + (m.badgeDefault || "0") + '</span>'
            : '';
          const iconSpan = m.icon ? '<span>' + m.icon + '</span>' : '';
          navHtml += '<li><button class="nav-item' + activeCls + '" onclick="switchModule(\'' + m.key + '\')">' +
            '<span class="nav-item-left">' + iconSpan + '<span>' + escapeHtml(m.label) + '</span></span>' +
            badgeHtml + '</button></li>';
        });
        navEl.innerHTML = navHtml;
      }

      const projSelect = document.getElementById("globalProjectSelect");
      if (projSelect && d.projects) {
        let html = '<option value="ALL">全部项目（' + d.projects.length + '）</option>';
        d.projects.forEach(function(p) {
          html += '<option value="' + escapeHtml(p.project_id) + '">' + escapeHtml(p.project_name) + '</option>';
        });
        projSelect.innerHTML = html;
        projSelect.value = appState.selectedProjectId;
      }

      renderAccountPopover();
    }

    function renderAccountPopover() {
      const pop = document.getElementById("accountPopover");
      const roles = (appState.data && appState.data.roles) || [];
      if (!pop) return;
      let html = '<div class="account-popover-title">切换工作岗位</div>';
      roles.forEach(function(r) {
        const activeCls = r.role_id === appState.selectedRoleId ? " active" : "";
        html += '<button class="account-option' + activeCls + '" onclick="selectAccountRole(\'' + escapeHtml(r.role_id) + '\')">' +
          escapeHtml(r.user_name || r.role_name) + ' · <span style="color:var(--text-muted)">' + escapeHtml(r.role_name) + '</span></button>';
      });
      html += '<div class="account-divider"></div>' +
        '<button class="account-option" style="color:var(--danger)" onclick="resetDemoState()">↺ 恢复初始数据快照</button>';
      pop.innerHTML = html;
    }

    function toggleAccountPopover(event) {
      if (event) event.stopPropagation();
      const pop = document.getElementById("accountPopover");
      if (pop) pop.classList.toggle("open");
    }

    function selectAccountRole(roleId) {
      const pop = document.getElementById("accountPopover");
      if (pop) pop.classList.remove("open");
      handleRoleChange(roleId);
      renderAccountPopover();
    }

    function updateBadgesAndContext() {
      const d = appState.data;
      if (!d) return;

      if (isCollectionMode()) {
        const pendingBatches = (d.ingestion_batches || []).filter(function(b) { return b.status !== "已入库生效"; }).length;
        const pendingComp = (d.compliance_reviews || []).filter(function(c) { return c.review_status === "待人工复核" || c.review_status === "待补充上下文"; }).length;
        const pendingRecon = (d.reconciliations || []).filter(function(r) { return r.status === "待人工裁定"; }).length;
        const openRisks = (d.risk_items || []).filter(function(rk) { return rk.status !== "已闭环归档"; }).length;

        const bIngest = document.getElementById("badgeIngestion");
        if (bIngest) bIngest.textContent = pendingBatches > 0 ? String(pendingBatches) : "";
        const bAssign = document.getElementById("badgeAssignment");
        if (bAssign) bAssign.textContent = pendingComp > 0 ? String(pendingComp) : "";
        const bRecon = document.getElementById("badgeReconciliation");
        if (bRecon) bRecon.textContent = (pendingRecon + openRisks) > 0 ? String(pendingRecon + openRisks) : "";
        const bReports = document.getElementById("badgeReports");
        if (bReports) bReports.textContent = String((d.reports || []).length);
      }

      const role = getCurrentRole();
      const sRoleName = document.getElementById("sidebarRoleName");
      const sRoleDesc = document.getElementById("sidebarRoleDesc");
      const avatar = document.getElementById("accountAvatar");
      const displayUser = role.user_name || role.role_name || "管理员";
      if (sRoleName) sRoleName.textContent = displayUser;
      if (sRoleDesc) sRoleDesc.textContent = role.role_name || "";
      if (avatar) avatar.textContent = displayUser.charAt(0);

      // RBAC 控制顶部导出按钮状态
      const exportBtn = document.getElementById("exportCsvBtn");
      if (exportBtn) {
        if (appState.selectedRoleId === "collector_agent" || appState.selectedRoleId === "operator") {
          exportBtn.classList.add("btn-locked");
          exportBtn.title = "当前一线角色受权限管控，禁止批量导出全量明细";
        } else {
          exportBtn.classList.remove("btn-locked");
          exportBtn.title = "";
        }
      }
    }

    // =========================================================================
    // 全局导航与过滤事件处理
    // =========================================================================
    function switchModule(moduleKey) {
      appState.activeModule = moduleKey;
      appState.overviewPage = 1;
      appState.assignmentPage = 1;
      appState.genericPage = 1;
      const mods = getActiveModulesList();
      const hit = mods.find(function(m) { return m.key === moduleKey; }) || mods[0];
      const titleEl = document.getElementById("currentModuleTitle");
      if (titleEl && hit) titleEl.textContent = hit.title || hit.label;

      const navButtons = document.querySelectorAll("#sidebarNav .nav-item");
      navButtons.forEach(function(btn, idx) {
        if (mods[idx] && mods[idx].key === moduleKey) btn.classList.add("active");
        else btn.classList.remove("active");
      });

      const sb = document.getElementById("appSidebar");
      if (sb) sb.classList.remove("mobile-open");
      renderCurrentModule();
    }

    function handleProjectChange(projectId) {
      appState.selectedProjectId = projectId;
      appState.overviewPage = 1;
      appState.assignmentPage = 1;
      appState.genericPage = 1;
      updateBadgesAndContext();
      renderCurrentModule();
    }

    function handleRoleChange(roleId) {
      appState.selectedRoleId = roleId;
      appState.overviewPage = 1;
      appState.assignmentPage = 1;
      appState.genericPage = 1;
      const role = getCurrentRole();
      updateBadgesAndContext();
      renderCurrentModule();
      showToast("已切换视角为：" + role.role_name);
    }

    let _searchDebounceTimer = null;
    let _isSearchComposing = false;

    function handleSearchInputDebounced(val) {
      const cb = document.getElementById("clearSearchBtn");
      if (cb) cb.style.display = val ? "inline-block" : "none";
      if (_isSearchComposing) return;
      clearTimeout(_searchDebounceTimer);
      _searchDebounceTimer = setTimeout(function() {
        handleSearchChange(val);
      }, 160);
    }

    function clearGlobalSearch() {
      const si = document.getElementById("globalSearchInput");
      if (si) {
        si.value = "";
        si.focus();
      }
      const cb = document.getElementById("clearSearchBtn");
      if (cb) cb.style.display = "none";
      handleSearchChange("");
    }

    function handleSearchChange(val) {
      appState.searchKeyword = val || "";
      appState.overviewPage = 1;
      appState.assignmentPage = 1;
      appState.genericPage = 1;
      const cb = document.getElementById("clearSearchBtn");
      if (cb) cb.style.display = appState.searchKeyword ? "inline-block" : "none";
      renderCurrentModule();
    }

    function renderCurrentModule() {
      updateBadgesAndContext();
      const viewport = document.getElementById("moduleViewport");
      if (!viewport) return;

      if (!isCollectionMode()) {
        viewport.innerHTML = '<div class="module-enter">' + renderGenericIndustryModule() + '</div>';
        return;
      }

      let content = "";
      switch (appState.activeModule) {
        case "overview": content = renderOverviewModule(); break;
        case "ingestion": content = renderIngestionModule(); break;
        case "assignment": content = renderAssignmentModule(); break;
        case "reconciliation": content = renderReconciliationModule(); break;
        case "reports": content = renderReportsModule(); break;
        case "archive": content = renderArchiveModule(); break;
        default: content = renderOverviewModule();
      }
      viewport.innerHTML = '<div class="module-enter">' + content + '</div>';
    }

    // =========================================================================
    // 通用多行业 Schema 驱动工作台（图多字少 · 5~7 列主表 · 零演示感）
    // =========================================================================
    function renderGenericIndustryModule() {
      const d = appState.data || {};
      const schema = d.ui_schema || {};
      const records = (d.records || []).filter(matchesGlobalFilter);
      const projects = d.projects || [];
      const mod = appState.activeModule || "overview";

      // 渲染通用业务流全景舞台 + 4 张同色系 KPI 指标带
      const kpis = schema.kpis || [];
      const sparkColors = [getThemePrimary(), "#64748B", getThemePrimary(), "#94A3B8"];
      let sumPrim = 0, sumConf = 0, sumPend = 0;
      records.forEach(function(r) {
        sumPrim += Number(r.metric_primary || 0);
        sumConf += Number(r.metric_confirmed || 0);
        sumPend += Number(r.metric_pending || 0);
      });
      let html = "";
      if (mod === "overview") {
        html += '<section class="visual-stage">' +
          '<div class="visual-stage-head">' +
            '<div class="card-title">业务全景流转拓扑</div>' +
            '<span class="cell-muted">点击任意环节节点直达对应模块</span>' +
          '</div>' +
          '<svg class="stage-connector" viewBox="0 0 1000 22" preserveAspectRatio="none">' +
            '<line x1="125" y1="11" x2="875" y2="11" stroke="#CBD5E1" stroke-width="1.5" stroke-dasharray="5 5" />' +
            '<circle cx="125" cy="11" r="4" fill="' + getThemePrimary() + '" />' +
            '<circle cx="375" cy="11" r="4" fill="' + getThemePrimary() + '" />' +
            '<circle cx="625" cy="11" r="4" fill="' + getThemePrimary() + '" />' +
            '<circle cx="875" cy="11" r="4" fill="#64748B" />' +
          '</svg>' +
          '<div class="visual-stage-nodes cols-4">' +
            '<button class="stage-node-card" onclick="switchModule(\'rules\')"><div class="stage-node-top"><span class="stage-node-step"><span class="stage-node-dot"></span>业务条线</span></div><div class="stage-node-val num">' + projects.length + ' 条线</div><div class="stage-node-meta">统一核算口径纳管</div></button>' +
            '<button class="stage-node-card" onclick="switchModule(\'ledger\')"><div class="stage-node-top"><span class="stage-node-step"><span class="stage-node-dot"></span>明细归集</span></div><div class="stage-node-val num">' + records.length + ' 笔</div><div class="stage-node-meta">总规模 ' + formatWan(sumPrim) + '</div></button>' +
            '<button class="stage-node-card" onclick="setGenericStatusFilter(\'ALL\')"><div class="stage-node-top"><span class="stage-node-step"><span class="stage-node-dot"></span>已核验确认</span></div><div class="stage-node-val num">' + formatWan(sumConf) + '</div><div class="stage-node-meta">完成率 ' + (sumPrim > 0 ? ((sumConf / sumPrim) * 100).toFixed(1) : "0.0") + '%</div></button>' +
            '<button class="stage-node-card" onclick="switchModule(\'reconcile\')"><div class="stage-node-top"><span class="stage-node-step"><span class="stage-node-dot" style="background:#64748B"></span>待核销差异</span></div><div class="stage-node-val num">' + formatWan(sumPend) + '</div><div class="stage-node-meta">自动联动下游对账</div></button>' +
          '</div>' +
        '</section>';
      }

      html += '<div class="kpi-grid">';
      kpis.forEach(function(k, kIdx) {
        let sum = 0;
        const vals = [];
        records.forEach(function(r, idx) {
          const v = Number(r[k.field] || 0);
          sum += v;
          if (idx < 8) vals.push(v);
        });
        const colorStyle = k.color === "warning" ? "color:var(--warning)" : (k.color === "primary" ? "color:var(--primary)" : "");
        html += '<div class="kpi-card">' +
          '<div class="kpi-label"><span>' + escapeHtml(k.label) + '</span></div>' +
          '<div class="kpi-top-row">' +
            '<div class="kpi-value num" style="' + colorStyle + '">' + formatMoney(sum) + '</div>' +
            renderSvgSparkline(vals, sparkColors[kIdx % sparkColors.length]) +
          '</div>' +
          '<div class="kpi-sub"><span>' + records.length + ' 条在管记录</span></div>' +
        '</div>';
      });
      html += '</div>';

      // 状态分布数据（同色系降噪梯度）
      const statusCounts = {};
      records.forEach(function(r) {
        const st = r.status || "处理中";
        statusCounts[st] = (statusCounts[st] || 0) + 1;
      });
      const palette = [getThemePrimary(), "#64748B", "#94A3B8", "#CBD5E1", "#334155"];
      const donutSegments = Object.keys(statusCounts).map(function(st, i) {
        return { label: st, value: statusCounts[st], color: palette[i % palette.length], filterKey: st };
      });

      if (mod === "overview") {
        const leftParts = projects.map(function(p) { return p.project_name.split("·")[0].trim(); });
        const allLeftSame = leftParts.length > 1 && leftParts.every(function(x) { return x === leftParts[0]; });
        const chartItems = projects.map(function(p) {
          const sub = (d.records || []).filter(function(r) { return r.project_id === p.project_id; });
          let vA = 0, vB = 0;
          sub.forEach(function(r) { vA += Number(r.metric_primary || 0); vB += Number(r.metric_confirmed || 0); });
          const parts = p.project_name.split("·");
          const shortName = (allLeftSame && parts.length > 1) ? parts[1].trim() : parts[0].trim();
          return { name: p.project_name, shortName: shortName, subLabel: sub.length + " 笔", valA: vA, valB: vB };
        });
        html += '<div class="chart-grid-bento">' +
          '<div class="card" style="margin-bottom:0"><div class="card-header"><div class="card-title">' + escapeHtml(schema.chart_title || "各条线核心指标对比") + '</div></div>' +
            '<div class="card-body">' + renderSvgGroupedBarChart(chartItems, schema.chart_primary_label || "计划值", schema.chart_secondary_label || "完成值", false) + '</div></div>' +
          '<div class="card" style="margin-bottom:0"><div class="card-header"><div class="card-title">单据状态分布</div></div>' +
            '<div class="card-body">' + renderSvgDonutChart(donutSegments, String(records.length), "总记录数", "setGenericStatusFilter") + '</div></div>' +
        '</div>';
      } else if (mod === "reconcile") {
        const chMap = {};
        records.forEach(function(r) {
          const ch = r.channel || "默认渠道";
          chMap[ch] = (chMap[ch] || 0) + Number(r.metric_pending || 0);
        });
        const chBars = Object.keys(chMap).slice(0, 6).map(function(ch) {
          return { label: ch.slice(0, 10), value: Math.round(chMap[ch] / 1000) / 10 };
        });
        html += '<div class="chart-grid-bento">' +
          '<div class="card" style="margin-bottom:0"><div class="card-header"><div class="card-title">各渠道待核销/挂账金额分布 (万元)</div></div>' +
            '<div class="card-body">' + renderSvgHorizontalBarChart(chBars, 0, " 万", "") + '</div></div>' +
          '<div class="card" style="margin-bottom:0"><div class="card-header"><div class="card-title">对账核验状态分布</div></div>' +
            '<div class="card-body">' + renderSvgDonutChart(donutSegments, String(records.length), "对账单据", "setGenericStatusFilter") + '</div></div>' +
        '</div>';
      }

      if (mod === "rules") {
        html += '<div class="card"><div class="card-header"><div class="card-title">业务条线与口径规则</div></div>' +
          '<div class="table-wrap"><table class="data-table"><thead><tr><th>条线编号</th><th>条线名称</th><th>责任人</th><th>核算口径</th><th>状态</th><th>操作</th></tr></thead><tbody>';
        projects.forEach(function(p) {
          html += '<tr class="clickable-row" onclick="openGenericProjectRuleDrawer(\'' + escapeHtml(p.project_id) + '\')"><td class="num"><strong>' + escapeHtml(p.project_id) + '</strong></td><td>' + escapeHtml(p.project_name) + '</td><td>' + escapeHtml(p.manager) + '</td><td>' + escapeHtml(p.caliber_name) + '</td><td><span class="badge badge-success">' + escapeHtml(p.status) + '</span></td><td><button class="btn btn-xs" onclick="event.stopPropagation();openGenericProjectRuleDrawer(\'' + escapeHtml(p.project_id) + '\')">详情</button></td></tr>';
        });
        html += '</tbody></table></div></div>';
        return html;
      }

      const statuses = Object.keys(statusCounts);
      const filtered = records.filter(function(r) {
        if (appState.genericStatusFilter === "ALL") return true;
        return r.status === appState.genericStatusFilter;
      });

      html += '<div class="filter-row"><div class="segmented">' +
        '<button class="segmented-btn ' + (appState.genericStatusFilter === "ALL" ? "active" : "") + '" onclick="setGenericStatusFilter(\'ALL\')">全部 (' + records.length + ')</button>';
      statuses.forEach(function(st) {
        html += '<button class="segmented-btn ' + (appState.genericStatusFilter === st ? "active" : "") + '" onclick="setGenericStatusFilter(\'' + escapeHtml(st) + '\')">' + escapeHtml(st) + ' (' + statusCounts[st] + ')</button>';
      });
      html += '</div></div>';

      const pageSize = appState.pageSize;
      const totalPages = Math.max(1, Math.ceil(filtered.length / pageSize));
      const safePage = Math.min(Math.max(1, appState.genericPage), totalPages);
      const start = (safePage - 1) * pageSize;
      const pageRows = filtered.slice(start, start + pageSize);
      // 按模块挑选最多 6 个核心数据列 + 1 个操作列 = 7 列单行展示
      const allCols = schema.columns || [];
      let cols;
      if (mod === "reconcile") {
        cols = allCols.filter(function(c) { return c.key !== "channel"; }).slice(0, 6);
      } else if (mod === "ledger") {
        cols = allCols.filter(function(c) { return c.key !== "metric_pending"; }).slice(0, 6);
      } else {
        cols = allCols.filter(function(c) { return c.key !== "channel" && c.key !== "metric_pending"; }).slice(0, 6);
      }

      html += '<div class="card"><div class="card-header"><div class="card-title">' + escapeHtml(schema.entity_label || "业务明细") + '台账</div></div>' +
        '<div class="table-wrap"><table class="data-table"><thead><tr>';
      cols.forEach(function(c) { html += '<th>' + escapeHtml(c.label) + '</th>'; });
      html += '<th>操作</th></tr></thead><tbody>';

      if (pageRows.length === 0) {
        html += renderEmptyTableRow(cols.length + 1);
      } else {
        pageRows.forEach(function(r) {
          html += '<tr class="clickable-row" onclick="openGenericRecordDrawer(\'' + escapeHtml(r.record_id) + '\')">';
          cols.forEach(function(c) {
            const val = r[c.key];
            if (c.type === "money") html += '<td class="num">' + formatMoney(val) + '</td>';
            else if (c.type === "mono") html += '<td class="num"><strong>' + escapeHtml(val) + '</strong></td>';
            else if (c.type === "status") {
              const cls = (String(val).indexOf("异常") !== -1 || String(val).indexOf("闲置") !== -1 || String(val).indexOf("待") !== -1) ? "badge-warning" : "badge-success";
              html += '<td><span class="badge ' + cls + '">' + escapeHtml(val) + '</span></td>';
            } else html += '<td class="table-cell-ellipsis" title="' + escapeHtml(val) + '">' + escapeHtml(val) + '</td>';
          });
          html += '<td><div style="display:flex;gap:6px">' +
            '<button class="btn btn-xs" onclick="event.stopPropagation();openGenericRecordDrawer(\'' + escapeHtml(r.record_id) + '\')">查看</button>' +
            (hasPermission("reconcile") && String(r.status).indexOf("已") !== 0
              ? '<button class="btn btn-xs btn-primary" onclick="event.stopPropagation();approveGenericRecord(\'' + escapeHtml(r.record_id) + '\')">核验</button>'
              : '') +
            '</div></td></tr>';
        });
      }
      html += '</tbody></table></div>' + renderPaginationBar(filtered.length, safePage, pageSize, "setGenericPage") + '</div>';
      return html;
    }

    function openGenericProjectRuleDrawer(projectId) {
      const d = appState.data || {};
      const p = (d.projects || []).find(function(item) { return item.project_id === projectId; });
      if (!p) return;
      const subRecs = (d.records || []).filter(function(r) { return r.project_id === projectId; });
      const bodyHtml = '<div class="kv-grid">' +
        '<div><div class="kv-item-label">条线编号</div><div class="kv-item-val num">' + escapeHtml(p.project_id) + '</div></div>' +
        '<div><div class="kv-item-label">条线名称</div><div class="kv-item-val">' + escapeHtml(p.project_name) + '</div></div>' +
        '<div><div class="kv-item-label">业务负责人</div><div class="kv-item-val">' + escapeHtml(p.manager) + '</div></div>' +
        '<div><div class="kv-item-label">生效状态</div><div class="kv-item-val">' + escapeHtml(p.status) + '</div></div>' +
        '</div><div class="drawer-section"><div class="drawer-section-title">核算口径与监管范围</div>' +
        '<p style="color:var(--text-secondary)">当前执行口径：<strong>' + escapeHtml(p.caliber_name) + '</strong>，累计纳管单据 <strong>' + subRecs.length + '</strong> 笔。</p></div>';
      openDrawer("条线规则详情 · " + p.project_name, bodyHtml, '<button class="btn btn-primary" onclick="closeDrawer()">关闭</button>');
    }

    function setGenericStatusFilter(st) {
      appState.genericStatusFilter = st;
      appState.genericPage = 1;
      renderCurrentModule();
    }

    function openGenericRecordDrawer(recId) {
      const d = appState.data || {};
      const r = (d.records || []).find(function(item) { return item.record_id === recId; });
      if (!r) return;
      const schema = d.ui_schema || {};
      const proj = (d.projects || []).find(function(p) { return p.project_id === r.project_id; }) || {};
      const colLabelMap = {};
      (schema.columns || []).forEach(function(c) { colLabelMap[c.key] = c.label; });
      const bodyHtml = '<div class="kv-grid">' +
        '<div><div class="kv-item-label">' + escapeHtml(colLabelMap.record_id || "单据编号") + '</div><div class="kv-item-val num">' + escapeHtml(r.record_id) + '</div></div>' +
        '<div><div class="kv-item-label">' + escapeHtml(colLabelMap.project_name || "所属条线") + '</div><div class="kv-item-val">' + escapeHtml(r.project_name) + '</div></div>' +
        '<div><div class="kv-item-label">' + escapeHtml(colLabelMap.title || "业务事项") + '</div><div class="kv-item-val">' + escapeHtml(r.title) + '</div></div>' +
        '<div><div class="kv-item-label">' + escapeHtml(colLabelMap.status || "当前状态") + '</div><div class="kv-item-val">' + escapeHtml(r.status) + '</div></div>' +
        '<div><div class="kv-item-label">' + escapeHtml(colLabelMap.metric_primary || "主规模金额") + '</div><div class="kv-item-val num">' + formatMoney(r.metric_primary) + '</div></div>' +
        '<div><div class="kv-item-label">' + escapeHtml(colLabelMap.metric_confirmed || "已核验金额") + '</div><div class="kv-item-val num" style="color:var(--success)">' + formatMoney(r.metric_confirmed) + '</div></div>' +
        '<div><div class="kv-item-label">' + escapeHtml(colLabelMap.channel || "渠道/环节") + '</div><div class="kv-item-val">' + escapeHtml(r.channel) + '</div></div>' +
        '<div><div class="kv-item-label">' + escapeHtml(colLabelMap.metric_pending || "待核验余量") + '</div><div class="kv-item-val num">' + formatMoney(r.metric_pending) + '</div></div>' +
        '</div>' +
        '<div class="drawer-section"><div class="drawer-section-title">条线核算上下文</div>' +
        '<p style="color:var(--text-secondary)">责任人：<strong>' + escapeHtml(proj.manager || "系统管理员") + '</strong> · 口径：' + escapeHtml(proj.caliber_name || "标准核验口径") + '</p></div>' +
        '<div class="drawer-section"><div class="drawer-section-title">校验与流转说明</div><p style="color:var(--text-secondary)">' + escapeHtml(r.detail_note) + '</p></div>';
      const footerHtml = hasPermission("reconcile") && String(r.status).indexOf("已") !== 0
        ? '<button class="btn btn-primary" onclick="approveGenericRecord(\'' + escapeHtml(r.record_id) + '\')">确认核验</button>'
        : '<button class="btn btn-primary" onclick="closeDrawer()">关闭</button>';
      openDrawer("单据详情 · " + r.record_id, bodyHtml, footerHtml);
    }

    function approveGenericRecord(recId) {
      if (!hasPermission("reconcile")) { showToast("当前角色无核验操作权限"); return; }
      const r = (appState.data.records || []).find(function(item) { return item.record_id === recId; });
      if (!r) return;
      r.status = "已核验生效";
      r.metric_confirmed = Number(r.metric_confirmed || 0) + Number(r.metric_pending || 0) * 0.5;
      r.metric_pending = Math.round(Number(r.metric_pending || 0) * 0.5 * 100) / 100;
      r.updated_at = getNowTimeStr();
      saveState();
      closeDrawer();
      renderCurrentModule();
      showToast("单据 " + recId + " 已核验生效，统计指标已实时刷新！");
    }

    // =========================================================================
    // 模块 1：工作台总览 (Overview Dashboard)
    // =========================================================================
    function renderOverviewModule() {
      const d = appState.data;
      const cases = (d.cases || []).filter(matchesGlobalFilter);
      const batches = (d.ingestion_batches || []).filter(matchesGlobalFilter);
      const recons = (d.reconciliations || []).filter(matchesGlobalFilter);
      const comps = (d.compliance_reviews || []).filter(matchesGlobalFilter);
      const risks = (d.risk_items || []).filter(matchesGlobalFilter);

      let principalSum = 0;
      let totalDebtSum = 0;
      let repaidSum = 0;
      let pendingRepaidSum = 0;
      let validCaseCount = 0;
      let blockedCaseCount = 0;

      cases.forEach(function(c) {
        principalSum += Number(c.principal_amount || 0);
        totalDebtSum += Number(c.total_debt_amount || 0);
        repaidSum += Number(c.repaid_amount || 0);
        pendingRepaidSum += Number(c.pending_reconcile_amount || 0);
        if (c.admission_status === "硬性阻断") blockedCaseCount++;
        else validCaseCount++;
      });

      const principalRate = principalSum > 0 ? ((repaidSum / principalSum) * 100).toFixed(2) : "0.00";
      const totalDebtRate = totalDebtSum > 0 ? ((repaidSum / totalDebtSum) * 100).toFixed(2) : "0.00";

      let totalIngestedRows = 0;
      let totalZeroFixed = 0;
      batches.forEach(function(b) {
        totalIngestedRows += Number(b.total_rows || 0);
        totalZeroFixed += Number(b.leading_zero_fixed || 0);
      });

      const pendingReconCount = recons.filter(function(r) { return r.status === "待人工裁定"; }).length;
      const pendingCompCount = comps.filter(function(c) { return c.review_status === "待人工复核"; }).length;
      const openRiskCount = risks.filter(function(rk) { return rk.status !== "已闭环归档"; }).length;

      const passCnt = cases.filter(function(c) { return c.admission_status === "准入通过"; }).length;
      const pendingAdmCnt = cases.filter(function(c) { return c.admission_status === "待人工确认"; }).length;
      const reportsCount = (d.reports || []).filter(matchesGlobalFilter).length;

      // 渲染全链路全景视觉舞台（悬空节点卡 + 虚线飞线连接锚点，点击直达模块）
      let html = '<section class="visual-stage">' +
        '<div class="visual-stage-head">' +
          '<div class="card-title">数据中心全链路实时流水线</div>' +
          '<span class="cell-muted">点击任意环节节点下钻处理</span>' +
        '</div>' +
        '<svg class="stage-connector" viewBox="0 0 1000 22" preserveAspectRatio="none">' +
          '<line x1="100" y1="11" x2="900" y2="11" stroke="#E2E8F0" stroke-width="1.5" stroke-dasharray="5 5" />' +
          '<circle cx="100" cy="11" r="3" fill="#CBD5E1" />' +
          '<circle cx="300" cy="11" r="3" fill="#CBD5E1" />' +
          '<circle cx="500" cy="11" r="3" fill="' + (blockedCaseCount + pendingCompCount > 0 ? "#B45309" : "#CBD5E1") + '" />' +
          '<circle cx="700" cy="11" r="3" fill="#CBD5E1" />' +
          '<circle cx="900" cy="11" r="3" fill="' + (pendingReconCount > 0 ? getThemePrimary() : "#CBD5E1") + '" />' +
        '</svg>' +
        '<div class="visual-stage-nodes">' +
          '<button class="stage-node-card" onclick="switchModule(\'ingestion\')">' +
            '<div class="stage-node-top"><span class="stage-node-step"><span class="stage-node-dot"></span>多源资料采集</span></div>' +
            '<div class="stage-node-val num">' + totalIngestedRows.toLocaleString("zh-CN") + ' 行</div>' +
            '<div class="stage-node-meta">' + batches.length + ' 个接入批次</div>' +
          '</button>' +
          '<button class="stage-node-card" onclick="switchModule(\'ingestion\')">' +
            '<div class="stage-node-top"><span class="stage-node-step"><span class="stage-node-dot"></span>标准化清洗</span></div>' +
            '<div class="stage-node-val num">' + totalZeroFixed + ' 处</div>' +
            '<div class="stage-node-meta">前导零与字段自动纠偏</div>' +
          '</button>' +
          '<button class="stage-node-card" onclick="switchModule(\'assignment\')">' +
            '<div class="stage-node-top"><span class="stage-node-step"><span class="stage-node-dot ' + (blockedCaseCount + pendingCompCount > 0 ? 'warn' : '') + '"></span>准入与合规</span></div>' +
            '<div class="stage-node-val num">' + passCnt + ' / ' + cases.length + ' 户</div>' +
            '<div class="stage-node-meta">阻断 ' + blockedCaseCount + ' · 合规待核 ' + pendingCompCount + '</div>' +
          '</button>' +
          '<button class="stage-node-card" onclick="switchModule(\'assignment\')">' +
            '<div class="stage-node-top"><span class="stage-node-step"><span class="stage-node-dot"></span>智能分池分案</span></div>' +
            '<div class="stage-node-val num">' + formatWan(principalSum) + '</div>' +
            '<div class="stage-node-meta">' + (d.projects || []).length + ' 个甲方专案在管</div>' +
          '</button>' +
          '<button class="stage-node-card" onclick="switchModule(\'reconciliation\')">' +
            '<div class="stage-node-top"><span class="stage-node-step"><span class="stage-node-dot ' + (pendingReconCount > 0 ? 'focus' : '') + '"></span>对账与发布</span></div>' +
            '<div class="stage-node-val num">' + reportsCount + ' 份报表</div>' +
            '<div class="stage-node-meta">待裁定差异 ' + pendingReconCount + ' 笔</div>' +
          '</button>' +
        '</div>' +
      '</section>';

      // 渲染 4 项极简聚焦 KPI 指标带（墨黑主数字 + 柔灰 Sparkline，仅核心北极星保留主色强调）
      html += '<div class="kpi-grid">' +
        '<div class="kpi-card">' +
          '<div class="kpi-label"><span>在管委案本金总额</span></div>' +
          '<div class="kpi-top-row">' +
            '<div class="kpi-value num">' + formatMoney(principalSum) + '</div>' +
            renderSvgSparkline([168, 174, 182, 191, 196, Math.round(principalSum / 10000)], "#94A3B8") +
          '</div>' +
          '<div class="kpi-sub"><span>' + cases.length + ' 户在管 · 总额 ' + formatWan(totalDebtSum) + '</span></div>' +
        '</div>' +
        '<div class="kpi-card">' +
          '<div class="kpi-label"><span>已对账确认实收回款</span></div>' +
          '<div class="kpi-top-row">' +
            '<div class="kpi-value num" style="color:var(--primary)">' + formatMoney(repaidSum) + '</div>' +
            renderSvgSparkline([28, 34, 39, 44, 49, Math.round(repaidSum / 10000)], getThemePrimary()) +
          '</div>' +
          '<div class="kpi-sub"><span>本金口径 ' + principalRate + '% · 待对账 ' + formatWan(pendingRepaidSum) + '</span></div>' +
        '</div>' +
        '<div class="kpi-card">' +
          '<div class="kpi-label"><span>多源入库记录总量</span></div>' +
          '<div class="kpi-top-row">' +
            '<div class="kpi-value num">' + totalIngestedRows.toLocaleString("zh-CN") + '</div>' +
            renderSvgSparkline([820, 1450, 2100, 2950, 3680, totalIngestedRows], "#94A3B8") +
          '</div>' +
          '<div class="kpi-sub"><span>' + batches.length + ' 个批次 · 修复前导零 ' + totalZeroFixed + ' 处</span></div>' +
        '</div>' +
        '<div class="kpi-card">' +
          '<div class="kpi-label"><span>待核查与风险事项</span></div>' +
          '<div class="kpi-top-row">' +
            '<div class="kpi-value num">' + (pendingReconCount + pendingCompCount + openRiskCount) + ' 项</div>' +
            renderSvgSparkline([16, 14, 15, 12, 11, pendingReconCount + pendingCompCount + openRiskCount], "#94A3B8") +
          '</div>' +
          '<div class="kpi-sub"><span>对账 ' + pendingReconCount + ' · 合规 ' + pendingCompCount + ' · 风险 ' + openRiskCount + '</span></div>' +
        '</div>' +
      '</div>';

      // 中部非对称 Bento 可视化：柔雾主柱图 + 轻盈单色阶准入环形图
      const donutSegments = [
        { label: "准入通过", value: passCnt, color: getThemePrimary(), filterKey: "ALL" },
        { label: "待人工确认", value: pendingAdmCnt, color: "#94A3B8", filterKey: "PENDING_RECON" },
        { label: "硬性阻断", value: blockedCaseCount, color: "#E2E8F0", filterKey: "BLOCKED" }
      ];

      html += '<div class="chart-grid-bento">' +
        '<div class="card" style="margin-bottom:0">' +
          '<div class="card-header">' +
            '<div class="card-title">各甲方专案回款率对比</div>' +
            '<div class="segmented">' +
              '<button class="segmented-btn ' + (appState.overviewChartCaliber === "project_default" ? "active" : "") + '" onclick="setOverviewChartCaliber(\'project_default\')">契约口径</button>' +
              '<button class="segmented-btn ' + (appState.overviewChartCaliber === "principal" ? "active" : "") + '" onclick="setOverviewChartCaliber(\'principal\')">本金口径</button>' +
              '<button class="segmented-btn ' + (appState.overviewChartCaliber === "total" ? "active" : "") + '" onclick="setOverviewChartCaliber(\'total\')">总额口径</button>' +
            '</div>' +
          '</div>' +
          '<div class="card-body">' + renderProjectComparisonChart() + '</div>' +
        '</div>' +
        '<div class="card" style="margin-bottom:0">' +
          '<div class="card-header">' +
            '<div class="card-title">案件准入分布与待办队列</div>' +
          '</div>' +
          '<div class="card-body">' +
            renderSvgDonutChart(donutSegments, String(cases.length), "在管总户数", "setOverviewCaseFilter") +
            '<div style="margin-top:12px;border-top:1px solid var(--border);padding-top:10px">' + renderPendingQueueList() + '</div>' +
          '</div>' +
        '</div>' +
      '</div>';

      // 底部：7 列精简在管案件明细表
      const filteredCases = cases.filter(function(c) {
        if (appState.overviewCaseFilter === "ALL") return true;
        if (appState.overviewCaseFilter === "BLOCKED") return c.admission_status === "硬性阻断";
        if (appState.overviewCaseFilter === "PENDING_RECON") return Number(c.pending_reconcile_amount || 0) > 0;
        if (appState.overviewCaseFilter === "REPAID") return Number(c.repaid_amount || 0) > 0;
        return true;
      });

      html += '<div class="card">' +
        '<div class="card-header">' +
          '<div class="card-title">在管案件明细（' + filteredCases.length + ' 户）</div>' +
          '<div class="segmented">' +
            '<button class="segmented-btn ' + (appState.overviewCaseFilter === "ALL" ? "active" : "") + '" onclick="setOverviewCaseFilter(\'ALL\')">全部 (' + cases.length + ')</button>' +
            '<button class="segmented-btn ' + (appState.overviewCaseFilter === "REPAID" ? "active" : "") + '" onclick="setOverviewCaseFilter(\'REPAID\')">已回款</button>' +
            '<button class="segmented-btn ' + (appState.overviewCaseFilter === "PENDING_RECON" ? "active" : "") + '" onclick="setOverviewCaseFilter(\'PENDING_RECON\')">待对账</button>' +
            '<button class="segmented-btn ' + (appState.overviewCaseFilter === "BLOCKED" ? "active" : "") + '" onclick="setOverviewCaseFilter(\'BLOCKED\')">已阻断 (' + blockedCaseCount + ')</button>' +
          '</div>' +
        '</div>' +
        '<div class="table-wrap">' +
          '<table class="data-table">' +
            '<thead>' +
              '<tr>' +
                '<th>案件编号</th>' +
                '<th>所属专案</th>' +
                '<th>债务人</th>' +
                '<th>委案本金</th>' +
                '<th>已对账实收</th>' +
                '<th>准入状态</th>' +
                '<th>操作</th>' +
              '</tr>' +
            '</thead>' +
            '<tbody>';

      const pageSize = appState.pageSize;
      const totalPages = Math.max(1, Math.ceil(filteredCases.length / pageSize));
      const safePage = Math.min(Math.max(1, appState.overviewPage), totalPages);
      const start = (safePage - 1) * pageSize;
      const pageCases = filteredCases.slice(start, start + pageSize);

      if (pageCases.length === 0) {
        html += renderEmptyTableRow(7);
      } else {
        pageCases.forEach(function(c) {
          const admBadge = c.admission_status === "准入通过"
            ? "badge-success"
            : (c.admission_status === "硬性阻断" ? "badge-danger" : "badge-warning");
          html += '<tr class="clickable-row" onclick="openCaseDetailDrawer(\'' + escapeHtml(c.case_id) + '\')">' +
            '<td class="num"><strong>' + escapeHtml(c.case_id) + '</strong></td>' +
            '<td class="table-cell-ellipsis">' + escapeHtml(c.project_name) + '</td>' +
            '<td>' + escapeHtml(c.debtor_name) + '</td>' +
            '<td class="num">' + formatMoney(c.principal_amount) + '</td>' +
            '<td class="num" style="color:var(--success);font-weight:600">' + formatMoney(c.repaid_amount) + '</td>' +
            '<td><span class="badge ' + admBadge + '">' + escapeHtml(c.admission_status) + '</span></td>' +
            '<td><button class="btn btn-xs" onclick="event.stopPropagation();openCaseDetailDrawer(\'' + escapeHtml(c.case_id) + '\')">查看</button></td>' +
          '</tr>';
        });
      }

      html += '</tbody></table></div>' + renderPaginationBar(filteredCases.length, safePage, pageSize, "setOverviewPage") + '</div>';
      return html;
    }

    function renderProjectComparisonChart() {
      const d = appState.data;
      const projects = d.projects || [];
      const allCases = d.cases || [];

      const chartItems = projects.map(function(p) {
        const pCases = allCases.filter(function(c) { return c.project_id === p.project_id; });
        let pSum = 0, tSum = 0, rSum = 0;
        pCases.forEach(function(c) {
          pSum += Number(c.principal_amount || 0);
          tSum += Number(c.total_debt_amount || 0);
          rSum += Number(c.repaid_amount || 0);
        });
        const ratePrincipal = pSum > 0 ? (rSum / pSum) * 100 : 0;
        const rateTotal = tSum > 0 ? (rSum / tSum) * 100 : 0;
        return {
          name: p.project_name,
          shortName: p.project_name.split("·")[0].trim(),
          subLabel: p.caliber_code === "total_amount_ratio" ? "契约:总额" : "契约:本金",
          valA: appState.overviewChartCaliber === "total" ? rateTotal : ratePrincipal,
          valB: appState.overviewChartCaliber === "principal" ? ratePrincipal : rateTotal
        };
      });

      const labelA = appState.overviewChartCaliber === "total" ? "委案总额口径(%)" : "委案本金口径(%)";
      const labelB = appState.overviewChartCaliber === "principal" ? "委案本金口径(%)" : "委案总额口径(%)";
      return renderSvgGroupedBarChart(chartItems, labelA, labelB, true);
    }

    function renderPendingQueueList() {
      const d = appState.data || {};
      const items = [];

      (d.ingestion_batches || []).filter(matchesGlobalFilter).forEach(function(b) {
        if (b.status !== "已入库生效") {
          items.push({
            tag: "资料清洗",
            badge: "badge-warning",
            title: b.project_name + " 批次 " + b.batch_id + "（" + b.status + "，含 " + b.conflict_rows + " 处冲突）",
            actionText: "前往清洗确认",
            onClick: "switchModule('ingestion')"
          });
        }
      });

      (d.compliance_reviews || []).filter(matchesGlobalFilter).forEach(function(c) {
        if (c.review_status === "待人工复核" || c.review_status === "待补充上下文") {
          items.push({
            tag: "合规复核",
            badge: c.risk_level === "高危" ? "badge-danger" : "badge-warning",
            title: c.project_name + " 坐席 " + c.collector_name + "（" + c.review_status + "）",
            actionText: "立即核听裁定",
            onClick: "switchModule('assignment'); setAssignmentSubTab('compliance')"
          });
        }
      });

      (d.reconciliations || []).filter(matchesGlobalFilter).forEach(function(r) {
        if (r.status === "待人工裁定") {
          items.push({
            tag: "双向对账",
            badge: "badge-danger",
            title: r.project_name + " 对账单 " + r.recon_id + "（" + r.category + "，差额 " + formatMoney(r.diff_amount) + "）",
            actionText: "前往对账核销",
            onClick: "switchModule('reconciliation')"
          });
        }
      });

      (d.due_diligence_tasks || []).filter(matchesGlobalFilter).forEach(function(dd) {
        if (dd.status !== "已完成整理可流转") {
          items.push({
            tag: "尽调匹配",
            badge: "badge-info",
            title: dd.package_name + "（待人工核销 " + (dd.multi_candidate_count || 0) + " 户多候选）",
            actionText: "逐户核对冲突",
            onClick: "switchModule('archive'); setArchiveSubTab('duediligence')"
          });
        }
      });

      if (items.length === 0) {
        return '<div style="padding:18px 8px;text-align:center;color:var(--success);font-weight:600">所有待办事项已处理完毕</div>';
      }

      let html = "";
      items.slice(0, 3).forEach(function(it) {
        html += '<div style="display:flex;align-items:center;justify-content:space-between;gap:10px;padding:7px 0;border-bottom:1px solid var(--border)">' +
          '<span style="font-size:13px;color:var(--text-main);overflow:hidden;text-overflow:ellipsis;white-space:nowrap">' + escapeHtml(it.title) + '</span>' +
          '<button class="btn btn-xs" onclick="' + it.onClick + '">' + it.actionText + ' →</button>' +
        '</div>';
      });
      return html;
    }

    function setOverviewChartCaliber(mode) {
      appState.overviewChartCaliber = mode;
      renderCurrentModule();
    }

    function setOverviewCaseFilter(filterKey) {
      appState.overviewCaseFilter = filterKey;
      renderCurrentModule();
    }

    function openCaseDetailDrawer(caseId) {
      const c = (appState.data.cases || []).find(function(item) { return item.case_id === caseId; });
      if (!c) return;
      const proj = (appState.data.projects || []).find(function(p) { return p.project_id === c.project_id; }) || {};
      const bodyHtml =
        '<div class="kv-grid">' +
          '<div><div class="kv-item-label">案件唯一编号</div><div class="kv-item-val num">' + escapeHtml(c.case_id) + '</div></div>' +
          '<div><div class="kv-item-label">原始合同编号</div><div class="kv-item-val num">' + escapeHtml(c.contract_no) + '</div></div>' +
          '<div><div class="kv-item-label">所属甲方专案</div><div class="kv-item-val">' + escapeHtml(c.project_name) + '</div></div>' +
          '<div><div class="kv-item-label">来源入库批次</div><div class="kv-item-val num">' + escapeHtml(c.batch_id) + '</div></div>' +
          '<div><div class="kv-item-label">债务人姓名 / 城市</div><div class="kv-item-val">' + escapeHtml(c.debtor_name) + '（' + escapeHtml(c.city) + '）</div></div>' +
          '<div><div class="kv-item-label">脱敏证件号 / 电话</div><div class="kv-item-val num">' + escapeHtml(c.id_card_masked) + ' / ' + escapeHtml(c.phone_masked) + '</div></div>' +
          '<div><div class="kv-item-label">委案本金</div><div class="kv-item-val num">' + formatMoney(c.principal_amount) + '</div></div>' +
          '<div><div class="kv-item-label">委案总金额(含息费)</div><div class="kv-item-val num">' + formatMoney(c.total_debt_amount) + '</div></div>' +
          '<div><div class="kv-item-label">已对账确认实收</div><div class="kv-item-val num" style="color:var(--success)">' + formatMoney(c.repaid_amount) + '</div></div>' +
          '<div><div class="kv-item-label">待对账挂账金额</div><div class="kv-item-val num" style="color:var(--warning)">' + formatMoney(c.pending_reconcile_amount) + '</div></div>' +
        '</div>' +
        '<div class="drawer-section"><div class="drawer-section-title">准入校验与分案策略留痕</div>' +
          '<p style="margin-bottom:8px"><strong>当前准入状态：</strong>' + escapeHtml(c.admission_status) + '（' + escapeHtml(c.collection_status) + '）</p>' +
          '<p style="margin-bottom:8px"><strong>判定依据：</strong>' + escapeHtml(c.admission_reason) + '</p>' +
          '<p style="margin-bottom:8px"><strong>承接坐席：</strong>' + escapeHtml(c.assigned_collector) + '（' + escapeHtml(c.assigned_group) + '）</p>' +
          '<p style="margin-bottom:8px"><strong>方案 A / B 建议：</strong>' + escapeHtml(c.scheme_a_collector) + ' / ' + escapeHtml(c.scheme_b_collector) + '</p>' +
          '<p style="margin-bottom:8px"><strong>项目主键规则：</strong>' + escapeHtml(proj.primary_key_rule || "标准合同号主键") + '</p>' +
          '<p><strong>考核口径：</strong>' + escapeHtml(proj.caliber_formula || "") + '</p>' +
        '</div>';

      const footerHtml =
        '<button class="btn" onclick="toggleCaseAdmissionStatus(\'' + escapeHtml(c.case_id) + '\')">' +
          (c.admission_status === "硬性阻断" ? "解除阻断并恢复准入" : "设为硬性阻断(暂停催收)") +
        '</button>' +
        '<button class="btn btn-primary" onclick="closeDrawer()">完成</button>';

      openDrawer("案件详情 · " + c.case_id, bodyHtml, footerHtml);
    }

    function toggleCaseAdmissionStatus(caseId) {
      if (!hasPermission("assign_confirm")) {
        showToast("权限不足：当前角色无权修改案件准入阻断状态");
        return;
      }
      const c = (appState.data.cases || []).find(function(item) { return item.case_id === caseId; });
      if (!c) return;
      if (c.admission_status === "硬性阻断") {
        c.admission_status = "准入通过";
        c.admission_reason = "人工复核解除阻断，恢复正常分案与跟进";
        c.collection_status = "跟进中";
        c.assigned_collector = c.scheme_a_collector !== "不参与分案" ? c.scheme_a_collector : "王强";
      } else {
        c.admission_status = "硬性阻断";
        c.admission_reason = "人工复核标记为硬性阻断，暂停外呼分案";
        c.collection_status = "暂停催收";
        c.assigned_collector = "未分配（已阻断）";
      }
      saveState();
      closeDrawer();
      renderCurrentModule();
      showToast("已更新案件 " + caseId + " 的准入状态为：" + c.admission_status);
    }

    // =========================================================================
    // 模块 2：多源资料入库与标准化清洗 (Ingestion & Field Mapping)
    // =========================================================================
    function renderIngestionModule() {
      const batches = (appState.data.ingestion_batches || []).filter(matchesGlobalFilter);
      const channels = ["ALL", "运营中心甲方委案包", "业务员日常跟进资料", "邮件与工作微信文件", "尽调资料包", "历史报表归档"];

      let totalSum = 0, validSum = 0, dupSum = 0, confSum = 0;
      const channelCounts = {};
      batches.forEach(function(b) {
        totalSum += Number(b.total_rows || 0);
        validSum += Number(b.valid_rows || 0);
        dupSum += Number(b.duplicate_rows || 0);
        confSum += Number(b.conflict_rows || 0) + Number(b.missing_rows || 0);
        channelCounts[b.source_channel] = (channelCounts[b.source_channel] || 0) + Number(b.total_rows || 0);
      });

      const funnelSteps = [
        { label: "原始导入总行数", value: totalSum, color: getThemePrimary(), filterKey: "ALL" },
        { label: "去重后有效行", value: validSum, color: "#0284C7", filterKey: "ALL" },
        { label: "主键去重拦截", value: dupSum, color: "#D97706", filterKey: "ALL" },
        { label: "冲突/缺失待审", value: confSum, color: "#DC2626", filterKey: "业务员日常跟进资料" }
      ];
      const channelBars = Object.keys(channelCounts).map(function(ch) {
        return { label: ch.slice(0, 7), value: channelCounts[ch], filterKey: ch };
      });

      let html = '<div class="chart-grid-2">' +
        '<div class="card" style="margin-bottom:0"><div class="card-header"><div class="card-title">数据清洗转化漏斗</div></div>' +
          '<div class="card-body">' + renderSvgFunnelChart(funnelSteps, "setIngestionChannelFilter") + '</div></div>' +
        '<div class="card" style="margin-bottom:0"><div class="card-header"><div class="card-title">各来源渠道入库量</div></div>' +
          '<div class="card-body">' + renderSvgHorizontalBarChart(channelBars, 0, " 行", "setIngestionChannelFilter") + '</div></div>' +
      '</div>';

      const filtered = batches.filter(function(b) {
        if (appState.ingestionChannelFilter === "ALL") return true;
        return b.source_channel === appState.ingestionChannelFilter;
      });

      html += '<div class="filter-row">' +
        '<div class="segmented">';
      channels.forEach(function(ch) {
        const label = ch === "ALL" ? "全部 (" + batches.length + ")" : ch.split(/[（(]/)[0];
        html += '<button class="segmented-btn ' + (appState.ingestionChannelFilter === ch ? "active" : "") + '" onclick="setIngestionChannelFilter(\'' + ch + '\')">' + escapeHtml(label) + '</button>';
      });
      html += '</div>' +
        '<button class="btn btn-primary" onclick="openNewBatchModal()">+ 登记入库批次</button>' +
      '</div>';

      html += '<div class="card">' +
        '<div class="card-header"><div class="card-title">多源资料入库台账（' + filtered.length + ' 批）</div></div>' +
        '<div class="table-wrap">' +
          '<table class="data-table">' +
            '<thead>' +
              '<tr>' +
                '<th>批次编号</th>' +
                '<th>来源渠道</th>' +
                '<th>原始文件名</th>' +
                '<th>有效 / 总行数</th>' +
                '<th>冲突/缺失</th>' +
                '<th>批次状态</th>' +
                '<th>操作</th>' +
              '</tr>' +
            '</thead>' +
            '<tbody>';

      if (filtered.length === 0) {
        html += renderEmptyTableRow(7);
      } else {
        filtered.forEach(function(b) {
          const stBadge = b.status === "已入库生效"
            ? "badge-success"
            : (b.status === "异常退回补件" ? "badge-danger" : "badge-warning");
          html += '<tr class="clickable-row" onclick="openBatchMappingDrawer(\'' + escapeHtml(b.batch_id) + '\')">' +
            '<td class="num"><strong>' + escapeHtml(b.batch_id) + '</strong></td>' +
            '<td class="table-cell-ellipsis">' + escapeHtml(b.source_channel) + '</td>' +
            '<td class="table-cell-ellipsis" title="' + escapeHtml(b.file_name) + '">' + escapeHtml(b.file_name) + '</td>' +
            '<td class="num">' + b.valid_rows + ' / ' + b.total_rows + '</td>' +
            '<td class="num" style="color:' + (b.conflict_rows + b.missing_rows > 0 ? 'var(--danger);font-weight:600' : 'var(--text-muted)') + '">' + (b.conflict_rows + b.missing_rows) + '</td>' +
            '<td><span class="badge ' + stBadge + '">' + escapeHtml(b.status) + '</span></td>' +
            '<td>' +
              '<div style="display:flex;gap:6px">' +
                '<button class="btn btn-xs" onclick="event.stopPropagation();openBatchMappingDrawer(\'' + escapeHtml(b.batch_id) + '\')">查看</button>' +
                (b.status !== "已入库生效"
                  ? '<button class="btn btn-xs btn-primary" onclick="event.stopPropagation();approveBatchIngestion(\'' + escapeHtml(b.batch_id) + '\')">确认入库</button>'
                  : '') +
              '</div>' +
            '</td>' +
          '</tr>';
        });
      }

      html += '</tbody></table></div></div>';
      return html;
    }

    function setIngestionChannelFilter(ch) {
      appState.ingestionChannelFilter = ch;
      renderCurrentModule();
    }

    function openBatchMappingDrawer(batchId) {
      const b = (appState.data.ingestion_batches || []).find(function(item) { return item.batch_id === batchId; });
      if (!b) return;

      let mappingRows = "";
      (b.field_mappings || []).forEach(function(m) {
        mappingRows += '<tr>' +
          '<td><strong>' + escapeHtml(m.source_field) + '</strong></td>' +
          '<td><span class="badge badge-indigo">' + escapeHtml(m.standard_field) + '</span></td>' +
          '<td class="num">' + escapeHtml(m.sample_raw) + ' → <strong>' + escapeHtml(m.sample_clean) + '</strong></td>' +
          '<td><span class="badge ' + (m.status === "已对齐" ? "badge-success" : "badge-warning") + '">' + escapeHtml(m.status) + '</span></td>' +
        '</tr>';
      });

      let anomalyRows = "";
      if (!b.anomalies || b.anomalies.length === 0) {
        anomalyRows = '<div class="cell-muted">当前批次未检测到跨渠道字段冲突或关键要素缺失。</div>';
      } else {
        anomalyRows = '<div class="table-wrap"><table class="data-table"><thead><tr><th>定位行</th><th>债务人</th><th>异常类型</th><th>原始冲突值</th><th>人工纠偏确认值</th><th>状态</th></tr></thead><tbody>';
        b.anomalies.forEach(function(a, idx) {
          const curFix = a.resolved_value || a.suggested_fix;
          anomalyRows += '<tr>' +
            '<td class="num">' + escapeHtml(a.row_ref) + '</td>' +
            '<td><strong>' + escapeHtml(a.debtor_name) + '</strong></td>' +
            '<td><span class="badge badge-warning">' + escapeHtml(a.issue_type) + '</span></td>' +
            '<td style="max-width:200px">' + escapeHtml(a.raw_value) + '</td>' +
            '<td><input type="text" class="text-input" style="min-width:160px;padding:4px 8px;font-size:var(--text-sm)" id="anomalyFix_' + idx + '" value="' + escapeHtml(curFix) + '" /></td>' +
            '<td><span class="badge ' + (a.resolution_status === "已确认修正" ? "badge-success" : "badge-warning") + '">' + escapeHtml(a.resolution_status) + '</span></td>' +
          '</tr>';
        });
        anomalyRows += '</tbody></table></div>';
      }

      const rawExcerptHtml = b.raw_source_excerpt
        ? '<div class="source-compare-box">' +
            '<div class="source-raw-panel"><strong style="display:inline-flex;align-items:center;gap:6px">' + ICONS.file + ' 原始文本 / 邮件 / 企微截图抽取原件</strong><div style="margin-top:6px">' + escapeHtml(b.raw_source_excerpt) + '</div></div>' +
            '<div class="source-raw-panel" style="background:#FFFFFF"><strong style="display:inline-flex;align-items:center;gap:6px">' + ICONS.sliders + ' 清洗引擎自动识别结果</strong><div style="margin-top:6px">' + escapeHtml(b.quality_note) + '</div><div class="cell-muted" style="margin-top:6px">映射规则：' + escapeHtml(b.mapping_version) + '</div></div>' +
          '</div>'
        : '';

      const bodyHtml =
        '<div class="kv-grid">' +
          '<div><div class="kv-item-label">批次编号</div><div class="kv-item-val num">' + escapeHtml(b.batch_id) + '</div></div>' +
          '<div><div class="kv-item-label">来源渠道</div><div class="kv-item-val">' + escapeHtml(b.source_channel) + '</div></div>' +
          '<div><div class="kv-item-label">原始文件名</div><div class="kv-item-val">' + escapeHtml(b.file_name) + '</div></div>' +
          '<div><div class="kv-item-label">清洗质量摘要</div><div class="kv-item-val">' + escapeHtml(b.quality_note) + '</div></div>' +
        '</div>' +
        rawExcerptHtml +
        '<div class="drawer-section"><div class="drawer-section-title">字段映射转换规则</div>' +
        '<div class="table-wrap"><table class="data-table"><thead><tr><th>原始表字段</th><th>中心标准字段</th><th>样本转换</th><th>状态</th></tr></thead><tbody>' +
        mappingRows + '</tbody></table></div></div>' +
        '<div class="drawer-section"><div class="drawer-section-title">异常与冲突纠偏明细</div>' +
        anomalyRows + '</div>';

      const footerHtml =
        (b.status !== "已入库生效" && hasPermission("ingest_confirm")
          ? '<button class="btn btn-danger-outline" onclick="rejectBatchIngestion(\'' + escapeHtml(b.batch_id) + '\')">退回补件</button>' +
            '<button class="btn btn-primary" onclick="approveBatchIngestion(\'' + escapeHtml(b.batch_id) + '\')">保存纠偏并确认入库</button>'
          : '<button class="btn btn-primary" onclick="closeDrawer()">关闭</button>');

      openDrawer("批次清洗与原件对照审阅 · " + b.batch_id, bodyHtml, footerHtml);
    }

    function approveBatchIngestion(batchId) {
      if (!hasPermission("ingest_confirm")) {
        showToast("权限不足：当前角色无权审批资料入库");
        return;
      }
      const b = (appState.data.ingestion_batches || []).find(function(item) { return item.batch_id === batchId; });
      if (!b) return;
      b.status = "已入库生效";
      (b.field_mappings || []).forEach(function(m) { m.status = "已对齐"; });
      (b.anomalies || []).forEach(function(a, idx) {
        const inp = document.getElementById("anomalyFix_" + idx);
        if (inp && inp.value.trim()) a.resolved_value = inp.value.trim();
        a.resolution_status = "已确认修正";
      });

      // 真联动：将入库批次的新增有效记录真实合入 cases 案件池，同步更新报表与总览 KPI
      const cases = appState.data.cases || [];
      const prefix = (b.project_id || "PRJ-NEW-01").split("-")[1] || "NEW";
      const newCaseId = prefix + "-IN-" + String(cases.length + 1).padStart(4, "0");
      const alreadyMerged = cases.some(function(c) { return c.batch_id === batchId && c.case_id.indexOf("-IN-") !== -1; });
      if (!alreadyMerged) {
        cases.unshift({
          case_id: newCaseId,
          contract_no: "CTR-" + prefix + "-" + (9000 + cases.length),
          project_id: b.project_id,
          project_name: b.project_name,
          batch_id: b.batch_id,
          debtor_name: "孙*明",
          id_card_masked: "320105199004****33",
          phone_masked: "139****" + (4000 + cases.length),
          city: "南京市",
          overdue_stage: "M2",
          overdue_days: 58,
          principal_amount: 32000.00,
          total_debt_amount: 36800.00,
          repaid_amount: 0.00,
          pending_reconcile_amount: b.source_channel === "业务员日常跟进资料" ? 3200.00 : 0.00,
          admission_status: b.source_channel === "邮件与工作微信文件" ? "硬性阻断" : "准入通过",
          admission_reason: "来自批次 " + b.batch_id + " 人工核对入库生效",
          assigned_group: "华东一组",
          assigned_collector: b.source_channel === "邮件与工作微信文件" ? "未分配（已阻断）" : "王强",
          scheme_a_collector: "王强",
          scheme_b_collector: "李娜",
          collection_status: b.source_channel === "邮件与工作微信文件" ? "暂停催收" : "跟进中",
          last_follow_time: getNowTimeStr(),
          updated_at: getNowTimeStr()
        });
      }

      saveState();
      closeDrawer();
      renderCurrentModule();
      showToast("批次 " + batchId + " 已完成原件纠偏并合并进入案件池，KPI 与报表已联动重算！");
    }

    function rejectBatchIngestion(batchId) {
      if (!hasPermission("ingest_confirm")) {
        showToast("权限不足：当前角色无权退回批次");
        return;
      }
      const b = (appState.data.ingestion_batches || []).find(function(item) { return item.batch_id === batchId; });
      if (!b) return;
      b.status = "异常退回补件";
      saveState();
      closeDrawer();
      renderCurrentModule();
      showToast("已将批次 " + batchId + " 标记为异常退回补件");
    }

    function openNewBatchModal() {
      const projects = appState.data.projects || [];
      let projOpts = "";
      projects.forEach(function(p) {
        projOpts += '<option value="' + escapeHtml(p.project_id) + '">' + escapeHtml(p.project_name) + '</option>';
      });

      const bodyHtml =
        '<div class="form-row">' +
          '<label>所属甲方专案</label>' +
          '<select id="newBatchProject">' + projOpts + '</select>' +
        '</div>' +
        '<div class="form-row">' +
          '<label>资料来源渠道</label>' +
          '<select id="newBatchChannel">' +
            '<option value="运营中心甲方委案包">运营中心甲方委案包</option>' +
            '<option value="业务员日常跟进资料">业务员日常跟进资料</option>' +
            '<option value="邮件与工作微信文件">邮件与工作微信文件</option>' +
            '<option value="尽调资料包">尽调资料包</option>' +
          '</select>' +
        '</div>' +
        '<div class="form-row">' +
          '<label>上传文件名称</label>' +
          '<input type="text" id="newBatchFileName" value="江苏银行_20261025_补充调案与回款台账.xlsx" />' +
        '</div>' +
        '<div class="form-row">' +
          '<label>预扫描总记录数</label>' +
          '<input type="number" id="newBatchRows" value="150" />' +
        '</div>';

      const footerHtml =
        '<button class="btn" onclick="closeModal()">取消</button>' +
        '<button class="btn btn-primary" onclick="submitNewBatchModal()">启动字段映射与清洗入库</button>';

      openModal("登记新资料入库批次", bodyHtml, footerHtml);
    }

    function submitNewBatchModal() {
      const projId = document.getElementById("newBatchProject").value;
      const channel = document.getElementById("newBatchChannel").value;
      const fileName = document.getElementById("newBatchFileName").value.trim() || "未命名资料表.xlsx";
      const totalRows = Math.max(10, parseInt(document.getElementById("newBatchRows").value || "120", 10));
      const proj = (appState.data.projects || []).find(function(p) { return p.project_id === projId; }) || appState.data.projects[0];

      const newId = "BAT-20261025-0" + ((appState.data.ingestion_batches || []).length + 1);
      appState.data.ingestion_batches.unshift({
        batch_id: newId,
        project_id: proj.project_id,
        project_name: proj.project_name,
        source_channel: channel,
        file_name: fileName,
        upload_time: "2026-10-25 15:10",
        uploader: getCurrentRole().user_name || "当前操作员",
        total_rows: totalRows,
        valid_rows: totalRows - 3,
        duplicate_rows: 2,
        conflict_rows: 1,
        missing_rows: 0,
        unit_converted_rows: totalRows,
        leading_zero_fixed: 9,
        status: "待清洗确认",
        mapping_version: "MAP-AUTO-v3.0",
        quality_note: "已完成预扫描，自动识别 9 处编号前导零保护与 2 条重复主键记录。",
        field_mappings: [
          {
            source_field: "借据号/合同号",
            standard_field: "contract_no (合同编号)",
            sample_raw: "0098123",
            sample_clean: "CTR-0098123",
            transform_rule: "保留前导零并对齐项目标准复合主键",
            status: "已对齐"
          }
        ],
        anomalies: [
          {
            row_ref: "第 27 行",
            debtor_name: "周*亮",
            issue_type: "同名异义字段拦截",
            raw_value: "存在未附银行流水的手填回款 5,000 元",
            suggested_fix: "自动转入『待对账回款』字段，防止污染正式实收",
            resolution_status: "待人工确认"
          }
        ]
      });

      saveState();
      closeModal();
      renderCurrentModule();
      showToast("已创建入库批次 " + newId + " 并完成自动预清洗！");
    }

    // =========================================================================
    // 模块 3：准入分案与合规复核 (Case Admission, A/B Sandbox & Compliance)
    // =========================================================================
    function renderAssignmentModule() {
      const subTab = appState.assignmentSubTab;
      let html = '<div class="subtab-bar">' +
        '<button class="subtab-btn ' + (subTab === "sandbox" ? "active" : "") + '" onclick="setAssignmentSubTab(\'sandbox\')"><span style="display:inline-flex;align-items:center;gap:6px">' + ICONS.scale + ' 案件准入与智能分案</span></button>' +
        '<button class="subtab-btn ' + (subTab === "compliance" ? "active" : "") + '" onclick="setAssignmentSubTab(\'compliance\')"><span style="display:inline-flex;align-items:center;gap:6px">' + ICONS.shield + ' 作业文本合规复核</span></button>' +
      '</div>';

      if (subTab === "compliance") {
        html += renderComplianceSubView();
      } else {
        html += renderAssignmentSandboxSubView();
      }
      return html;
    }

    function setAssignmentSubTab(tabKey) {
      appState.assignmentSubTab = tabKey;
      renderCurrentModule();
    }

    function renderAssignmentSandboxSubView() {
      const d = appState.data;
      const collectors = d.collectors || [];
      const cases = (d.cases || []).filter(matchesGlobalFilter);

      // 顶部 A/B 分案策略与坐席负载上限控制条（紧凑无说明废话）
      let html = '<div class="filter-row">' +
        '<div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap">' +
          '<div class="segmented">' +
            '<button class="segmented-btn ' + (appState.activeScheme === "A" ? "active" : "") + '" onclick="switchAssignmentScheme(\'A\')">方案 A：负载均衡</button>' +
            '<button class="segmented-btn ' + (appState.activeScheme === "B" ? "active" : "") + '" onclick="switchAssignmentScheme(\'B\')">方案 B：专长优先</button>' +
          '</div>' +
          '<div class="control-group">' +
            '<span class="control-label">日上限微调：</span>' +
            '<button class="btn btn-xs" onclick="adjustCollectorCap(-5)">-5</button>' +
            '<span class="num" style="font-weight:600;min-width:44px;text-align:center">' + (appState.customCapDelta >= 0 ? "+" + appState.customCapDelta : appState.customCapDelta) + ' 户</span>' +
            '<button class="btn btn-xs" onclick="adjustCollectorCap(5)">+5</button>' +
          '</div>' +
        '</div>' +
        '<button class="btn btn-primary" onclick="applyAssignmentSchemeToCases()">确认下发分案</button>' +
      '</div>';

      // 图表优先：坐席负荷对比图 + 案件准入结构环形图（彻底替代 8 个边框卡片）
      const validPool = cases.filter(function(c) { return c.admission_status === "准入通过"; });
      const avgCap = collectors.length > 0 ? Math.max(15, collectors[0].max_cap + appState.customCapDelta) : 45;
      const collectorBars = collectors.map(function(col) {
        const simCases = validPool.filter(function(c) {
          const target = appState.activeScheme === "A" ? c.scheme_a_collector : c.scheme_b_collector;
          return target === col.name;
        }).length;
        const effectiveCap = Math.max(15, col.max_cap + appState.customCapDelta);
        return {
          label: col.name + " (" + col.specialty_stage + ")",
          value: simCases,
          color: simCases > effectiveCap ? "#B91C1C" : getThemePrimary()
        };
      });

      const passCnt = validPool.length;
      const blockCnt = cases.filter(function(c) { return c.admission_status === "硬性阻断"; }).length;
      const pendCnt = cases.filter(function(c) { return c.admission_status === "待人工确认"; }).length;
      const admDonut = [
        { label: "准入通过", value: passCnt, color: "#16A34A", filterKey: "准入通过" },
        { label: "待人工确认", value: pendCnt, color: "#D97706", filterKey: "待人工确认" },
        { label: "硬性阻断", value: blockCnt, color: "#DC2626", filterKey: "硬性阻断" }
      ];

      html += '<div class="chart-grid-bento">' +
        '<div class="card" style="margin-bottom:0"><div class="card-header"><div class="card-title">坐席预演负荷分布</div></div>' +
          '<div class="card-body">' + renderSvgHorizontalBarChart(collectorBars, avgCap, " 户", null) + '</div></div>' +
        '<div class="card" style="margin-bottom:0"><div class="card-header"><div class="card-title">准入校验结构</div></div>' +
          '<div class="card-body">' + renderSvgDonutChart(admDonut, String(cases.length), "案件总数", "setAssignmentAdmissionFilter") + '</div></div>' +
      '</div>';

      // 案件准入校验与分案预览表（严格 7 列单行）
      const filteredCases = cases.filter(function(c) {
        if (appState.assignmentAdmissionFilter === "ALL") return true;
        return c.admission_status === appState.assignmentAdmissionFilter;
      });

      html += '<div class="card">' +
        '<div class="card-header">' +
          '<div class="card-title">分案对照明细（' + filteredCases.length + ' 户）</div>' +
          '<div class="segmented">' +
            '<button class="segmented-btn ' + (appState.assignmentAdmissionFilter === "ALL" ? "active" : "") + '" onclick="setAssignmentAdmissionFilter(\'ALL\')">全部 (' + cases.length + ')</button>' +
            '<button class="segmented-btn ' + (appState.assignmentAdmissionFilter === "准入通过" ? "active" : "") + '" onclick="setAssignmentAdmissionFilter(\'准入通过\')">准入通过</button>' +
            '<button class="segmented-btn ' + (appState.assignmentAdmissionFilter === "硬性阻断" ? "active" : "") + '" onclick="setAssignmentAdmissionFilter(\'硬性阻断\')">硬性阻断</button>' +
            '<button class="segmented-btn ' + (appState.assignmentAdmissionFilter === "待人工确认" ? "active" : "") + '" onclick="setAssignmentAdmissionFilter(\'待人工确认\')">待确认</button>' +
          '</div>' +
        '</div>' +
        '<div class="table-wrap">' +
          '<table class="data-table">' +
            '<thead>' +
              '<tr>' +
                '<th>案件编号</th>' +
                '<th>所属专案</th>' +
                '<th>债务人</th>' +
                '<th>委案本金</th>' +
                '<th>当前坐席</th>' +
                '<th>准入状态</th>' +
                '<th>操作</th>' +
              '</tr>' +
            '</thead>' +
            '<tbody>';

      const pageSize = appState.pageSize;
      const totalPages = Math.max(1, Math.ceil(filteredCases.length / pageSize));
      const safePage = Math.min(Math.max(1, appState.assignmentPage), totalPages);
      const start = (safePage - 1) * pageSize;
      const pageRows = filteredCases.slice(start, start + pageSize);

      if (pageRows.length === 0) {
        html += renderEmptyTableRow(7);
      } else {
        pageRows.forEach(function(c) {
          const badgeCls = c.admission_status === "准入通过"
            ? "badge-success"
            : (c.admission_status === "硬性阻断" ? "badge-danger" : "badge-warning");
          html += '<tr class="clickable-row" onclick="openCaseDetailDrawer(\'' + escapeHtml(c.case_id) + '\')">' +
            '<td class="num"><strong>' + escapeHtml(c.case_id) + '</strong></td>' +
            '<td class="table-cell-ellipsis">' + escapeHtml(c.project_name) + '</td>' +
            '<td>' + escapeHtml(c.debtor_name) + '</td>' +
            '<td class="num">' + formatMoney(c.principal_amount) + '</td>' +
            '<td><strong style="color:var(--primary)">' + escapeHtml(c.assigned_collector) + '</strong></td>' +
            '<td><span class="badge ' + badgeCls + '">' + escapeHtml(c.admission_status) + '</span></td>' +
            '<td><button class="btn btn-xs" onclick="event.stopPropagation();openCaseDetailDrawer(\'' + escapeHtml(c.case_id) + '\')">查看</button></td>' +
          '</tr>';
        });
      }

      html += '</tbody></table></div>' + renderPaginationBar(filteredCases.length, safePage, pageSize, "setAssignmentPage") + '</div>';
      return html;
    }

    function switchAssignmentScheme(scheme) {
      appState.activeScheme = scheme;
      renderCurrentModule();
      showToast("已切换分案沙箱预览至：方案 " + scheme);
    }

    function adjustCollectorCap(delta) {
      appState.customCapDelta += delta;
      renderCurrentModule();
    }

    function setAssignmentAdmissionFilter(f) {
      appState.assignmentAdmissionFilter = f;
      renderCurrentModule();
    }

    function applyAssignmentSchemeToCases() {
      if (!hasPermission("assign_confirm")) {
        showToast("权限不足：当前角色无权下发分案清单");
        return;
      }
      const scheme = appState.activeScheme;
      let updated = 0;
      (appState.data.cases || []).forEach(function(c) {
        if (c.admission_status === "准入通过") {
          c.assigned_collector = scheme === "A" ? c.scheme_a_collector : c.scheme_b_collector;
          updated++;
        }
      });
      saveState();
      renderCurrentModule();
      showToast("已按【方案 " + scheme + "】正式下发 " + updated + " 户准入通过案件的分案清单！");
    }

    // 二级视图 3B：外呼与企微文本合规复核（支持确认违规生成风险单、标记误报、退回补充上下文）
    function renderComplianceSubView() {
      const reviews = (appState.data.compliance_reviews || []).filter(matchesGlobalFilter);
      const pendingCnt = reviews.filter(function(r) { return r.review_status === "待人工复核"; }).length;
      const violationCnt = reviews.filter(function(r) { return r.review_status === "确认违规"; }).length;
      const fpCnt = reviews.filter(function(r) { return r.review_status === "判定误报"; }).length;
      const needCtxCnt = reviews.filter(function(r) { return r.review_status === "待补充上下文"; }).length;

      const filtered = reviews.filter(function(r) {
        if (appState.complianceStatusFilter === "ALL") return true;
        return r.review_status === appState.complianceStatusFilter;
      });

      const compDonut = [
        { label: "待人工复核", value: pendingCnt, color: "#D97706", filterKey: "待人工复核" },
        { label: "确认违规", value: violationCnt, color: "#DC2626", filterKey: "确认违规" },
        { label: "误报剔除", value: fpCnt, color: "#16A34A", filterKey: "判定误报" },
        { label: "待补充上下文", value: needCtxCnt, color: "#0284C7", filterKey: "待补充上下文" }
      ];
      const riskMap = { "高危": 0, "中危": 0, "低危提示": 0 };
      reviews.forEach(function(r) { riskMap[r.risk_level] = (riskMap[r.risk_level] || 0) + 1; });
      const riskBars = [
        { label: "高危拦截", value: riskMap["高危"] || 0, color: "#DC2626" },
        { label: "中危提示", value: riskMap["中危"] || 0, color: "#D97706" },
        { label: "低危抽检", value: riskMap["低危提示"] || 0, color: getThemePrimary() }
      ];

      let html = '<div class="chart-grid-2">' +
        '<div class="card" style="margin-bottom:0"><div class="card-header"><div class="card-title">合规复核结论分布</div></div>' +
          '<div class="card-body">' + renderSvgDonutChart(compDonut, String(reviews.length), "质检总条数", "setComplianceStatusFilter") + '</div></div>' +
        '<div class="card" style="margin-bottom:0"><div class="card-header"><div class="card-title">风险等级触发分布</div></div>' +
          '<div class="card-body">' + renderSvgHorizontalBarChart(riskBars, 0, " 条", null) + '</div></div>' +
      '</div>';

      html += '<div class="filter-row">' +
        '<div class="segmented">' +
          '<button class="segmented-btn ' + (appState.complianceStatusFilter === "ALL" ? "active" : "") + '" onclick="setComplianceStatusFilter(\'ALL\')">全部 (' + reviews.length + ')</button>' +
          '<button class="segmented-btn ' + (appState.complianceStatusFilter === "待人工复核" ? "active" : "") + '" onclick="setComplianceStatusFilter(\'待人工复核\')">待复核 (' + pendingCnt + ')</button>' +
          '<button class="segmented-btn ' + (appState.complianceStatusFilter === "确认违规" ? "active" : "") + '" onclick="setComplianceStatusFilter(\'确认违规\')">确认违规 (' + violationCnt + ')</button>' +
          '<button class="segmented-btn ' + (appState.complianceStatusFilter === "判定误报" ? "active" : "") + '" onclick="setComplianceStatusFilter(\'判定误报\')">误报 (' + fpCnt + ')</button>' +
          '<button class="segmented-btn ' + (appState.complianceStatusFilter === "待补充上下文" ? "active" : "") + '" onclick="setComplianceStatusFilter(\'待补充上下文\')">待补充 (' + needCtxCnt + ')</button>' +
        '</div>' +
      '</div>';

      html += '<div class="card">' +
        '<div class="card-header"><div class="card-title">文本与外呼合规复核台账</div></div>' +
        '<div class="table-wrap">' +
          '<table class="data-table">' +
            '<thead>' +
              '<tr>' +
                '<th>质检单号</th>' +
                '<th>坐席</th>' +
                '<th>渠道</th>' +
                '<th>风险等级</th>' +
                '<th>触发条款</th>' +
                '<th>复核状态</th>' +
                '<th>操作</th>' +
              '</tr>' +
            '</thead>' +
            '<tbody>';

      filtered.forEach(function(r) {
        const riskBadge = r.risk_level === "高危" ? "badge-danger" : (r.risk_level === "中危" ? "badge-warning" : "badge-info");
        const stBadge = r.review_status === "待人工复核"
          ? "badge-warning"
          : (r.review_status === "确认违规" ? "badge-danger" : (r.review_status === "待补充上下文" ? "badge-info" : "badge-success"));

        const canReview = hasPermission("compliance_review") && (r.review_status === "待人工复核" || r.review_status === "待补充上下文");

        html += '<tr>' +
          '<td class="num"><strong>' + escapeHtml(r.review_id) + '</strong></td>' +
          '<td>' + escapeHtml(r.collector_name) + '</td>' +
          '<td>' + escapeHtml(r.channel) + '</td>' +
          '<td><span class="badge ' + riskBadge + '">' + escapeHtml(r.risk_level) + '</span></td>' +
          '<td class="table-cell-ellipsis" title="' + escapeHtml(r.rule_clause) + '">' + escapeHtml(r.rule_clause) + '</td>' +
          '<td><span class="badge ' + stBadge + '">' + escapeHtml(r.review_status) + '</span></td>' +
          '<td>' +
            '<div style="display:flex;gap:6px">' +
              '<button class="btn btn-xs" onclick="openComplianceDrawer(\'' + escapeHtml(r.review_id) + '\')">查看</button>' +
              (canReview
                ? '<button class="btn btn-xs btn-danger-outline" onclick="decideCompliance(\'' + escapeHtml(r.review_id) + '\', \'确认违规\')">确认违规</button>'
                : '') +
            '</div>' +
          '</td>' +
        '</tr>';
      });

      html += '</tbody></table></div></div>';
      return html;
    }

    function setComplianceStatusFilter(st) {
      appState.complianceStatusFilter = st;
      renderCurrentModule();
    }

    function openComplianceDrawer(reviewId) {
      const r = (appState.data.compliance_reviews || []).find(function(item) { return item.review_id === reviewId; });
      if (!r) return;
      const snippetHtml = escapeHtml(r.transcript_snippet).replace(
        escapeHtml(r.highlighted_phrase),
        '<span class="highlight-risk">' + escapeHtml(r.highlighted_phrase) + '</span>'
      );

      const bodyHtml =
        '<div class="kv-grid">' +
          '<div><div class="kv-item-label">质检单号</div><div class="kv-item-val num">' + escapeHtml(r.review_id) + '</div></div>' +
          '<div><div class="kv-item-label">关联案件编号</div><div class="kv-item-val num">' + escapeHtml(r.case_id) + '</div></div>' +
          '<div><div class="kv-item-label">坐席姓名 / 渠道</div><div class="kv-item-val">' + escapeHtml(r.collector_name) + '（' + escapeHtml(r.channel) + '）</div></div>' +
          '<div><div class="kv-item-label">风险等级</div><div class="kv-item-val">' + escapeHtml(r.risk_level) + '</div></div>' +
        '</div>' +
        '<div class="drawer-section"><div class="drawer-section-title">转写原文与命中规则上下文</div>' +
          '<p style="margin-bottom:10px"><strong>触发条款：</strong>' + escapeHtml(r.rule_clause) + '</p>' +
          '<div style="background:var(--surface-subtle);padding:12px;border-radius:6px;border:1px solid var(--border);margin-bottom:10px">' + snippetHtml + '</div>' +
          '<p style="margin-bottom:8px"><strong>AI 初筛依据：</strong>' + escapeHtml(r.ai_reason) + '</p>' +
          '<p><strong>人工复核备注：</strong>' + escapeHtml(r.review_note) + '</p>' +
        '</div>';

      const footerHtml = hasPermission("compliance_review")
        ? '<button class="btn" onclick="decideCompliance(\'' + escapeHtml(r.review_id) + '\', \'待补充上下文\')">上下文不足·退回补充</button>' +
          '<button class="btn" onclick="decideCompliance(\'' + escapeHtml(r.review_id) + '\', \'判定误报\')">标记为误报</button>' +
          '<button class="btn btn-primary" onclick="decideCompliance(\'' + escapeHtml(r.review_id) + '\', \'确认违规\')">确认违规并生成风险单</button>'
        : '<button class="btn btn-primary" onclick="closeDrawer()">关闭</button>';

      openDrawer("合规质检人工复核 · " + r.review_id, bodyHtml, footerHtml);
    }

    function decideCompliance(reviewId, verdict) {
      if (!hasPermission("compliance_review")) {
        showToast("权限不足：当前角色无权裁定合规质检记录");
        return;
      }
      const r = (appState.data.compliance_reviews || []).find(function(item) { return item.review_id === reviewId; });
      if (!r) return;
      r.review_status = verdict;
      r.reviewer = getCurrentRole().user_name || "许静（合规专员）";

      if (verdict === "确认违规") {
        r.review_note = "人工复核确认违反专案红线条款，已自动生成风险闭环单并扣减坐席合规分。";
        // 真联动 1：真实向 risk_items 写入新风险跟进单
        const risks = appState.data.risk_items || [];
        const alreadyRisk = risks.some(function(rk) { return rk.related_ref && rk.related_ref.indexOf(reviewId) !== -1; });
        if (!alreadyRisk) {
          risks.unshift({
            risk_id: "RSK-COMP-" + String(risks.length + 1).padStart(3, "0"),
            project_id: r.project_id,
            project_name: r.project_name,
            source_module: "质检合规触发",
            risk_title: "坐席" + r.collector_name + " 违反合规条款：" + r.rule_clause,
            risk_level: r.risk_level === "高危" ? "高风险" : "中风险",
            trigger_basis: "合规质检单 " + reviewId + " 人工确认违规",
            related_ref: reviewId + " / 案件 " + r.case_id,
            assignee: r.reviewer,
            created_at: getNowTimeStr(),
            deadline: "2026-10-26 18:00",
            status: "待处理",
            action_log: "系统已联动暂停该案件外呼，并扣减坐席合规评分 3 分，待完成合规约谈后闭环。"
          });
        }
        // 真联动 2：扣减对应坐席合规分
        const col = (appState.data.collectors || []).find(function(c) { return c.name === r.collector_name; });
        if (col) col.compliance_score = Math.max(60, Math.round((Number(col.compliance_score || 98) - 3.0) * 10) / 10);
      } else if (verdict === "待补充上下文") {
        r.review_note = "当前上下文不足以判断是否存在违规施压，已退回外呼组长补充完整前序录音。";
      } else {
        r.review_note = "人工复核确认属正常合同条款告知，标记为 AI 误报并归档。";
      }

      saveState();
      closeDrawer();
      renderCurrentModule();
      showToast("质检单 " + reviewId + " 已裁定为：" + verdict + (verdict === "确认违规" ? "（已生成风险单）" : ""));
    }

    // =========================================================================
    // 模块 4：对账核算与风险跟进 (Two-Sided Reconciliation & Risk Follow-up)
    // =========================================================================
    function renderReconciliationModule() {
      const subTab = appState.reconcileSubTab;
      let html = '<div class="subtab-bar">' +
        '<button class="subtab-btn ' + (subTab === "ledger" ? "active" : "") + '" onclick="setReconcileSubTab(\'ledger\')"><span style="display:inline-flex;align-items:center;gap:6px">' + ICONS.receipt + ' 双向财务对账</span></button>' +
        '<button class="subtab-btn ' + (subTab === "risk" ? "active" : "") + '" onclick="setReconcileSubTab(\'risk\')"><span style="display:inline-flex;align-items:center;gap:6px">' + ICONS.alert + ' 风险监测与闭环跟进</span></button>' +
      '</div>';

      if (subTab === "risk") {
        html += renderRiskSubView();
      } else {
        html += renderReconcileLedgerSubView();
      }
      return html;
    }

    function setReconcileSubTab(tab) {
      appState.reconcileSubTab = tab;
      renderCurrentModule();
    }

    function renderReconcileLedgerSubView() {
      const recons = (appState.data.reconciliations || []).filter(matchesGlobalFilter);
      const categories = ["ALL", "重复登记冲销", "跨期入账差异", "退票/退款修正", "资料缺失待查", "自动对齐"];

      let clientSum = 0, internalSum = 0, unresolvedCount = 0;
      recons.forEach(function(r) {
        clientSum += Number(r.client_amount || 0);
        internalSum += Number(r.internal_amount || 0);
        if (r.status === "待人工裁定") unresolvedCount++;
      });

      const filtered = recons.filter(function(r) {
        if (appState.reconcileCategoryFilter === "ALL") return true;
        return r.category === appState.reconcileCategoryFilter;
      });

      let html = '<div class="kpi-grid">' +
        '<div class="kpi-card"><div class="kpi-label"><span>甲方入账总额</span></div><div class="kpi-value num" style="color:var(--success)">' + formatMoney(clientSum) + '</div></div>' +
        '<div class="kpi-card"><div class="kpi-label"><span>内部台账登记</span></div><div class="kpi-value num">' + formatMoney(internalSum) + '</div></div>' +
        '<div class="kpi-card"><div class="kpi-label"><span>双向净差额</span></div><div class="kpi-value num" style="color:' + (clientSum - internalSum !== 0 ? 'var(--danger)' : 'var(--success)') + '">' + formatMoney(clientSum - internalSum) + '</div></div>' +
        '<div class="kpi-card"><div class="kpi-label"><span>待裁定差异</span></div><div class="kpi-value num" style="color:var(--warning)">' + unresolvedCount + ' 笔</div></div>' +
      '</div>';

      // 图表优先：各单据甲方 vs 内部对比柱状图 + 差异归因环形图
      const reconBars = recons.map(function(r) {
        return { name: r.recon_id, shortName: r.recon_id.slice(-5), subLabel: r.project_name.split("·")[0], valA: r.client_amount, valB: r.internal_amount };
      });
      const catCounts = {};
      recons.forEach(function(r) { catCounts[r.category] = (catCounts[r.category] || 0) + 1; });
      const catPalette = ["#B91C1C", "#B45309", getThemePrimary(), "#0369A1", "#15803D"];
      const reconDonut = Object.keys(catCounts).map(function(cat, i) {
        return { label: cat, value: catCounts[cat], color: catPalette[i % catPalette.length], filterKey: cat };
      });

      html += '<div class="chart-grid-bento">' +
        '<div class="card" style="margin-bottom:0"><div class="card-header"><div class="card-title">甲方实收 vs 内部登记金额对比</div></div>' +
          '<div class="card-body">' + renderSvgGroupedBarChart(reconBars, "甲方实收", "内部登记", false) + '</div></div>' +
        '<div class="card" style="margin-bottom:0"><div class="card-header"><div class="card-title">差异归因分布</div></div>' +
          '<div class="card-body">' + renderSvgDonutChart(reconDonut, String(recons.length), "对账总笔数", "setReconcileCategoryFilter") + '</div></div>' +
      '</div>';

      html += '<div class="filter-row"><div class="segmented">';
      categories.forEach(function(cat) {
        const label = cat === "ALL" ? "全部 (" + recons.length + ")" : cat;
        html += '<button class="segmented-btn ' + (appState.reconcileCategoryFilter === cat ? "active" : "") + '" onclick="setReconcileCategoryFilter(\'' + cat + '\')">' + escapeHtml(label) + '</button>';
      });
      html += '</div></div>';

      html += '<div class="card">' +
        '<div class="card-header"><div class="card-title">双向对账明细</div></div>' +
        '<div class="table-wrap">' +
          '<table class="data-table">' +
            '<thead>' +
              '<tr>' +
                '<th>对账单号</th>' +
                '<th>所属专案</th>' +
                '<th>甲方实收</th>' +
                '<th>内部登记</th>' +
                '<th>差额</th>' +
                '<th>状态</th>' +
                '<th>操作</th>' +
              '</tr>' +
            '</thead>' +
            '<tbody>';

      if (filtered.length === 0) {
        html += renderEmptyTableRow(7);
      } else {
        filtered.forEach(function(r) {
          const stBadge = r.status === "待人工裁定" ? "badge-warning" : "badge-success";
          html += '<tr class="clickable-row" onclick="openReconcileDrawer(\'' + escapeHtml(r.recon_id) + '\')">' +
            '<td class="num"><strong>' + escapeHtml(r.recon_id) + '</strong></td>' +
            '<td class="table-cell-ellipsis">' + escapeHtml(r.project_name) + '</td>' +
            '<td class="num" style="color:var(--success);font-weight:600">' + formatMoney(r.client_amount) + '</td>' +
            '<td class="num">' + formatMoney(r.internal_amount) + '</td>' +
            '<td class="num" style="color:' + (r.diff_amount !== 0 ? 'var(--danger);font-weight:700' : 'var(--text-muted)') + '">' + formatMoney(r.diff_amount) + '</td>' +
            '<td><span class="badge ' + stBadge + '">' + escapeHtml(r.status) + '</span></td>' +
            '<td>' +
              '<div style="display:flex;gap:6px">' +
                '<button class="btn btn-xs" onclick="event.stopPropagation();openReconcileDrawer(\'' + escapeHtml(r.recon_id) + '\')">查看</button>' +
                (r.status === "待人工裁定"
                  ? '<button class="btn btn-xs btn-primary" onclick="event.stopPropagation();resolveReconciliation(\'' + escapeHtml(r.recon_id) + '\')">裁定重算</button>'
                  : '') +
              '</div>' +
            '</td>' +
          '</tr>';
        });
      }

      html += '</tbody></table></div></div>';
      return html;
    }

    function setReconcileCategoryFilter(cat) {
      appState.reconcileCategoryFilter = cat;
      renderCurrentModule();
    }

    function openReconcileDrawer(reconId) {
      const r = (appState.data.reconciliations || []).find(function(item) { return item.recon_id === reconId; });
      if (!r) return;

      const bodyHtml =
        '<div class="kv-grid">' +
          '<div><div class="kv-item-label">甲方回款流水单号</div><div class="kv-item-val num">' + escapeHtml(r.client_payment_ref) + '</div></div>' +
          '<div><div class="kv-item-label">内部台账登记单号</div><div class="kv-item-val num">' + escapeHtml(r.internal_reg_ref) + '</div></div>' +
          '<div><div class="kv-item-label">甲方确认入账金额</div><div class="kv-item-val num" style="color:var(--success)">' + formatMoney(r.client_amount) + '</div></div>' +
          '<div><div class="kv-item-label">内部坐席填报金额</div><div class="kv-item-val num">' + formatMoney(r.internal_amount) + '</div></div>' +
          '<div><div class="kv-item-label">甲方入账时间</div><div class="kv-item-val num">' + escapeHtml(r.client_pay_time) + '</div></div>' +
          '<div><div class="kv-item-label">内部填报时间</div><div class="kv-item-val num">' + escapeHtml(r.internal_reg_time) + '</div></div>' +
        '</div>' +
        '<div class="drawer-section"><div class="drawer-section-title">双向差异原因与影响</div>' +
          '<p style="margin-bottom:8px"><strong>差异归因：</strong>' + escapeHtml(r.category) + '</p>' +
          '<p style="margin-bottom:8px"><strong>核查留痕：</strong>' + escapeHtml(r.evidence_note) + '</p>' +
          '<p><strong>影响范围：</strong>' + escapeHtml(r.impact_scope) + '</p>' +
        '</div>';

      const footerHtml =
        (r.status === "待人工裁定"
          ? '<button class="btn btn-primary" onclick="resolveReconciliation(\'' + escapeHtml(r.recon_id) + '\')">按甲方实收裁定并解锁下游报表</button>'
          : '<button class="btn btn-primary" onclick="closeDrawer()">关闭</button>');

      openDrawer("双向对账凭证比对 · " + r.recon_id, bodyHtml, footerHtml);
    }

    function resolveReconciliation(reconId) {
      if (!hasPermission("reconcile_resolve")) {
        showToast("权限不足：当前角色无权裁定财务对账差异");
        return;
      }
      const r = (appState.data.reconciliations || []).find(function(item) { return item.recon_id === reconId; });
      if (!r) return;
      r.status = "已修正重算";
      const oldInternal = Number(r.internal_amount || 0);
      r.internal_amount = Number(r.client_amount || 0);
      r.diff_amount = 0.0;
      r.evidence_note = "已由财务按甲方银行实收流水完成冲销/对齐重算（原内部登记 " + formatMoney(oldInternal) + " → 实收 " + formatMoney(r.client_amount) + "）。";

      // 通用真联动 1：同步更新对应案件的已对账实收与待对账挂账金额
      const targetCase = (appState.data.cases || []).find(function(c) { return c.case_id === r.case_id; });
      if (targetCase) {
        if (Number(r.client_amount || 0) > 0) {
          targetCase.repaid_amount = Math.max(Number(targetCase.repaid_amount || 0), Number(r.client_amount || 0));
        }
        targetCase.pending_reconcile_amount = 0.0;
        targetCase.updated_at = getNowTimeStr();
      }

      // 通用真联动 2：自动闭环关联该对账单号的风险事项（不再写死 REC-20261025-01）
      (appState.data.risk_items || []).forEach(function(rk) {
        if (rk.related_ref && rk.related_ref.indexOf(reconId) !== -1 && rk.status !== "已闭环归档") {
          rk.status = "已闭环归档";
          rk.action_log = "财务已完成对账单 " + reconId + " 冲销与重算，关联风险自动闭环。";
        }
      });

      saveState();
      closeDrawer();
      renderCurrentModule();
      showToast("对账单 " + reconId + " 已按甲方流水裁定重算，案件与下游报表实收已同步重算！");
    }

    // 二级视图 4B：风险监测与闭环跟进
    function renderRiskSubView() {
      const risks = (appState.data.risk_items || []).filter(matchesGlobalFilter);
      const filtered = risks.filter(function(rk) {
        if (appState.riskStatusFilter === "ALL") return true;
        return rk.status === appState.riskStatusFilter;
      });

      let html = '<div class="filter-row"><div class="segmented">' +
        '<button class="segmented-btn ' + (appState.riskStatusFilter === "ALL" ? "active" : "") + '" onclick="setRiskStatusFilter(\'ALL\')">全部 (' + risks.length + ')</button>' +
        '<button class="segmented-btn ' + (appState.riskStatusFilter === "待处理" ? "active" : "") + '" onclick="setRiskStatusFilter(\'待处理\')">待处理</button>' +
        '<button class="segmented-btn ' + (appState.riskStatusFilter === "核查跟进中" ? "active" : "") + '" onclick="setRiskStatusFilter(\'核查跟进中\')">核查中</button>' +
        '<button class="segmented-btn ' + (appState.riskStatusFilter === "已闭环归档" ? "active" : "") + '" onclick="setRiskStatusFilter(\'已闭环归档\')">已闭环</button>' +
      '</div></div>';

      html += '<div class="card">' +
        '<div class="card-header"><div class="card-title">风险监测与闭环台账</div></div>' +
        '<div class="table-wrap">' +
          '<table class="data-table">' +
            '<thead>' +
              '<tr>' +
                '<th>风险单号</th>' +
                '<th>来源环节</th>' +
                '<th>风险事项</th>' +
                '<th>风险等级</th>' +
                '<th>责任人</th>' +
                '<th>状态</th>' +
                '<th>操作</th>' +
              '</tr>' +
            '</thead>' +
            '<tbody>';

      filtered.forEach(function(rk) {
        const lvlBadge = rk.risk_level === "高风险" ? "badge-danger" : "badge-warning";
        const stBadge = rk.status === "已闭环归档" ? "badge-success" : (rk.status === "待处理" ? "badge-danger" : "badge-warning");
        html += '<tr>' +
          '<td class="num"><strong>' + escapeHtml(rk.risk_id) + '</strong></td>' +
          '<td>' + escapeHtml(rk.source_module) + '</td>' +
          '<td class="table-cell-ellipsis" title="' + escapeHtml(rk.risk_title) + '">' + escapeHtml(rk.risk_title) + '</td>' +
          '<td><span class="badge ' + lvlBadge + '">' + escapeHtml(rk.risk_level) + '</span></td>' +
          '<td>' + escapeHtml(rk.assignee) + '</td>' +
          '<td><span class="badge ' + stBadge + '">' + escapeHtml(rk.status) + '</span></td>' +
          '<td>' +
            (rk.status !== "已闭环归档"
              ? '<button class="btn btn-xs btn-primary" onclick="closeRiskItem(\'' + escapeHtml(rk.risk_id) + '\')">完成闭环</button>'
              : '<span class="cell-muted">已归档</span>') +
          '</td>' +
        '</tr>';
      });

      html += '</tbody></table></div></div>';
      return html;
    }

    function setRiskStatusFilter(st) {
      appState.riskStatusFilter = st;
      renderCurrentModule();
    }

    function closeRiskItem(riskId) {
      const rk = (appState.data.risk_items || []).find(function(item) { return item.risk_id === riskId; });
      if (!rk) return;
      rk.status = "已闭环归档";
      rk.action_log = "已由 " + (getCurrentRole().user_name || "主管") + " 完成人工复核与整改闭环归档。";
      saveState();
      renderCurrentModule();
      showToast("风险事项 " + riskId + " 已完成整改闭环！");
    }

    // =========================================================================
    // 模块 5：经营报表与发布中心 (Multi-Caliber Reports & Publishing)
    // =========================================================================
    function renderReportsModule() {
      const reports = (appState.data.reports || []).filter(matchesGlobalFilter);
      const filtered = reports.filter(function(rp) {
        if (appState.reportStageFilter === "ALL") return true;
        return rp.stage_status === appState.reportStageFilter;
      });

      // 图表优先：各报表回款率对比横柱 + 核算阶段环形图
      const rptBars = reports.map(function(rp) {
        const useCal = appState.reportCaliberOverride === "project_default" ? rp.caliber_code : appState.reportCaliberOverride;
        const denom = useCal === "total_amount_ratio" ? rp.total_debt_sum : rp.principal_sum;
        const rVal = denom > 0 ? Math.round((rp.confirmed_repaid_sum / denom) * 1000) / 10 : 0;
        return { label: rp.project_name.split("·")[0], value: rVal, color: getThemePrimary() };
      });
      const preCnt = reports.filter(function(r) { return r.stage_status.indexOf("过程") !== -1; }).length;
      const finCnt = reports.length - preCnt;
      const stageDonut = [
        { label: "已核算终版(对账后)", value: finCnt, color: "#16A34A", filterKey: "已核算终版(对账后)" },
        { label: "过程参考阶段(对账前)", value: preCnt, color: "#D97706", filterKey: "过程参考阶段(对账前)" }
      ];

      let html = '<div class="chart-grid-2">' +
        '<div class="card" style="margin-bottom:0"><div class="card-header"><div class="card-title">各报表核算回款率对比</div></div>' +
          '<div class="card-body">' + renderSvgHorizontalBarChart(rptBars, 0, "%", null) + '</div></div>' +
        '<div class="card" style="margin-bottom:0"><div class="card-header"><div class="card-title">报表核算阶段分布</div></div>' +
          '<div class="card-body">' + renderSvgDonutChart(stageDonut, String(reports.length), "报表总数", "setReportStageFilter") + '</div></div>' +
      '</div>';

      html += '<div class="filter-row">' +
        '<div class="segmented">' +
          '<button class="segmented-btn ' + (appState.reportStageFilter === "ALL" ? "active" : "") + '" onclick="setReportStageFilter(\'ALL\')">全部 (' + reports.length + ')</button>' +
          '<button class="segmented-btn ' + (appState.reportStageFilter === "过程参考阶段(对账前)" ? "active" : "") + '" onclick="setReportStageFilter(\'过程参考阶段(对账前)\')">对账前过程版</button>' +
          '<button class="segmented-btn ' + (appState.reportStageFilter === "已核算终版(对账后)" ? "active" : "") + '" onclick="setReportStageFilter(\'已核算终版(对账后)\')">对账后终版</button>' +
        '</div>' +
        '<div class="control-group">' +
          '<span class="control-label">回款率口径：</span>' +
          '<select class="select-input" onchange="setReportCaliberOverride(this.value)">' +
            '<option value="project_default" ' + (appState.reportCaliberOverride === "project_default" ? "selected" : "") + '>各项目契约默认</option>' +
            '<option value="principal_ratio" ' + (appState.reportCaliberOverride === "principal_ratio" ? "selected" : "") + '>实收 / 委案本金</option>' +
            '<option value="total_amount_ratio" ' + (appState.reportCaliberOverride === "total_amount_ratio" ? "selected" : "") + '>实收 / 委案总额</option>' +
          '</select>' +
        '</div>' +
      '</div>';

      html += '<div class="card">' +
        '<div class="card-header"><div class="card-title">经营报表与签发中心</div></div>' +
        '<div class="table-wrap">' +
          '<table class="data-table">' +
            '<thead>' +
              '<tr>' +
                '<th>报表名称</th>' +
                '<th>核算阶段</th>' +
                '<th>生效口径</th>' +
                '<th>已对账实收</th>' +
                '<th>回款率</th>' +
                '<th>发布状态</th>' +
                '<th>操作</th>' +
              '</tr>' +
            '</thead>' +
            '<tbody>';

      filtered.forEach(function(rp) {
        const useCaliber = appState.reportCaliberOverride === "project_default"
          ? rp.caliber_code
          : appState.reportCaliberOverride;

        const denom = useCaliber === "total_amount_ratio" ? rp.total_debt_sum : rp.principal_sum;
        const rateVal = denom > 0 ? ((rp.confirmed_repaid_sum / denom) * 100).toFixed(2) + "%" : "0.00%";
        const caliberLabel = useCaliber === "total_amount_ratio" ? "委案总额口径" : "委案本金口径";

        const stageBadge = rp.stage_status.indexOf("终版") !== -1 ? "badge-success" : "badge-warning";
        const pubBadge = rp.publish_status === "已授权发布"
          ? "badge-success"
          : (rp.publish_status.indexOf("阻断") !== -1 ? "badge-danger" : "badge-info");

        html += '<tr>' +
          '<td class="table-cell-ellipsis" title="' + escapeHtml(rp.report_name) + '"><strong>' + escapeHtml(rp.report_name) + '</strong></td>' +
          '<td><span class="badge ' + stageBadge + '">' + escapeHtml(rp.stage_status) + '</span></td>' +
          '<td>' + escapeHtml(caliberLabel) + '</td>' +
          '<td class="num" style="color:var(--success);font-weight:600">' + formatWan(rp.confirmed_repaid_sum) + '</td>' +
          '<td class="num"><strong style="color:var(--primary)">' + rateVal + '</strong></td>' +
          '<td><span class="badge ' + pubBadge + '">' + escapeHtml(rp.publish_status) + '</span></td>' +
          '<td>' +
            '<div style="display:flex;gap:6px">' +
              '<button class="btn btn-xs" onclick="openReportDrawer(\'' + escapeHtml(rp.report_id) + '\')">查看</button>' +
              (rp.publish_status !== "已授权发布"
                ? '<button class="btn btn-xs btn-primary" onclick="publishReport(\'' + escapeHtml(rp.report_id) + '\')">签发</button>'
                : '') +
            '</div>' +
          '</td>' +
        '</tr>';
      });

      html += '</tbody></table></div></div>';
      return html;
    }

    function setReportCaliberOverride(val) {
      appState.reportCaliberOverride = val;
      renderCurrentModule();
      showToast("已切换报表中心回款率核算口径视图");
    }

    function setReportStageFilter(st) {
      appState.reportStageFilter = st;
      renderCurrentModule();
    }

    function openReportDrawer(reportId) {
      const rp = (appState.data.reports || []).find(function(item) { return item.report_id === reportId; });
      if (!rp) return;
      const ratePrincipal = rp.principal_sum > 0 ? ((rp.confirmed_repaid_sum / rp.principal_sum) * 100).toFixed(2) + "%" : "0.00%";
      const rateTotal = rp.total_debt_sum > 0 ? ((rp.confirmed_repaid_sum / rp.total_debt_sum) * 100).toFixed(2) + "%" : "0.00%";

      const bodyHtml =
        '<div class="kv-grid">' +
          '<div><div class="kv-item-label">报表名称</div><div class="kv-item-val">' + escapeHtml(rp.report_name) + '</div></div>' +
          '<div><div class="kv-item-label">核算阶段标识</div><div class="kv-item-val">' + escapeHtml(rp.stage_status) + '</div></div>' +
          '<div><div class="kv-item-label">委案本金口径回款率</div><div class="kv-item-val num" style="color:var(--primary)">' + ratePrincipal + '</div></div>' +
          '<div><div class="kv-item-label">委案总金额口径回款率</div><div class="kv-item-val num">' + rateTotal + '</div></div>' +
          '<div><div class="kv-item-label">已对账确认实收分子</div><div class="kv-item-val num" style="color:var(--success)">' + formatMoney(rp.confirmed_repaid_sum) + '</div></div>' +
          '<div><div class="kv-item-label">未对账挂账（不计入正式回款率）</div><div class="kv-item-val num" style="color:var(--warning)">' + formatMoney(rp.pending_repaid_sum) + '</div></div>' +
        '</div>' +
        '<div class="drawer-section"><div class="drawer-section-title">口径公式与签发状态</div>' +
          '<p style="margin-bottom:8px"><strong>口径说明：</strong>' + escapeHtml(rp.formula_desc) + '</p>' +
          '<p style="margin-bottom:8px"><strong>发布状态：</strong>' + escapeHtml(rp.publish_status) + '</p>' +
          '<p><strong>签发责任人：</strong>' + escapeHtml(rp.publisher) + '（' + escapeHtml(rp.published_at) + '）</p>' +
        '</div>';

      const footerHtml =
        (rp.publish_status !== "已授权发布"
          ? '<button class="btn btn-primary" onclick="publishReport(\'' + escapeHtml(rp.report_id) + '\')">确认无误并授权签发</button>'
          : '<button class="btn btn-primary" onclick="closeDrawer()">关闭</button>');

      openDrawer("经营报表口径穿透 · " + rp.report_id, bodyHtml, footerHtml);
    }

    function publishReport(reportId) {
      if (!hasPermission("report_publish")) {
        showToast("权限不足：当前角色无权签发对外经营报表");
        return;
      }
      const rp = (appState.data.reports || []).find(function(item) { return item.report_id === reportId; });
      if (!rp) return;
      if (rp.publish_status.indexOf("阻断") !== -1) {
        showToast("发布拦截：当前项目尚有未裁定的财务对账差异，请先在【对账核算】模块核销！");
        return;
      }
      rp.stage_status = "已核算终版(对账后)";
      rp.publish_status = "已授权发布";
      rp.publisher = getCurrentRole().user_name || "周敏（运营主管）";
      rp.published_at = getNowTimeStr();
      saveState();
      closeDrawer();
      renderCurrentModule();
      showToast("报表《" + rp.report_name + "》已正式授权签发！");
    }

    // =========================================================================
    // 模块 6：历史留存、尽调与配置 (Historical Archive, Due Diligence & Config)
    // =========================================================================
    function renderArchiveModule() {
      const subTab = appState.archiveSubTab;
      let html = '<div class="subtab-bar">' +
        '<button class="subtab-btn ' + (subTab === "history" ? "active" : "") + '" onclick="setArchiveSubTab(\'history\')"><span style="display:inline-flex;align-items:center;gap:6px">' + ICONS.archive + ' 历史数据留存与同口径重算</span></button>' +
        '<button class="subtab-btn ' + (subTab === "duediligence" ? "active" : "") + '" onclick="setArchiveSubTab(\'duediligence\')"><span style="display:inline-flex;align-items:center;gap:6px">' + ICONS.search + ' 尽调历史匹配与冲突核对</span></button>' +
        '<button class="subtab-btn ' + (subTab === "rules" ? "active" : "") + '" onclick="setArchiveSubTab(\'rules\')"><span style="display:inline-flex;align-items:center;gap:6px">' + ICONS.sliders + ' 新项目接入与规则配置</span></button>' +
      '</div>';

      if (subTab === "duediligence") {
        html += renderDueDiligenceSubView();
      } else if (subTab === "rules") {
        html += renderRulesConfigSubView();
      } else {
        html += renderHistoryArchiveSubView();
      }
      return html;
    }

    function setArchiveSubTab(tab) {
      appState.archiveSubTab = tab;
      renderCurrentModule();
    }

    function renderHistoryArchiveSubView() {
      const archives = (appState.data.historical_archives || []).filter(matchesGlobalFilter);
      const queryBanner = appState.historyQueryResult || (
        "请输入自然语言查询（如『江苏银行 7-9月 本金口径 回款率』或『海尔消金 总额口径』），系统将自动核对项目、期间、指标口径与采信版本四要素并输出跨期趋势。"
      );

      let html = '<div class="filter-row" style="gap:10px">' +
        '<input type="text" id="histNlQueryInput" class="text-input" style="min-width:260px;flex:1;max-width:none" placeholder="查询历史指标，如：江苏银行 7到9月 本金口径 回款率..." value="' + escapeHtml(appState.historyQueryInput) + '" onkeydown="if(event.key===\'Enter\') runHistoricalQueryCheck()" />' +
        '<select id="histQueryAdoption" class="select-input">' +
          '<option value="monthly_final" ' + (appState.historyAdoptVer === "monthly_final" ? "selected" : "") + '>对账后月报终版</option>' +
          '<option value="daily_process" ' + (appState.historyAdoptVer === "daily_process" ? "selected" : "") + '>对账前日报过程版</option>' +
        '</select>' +
        '<select id="histQueryCaliber" class="select-input">' +
          '<option value="principal" ' + (appState.historyCompareCaliber === "principal" ? "selected" : "") + '>委案本金口径</option>' +
          '<option value="total" ' + (appState.historyCompareCaliber === "total" ? "selected" : "") + '>委案总额口径</option>' +
        '</select>' +
        '<button class="btn btn-primary" onclick="runHistoricalQueryCheck()">查询对比</button>' +
      '</div>' +
      (appState.historyQueryResult ? '<div style="margin-bottom:14px;padding:10px 14px;background:var(--primary-light);border-radius:8px;color:var(--text-main);font-size:13px">' + escapeHtml(appState.historyQueryResult) + '</div>' : '');

      // SVG 跨月趋势折线图
      const trendPoints = archives.map(function(a) {
        const val = appState.historyCompareCaliber === "total" ? a.recalculated_rate_total : a.recalculated_rate_principal;
        return { label: a.period_month + " (" + a.project_name.split("·")[0] + ")", value: val };
      });
      html += '<div class="card"><div class="card-header"><div class="card-title">跨期同口径重算趋势（' + (appState.historyCompareCaliber === "total" ? "委案总额口径" : "委案本金口径") + '）</div></div>' +
        '<div class="card-body">' + renderSvgLineChart(trendPoints, "历史归档期回款率 (%)") + '</div></div>';

      html += '<div class="card">' +
        '<div class="card-header"><div class="card-title">历史归档与跨期重算</div></div>' +
        '<div class="table-wrap">' +
          '<table class="data-table">' +
            '<thead>' +
              '<tr>' +
                '<th>归档月份</th>' +
                '<th>所属专案</th>' +
                '<th>规则版本</th>' +
                '<th>已确认回款</th>' +
                '<th>本金口径重算</th>' +
                '<th>总额口径重算</th>' +
              '</tr>' +
            '</thead>' +
            '<tbody>';

      archives.forEach(function(a) {
        html += '<tr>' +
          '<td class="num"><strong>' + escapeHtml(a.period_month) + '</strong></td>' +
          '<td class="table-cell-ellipsis">' + escapeHtml(a.project_name) + '</td>' +
          '<td>' + escapeHtml(a.rule_version) + '</td>' +
          '<td class="num" style="color:var(--success);font-weight:600">' + formatWan(a.recovered_total) + '</td>' +
          '<td class="num"><strong style="color:var(--primary)">' + a.recalculated_rate_principal.toFixed(2) + '%</strong></td>' +
          '<td class="num">' + a.recalculated_rate_total.toFixed(2) + '%</td>' +
        '</tr>';
      });

      html += '</tbody></table></div></div>';
      return html;
    }

    function runHistoricalQueryCheck() {
      const nlEl = document.getElementById("histNlQueryInput");
      const adoptEl = document.getElementById("histQueryAdoption");
      const calEl = document.getElementById("histQueryCaliber");
      appState.historyQueryInput = nlEl ? nlEl.value.trim() : "";
      appState.historyAdoptVer = adoptEl ? adoptEl.value : "monthly_final";
      appState.historyCompareCaliber = calEl ? calEl.value : "principal";

      // 若自然语言里提到“总额”，自动切换对比口径；提到“日报”自动切换采信版本
      if (appState.historyQueryInput.indexOf("总额") !== -1) appState.historyCompareCaliber = "total";
      else if (appState.historyQueryInput.indexOf("本金") !== -1) appState.historyCompareCaliber = "principal";
      if (appState.historyQueryInput.indexOf("日报") !== -1) appState.historyAdoptVer = "daily_process";

      const archives = (appState.data.historical_archives || []).filter(function(a) {
        if (!matchesGlobalFilter(a)) return false;
        if (!appState.historyQueryInput) return true;
        if (appState.historyQueryInput.indexOf("海尔") !== -1) return a.project_id === "PRJ-HECF-202610";
        if (appState.historyQueryInput.indexOf("江苏") !== -1) return a.project_id === "PRJ-JSB-202610";
        return true;
      });

      const adoptLabel = appState.historyAdoptVer === "monthly_final"
        ? "【对账后月报终版口径】（正式结算基准）"
        : "【对账前日报过程口径】（仅作内部督导参考）";
      const calLabel = appState.historyCompareCaliber === "principal"
        ? "【实收回款 ÷ 委案本金】"
        : "【实收回款 ÷ 委案总金额(含息费)】";

      const seriesStr = archives.length > 0
        ? archives.map(function(a) {
            const r = appState.historyCompareCaliber === "total" ? a.recalculated_rate_total : a.recalculated_rate_principal;
            return a.period_month + "(" + r.toFixed(2) + "%)";
          }).join(" → ")
        : "当前筛选范围暂无历史归档记录";

      appState.historyQueryResult =
        "四要素澄清完成：采信 " + adoptLabel + "，统一对比口径为 " + calLabel + "。检索到 " + archives.length + " 期归档：" + seriesStr + "。";
      renderCurrentModule();
      showToast("已完成历史查询四要素澄清与跨期同口径重算！");
    }

    function renderDueDiligenceSubView() {
      const tasks = (appState.data.due_diligence_tasks || []).filter(matchesGlobalFilter);
      let exactTotal = 0, candTotal = 0, unmatchTotal = 0;
      tasks.forEach(function(dd) {
        exactTotal += Number(dd.exact_hit_count || dd.matched_history_count || 0);
        candTotal += Number(dd.multi_candidate_count || 0);
        unmatchTotal += Number(dd.unmatched_count || 0);
      });
      const ddDonut = [
        { label: "准确命中历史", value: exactTotal, color: "#16A34A" },
        { label: "多候选冲突待核", value: candTotal, color: "#D97706" },
        { label: "未命中/无历史记录", value: unmatchTotal, color: "#64748B" }
      ];
      const ddBars = tasks.map(function(dd) {
        return { label: dd.dd_id, value: Number(dd.sample_count || 0), color: getThemePrimary() };
      });

      let html = '<div class="chart-grid-2">' +
        '<div class="card" style="margin-bottom:0"><div class="card-header"><div class="card-title">尽调历史匹配构成</div></div>' +
          '<div class="card-body">' + renderSvgDonutChart(ddDonut, String(exactTotal + candTotal + unmatchTotal), "总样本户数", null) + '</div></div>' +
        '<div class="card" style="margin-bottom:0"><div class="card-header"><div class="card-title">各批次尽调样本规模</div></div>' +
          '<div class="card-body">' + renderSvgHorizontalBarChart(ddBars, 0, " 户", null) + '</div></div>' +
      '</div>';

      html += '<div class="card">' +
        '<div class="card-header"><div class="card-title">尽调资料历史匹配台账</div></div>' +
        '<div class="table-wrap">' +
          '<table class="data-table">' +
            '<thead>' +
              '<tr>' +
                '<th>尽调单号</th>' +
                '<th>资料名称</th>' +
                '<th>样本规模</th>' +
                '<th>命中 / 待核 / 未命中</th>' +
                '<th>流转条件</th>' +
                '<th>状态</th>' +
                '<th>操作</th>' +
              '</tr>' +
            '</thead>' +
            '<tbody>';

      tasks.forEach(function(dd) {
        const stBadge = dd.status === "已完成整理可流转" ? "badge-success" : "badge-warning";
        html += '<tr>' +
          '<td class="num"><strong>' + escapeHtml(dd.dd_id) + '</strong></td>' +
          '<td class="table-cell-ellipsis" title="' + escapeHtml(dd.package_name) + '">' + escapeHtml(dd.package_name) + '</td>' +
          '<td class="num">' + dd.sample_count + ' 户 / ' + formatWan(dd.principal_sum) + '</td>' +
          '<td class="num">' + (dd.exact_hit_count || dd.matched_history_count) + ' / <strong style="color:var(--warning)">' + (dd.multi_candidate_count || 0) + '</strong> / ' + (dd.unmatched_count || 0) + '</td>' +
          '<td class="table-cell-ellipsis">' + escapeHtml(dd.handoff_status || dd.estimated_recovery_range) + '</td>' +
          '<td><span class="badge ' + stBadge + '">' + escapeHtml(dd.status) + '</span></td>' +
          '<td><button class="btn btn-xs btn-primary" onclick="openDueDiligenceDrawer(\'' + escapeHtml(dd.dd_id) + '\')">' +
            (dd.status !== "已完成整理可流转" ? "逐户核对" : "查看") +
          '</button></td>' +
        '</tr>';
      });

      html += '</tbody></table></div></div>';
      return html;
    }

    function openDueDiligenceDrawer(ddId) {
      const dd = (appState.data.due_diligence_tasks || []).find(function(item) { return item.dd_id === ddId; });
      if (!dd) return;

      let conflictHtml = "";
      const cands = dd.conflict_candidates || [];
      if (cands.length > 0) {
        conflictHtml = '<div class="drawer-section"><div class="drawer-section-title">多候选冲突逐户核对</div>';
        cands.forEach(function(cf) {
          conflictHtml += '<div style="padding:12px 0;border-bottom:1px solid var(--border)">' +
            '<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px">' +
              '<strong>' + escapeHtml(cf.sample_debtor) + '（' + escapeHtml(cf.sample_city) + ' · ' + formatMoney(cf.sample_principal) + '）</strong>' +
              '<span class="badge ' + (cf.resolution === "待核实" ? "badge-warning" : "badge-success") + '">' + escapeHtml(cf.resolution) + '</span>' +
            '</div>' +
            '<div class="cell-muted" style="margin-bottom:4px">候选 A：' + escapeHtml(cf.candidate_a) + '</div>' +
            '<div class="cell-muted" style="margin-bottom:8px">候选 B：' + escapeHtml(cf.candidate_b) + '</div>' +
            (hasPermission("dd_evaluate") && cf.resolution === "待核实"
              ? '<div style="display:flex;gap:8px;flex-wrap:wrap">' +
                  '<button class="btn btn-xs btn-primary" onclick="resolveSingleConflictCandidate(\'' + escapeHtml(dd.dd_id) + '\', \'' + escapeHtml(cf.conflict_id) + '\', \'确认匹配候选A\')">匹配候选 A</button>' +
                  '<button class="btn btn-xs btn-primary" onclick="resolveSingleConflictCandidate(\'' + escapeHtml(dd.dd_id) + '\', \'' + escapeHtml(cf.conflict_id) + '\', \'确认匹配候选B\')">匹配候选 B</button>' +
                  '<button class="btn btn-xs" onclick="resolveSingleConflictCandidate(\'' + escapeHtml(dd.dd_id) + '\', \'' + escapeHtml(cf.conflict_id) + '\', \'判定均不匹配(留空)\')">均不匹配(留空)</button>' +
                '</div>'
              : '') +
          '</div>';
        });
        conflictHtml += '</div>';
      }

      const bodyHtml =
        '<div class="kv-grid">' +
          '<div><div class="kv-item-label">尽调资料批次</div><div class="kv-item-val">' + escapeHtml(dd.package_name) + '</div></div>' +
          '<div><div class="kv-item-label">甲方机构</div><div class="kv-item-val">' + escapeHtml(dd.client_institution) + '</div></div>' +
          '<div><div class="kv-item-label">准确命中 / 待核 / 未命中</div><div class="kv-item-val num">' +
            (dd.exact_hit_count || dd.matched_history_count) + ' / ' + (dd.multi_candidate_count || 0) + ' / ' + (dd.unmatched_count || 0) +
          '</div></div>' +
          '<div><div class="kv-item-label">流转条件</div><div class="kv-item-val" style="color:var(--primary)">' + escapeHtml(dd.handoff_status || dd.estimated_recovery_range) + '</div></div>' +
        '</div>' +
        conflictHtml +
        '<div class="drawer-section"><div class="drawer-section-title">来源分层与缺项说明</div>' +
          '<p style="margin-bottom:8px"><strong>原始字段：</strong>' + escapeHtml(dd.original_fields || "") + '</p>' +
          '<p style="margin-bottom:8px"><strong>历史补充：</strong>' + escapeHtml(dd.supplemented_fields || "") + '</p>' +
          '<p style="margin-bottom:8px"><strong>缺失与待核：</strong>' + escapeHtml(dd.missing_pending_fields || "") + '</p>' +
          '<p><strong>整理结论：</strong>' + escapeHtml(dd.summary_conclusion) + '</p>' +
        '</div>';

      const footerHtml =
        (dd.status !== "已完成整理可流转" && hasPermission("dd_evaluate")
          ? '<button class="btn btn-primary" onclick="resolveDueDiligenceConflict(\'' + escapeHtml(dd.dd_id) + '\')">批量核销剩余多候选并流转</button>'
          : '<button class="btn btn-primary" onclick="closeDrawer()">完成审阅</button>');

      openDrawer("尽调资料历史匹配与逐户核对 · " + dd.dd_id, bodyHtml, footerHtml);
    }

    function resolveSingleConflictCandidate(ddId, conflictId, choice) {
      if (!hasPermission("dd_evaluate")) { showToast("权限不足"); return; }
      const dd = (appState.data.due_diligence_tasks || []).find(function(item) { return item.dd_id === ddId; });
      if (!dd) return;
      const cf = (dd.conflict_candidates || []).find(function(c) { return c.conflict_id === conflictId; });
      if (!cf || cf.resolution !== "待核实") return;
      cf.resolution = choice;
      if (choice.indexOf("候选") !== -1) {
        dd.exact_hit_count = Number(dd.exact_hit_count || 0) + 1;
        dd.matched_history_count = dd.exact_hit_count;
      } else {
        dd.unmatched_count = Number(dd.unmatched_count || 0) + 1;
      }
      dd.multi_candidate_count = Math.max(0, Number(dd.multi_candidate_count || 0) - 1);
      const remain = (dd.conflict_candidates || []).filter(function(c) { return c.resolution === "待核实"; }).length;
      if (remain === 0 && dd.multi_candidate_count === 0) {
        dd.status = "已完成整理可流转";
        dd.handoff_status = "已满足转交对账与分案条件";
      }
      saveState();
      openDueDiligenceDrawer(ddId);
      renderCurrentModule();
      showToast("已完成单户裁定：" + cf.sample_debtor + " → " + choice);
    }

    function resolveDueDiligenceConflict(ddId) {
      if (!hasPermission("dd_evaluate")) {
        showToast("权限不足：当前角色无权核销尽调多候选冲突");
        return;
      }
      const dd = (appState.data.due_diligence_tasks || []).find(function(item) { return item.dd_id === ddId; });
      if (!dd) return;
      const resolvedCount = Number(dd.multi_candidate_count || 0);
      dd.exact_hit_count = Number(dd.exact_hit_count || dd.matched_history_count || 0) + resolvedCount;
      dd.matched_history_count = dd.exact_hit_count;
      dd.multi_candidate_count = 0;
      (dd.conflict_candidates || []).forEach(function(cf) {
        if (cf.resolution === "待核实") cf.resolution = "人工批量核实确认";
      });
      dd.status = "已完成整理可流转";
      dd.handoff_status = "已满足转交对账与分案条件";
      dd.missing_pending_fields = "多候选同名冲突已全部核销完毕；未命中记录均按规范标注为空白缺项。";
      saveState();
      closeDrawer();
      renderCurrentModule();
      showToast("已核销尽调批次 " + ddId + " 的多候选冲突，报告已满足转交对账条件！");
    }

    function renderRulesConfigSubView() {
      const rules = (appState.data.rule_configs || []).filter(matchesGlobalFilter);
      let html = '<div class="filter-row">' +
        '<div></div>' +
        '<div style="display:flex;gap:8px">' +
          (hasPermission("all") ? '<button class="btn" onclick="openNewProjectModal()">+ 接入新专案</button>' : '') +
          (hasPermission("all") ? '<button class="btn btn-primary" onclick="openNewRuleModal()">+ 新增规则</button>' : '') +
        '</div>' +
      '</div>';

      html += '<div class="card">' +
        '<div class="card-header"><div class="card-title">项目规则配置与版本台账</div></div>' +
        '<div class="table-wrap">' +
          '<table class="data-table">' +
            '<thead>' +
              '<tr>' +
                '<th>规则编号</th>' +
                '<th>所属专案</th>' +
                '<th>规则名称</th>' +
                '<th>版本</th>' +
                '<th>生效日期</th>' +
                '<th>状态</th>' +
                '<th>操作</th>' +
              '</tr>' +
            '</thead>' +
            '<tbody>';

      rules.forEach(function(cfg) {
        html += '<tr>' +
          '<td class="num"><strong>' + escapeHtml(cfg.config_id) + '</strong></td>' +
          '<td class="table-cell-ellipsis">' + escapeHtml(cfg.project_name) + '</td>' +
          '<td class="table-cell-ellipsis" title="' + escapeHtml(cfg.rule_expression) + '">' + escapeHtml(cfg.rule_name) + '</td>' +
          '<td class="num">' + escapeHtml(cfg.version) + '</td>' +
          '<td class="num">' + escapeHtml(cfg.effective_date) + '</td>' +
          '<td><span class="badge ' + (cfg.status === "生效中" ? "badge-success" : "badge-neutral") + '">' + escapeHtml(cfg.status) + '</span></td>' +
          '<td>' +
            (hasPermission("all")
              ? '<button class="btn btn-xs" onclick="toggleRuleStatus(\'' + escapeHtml(cfg.config_id) + '\')">' + (cfg.status === "生效中" ? "停用" : "启用") + '</button>'
              : '<span class="cell-muted">只读</span>') +
          '</td>' +
        '</tr>';
      });

      html += '</tbody></table></div></div>';
      return html;
    }

    function toggleRuleStatus(cfgId) {
      if (!hasPermission("all")) { showToast("权限不足"); return; }
      const cfg = (appState.data.rule_configs || []).find(function(c) { return c.config_id === cfgId; });
      if (!cfg) return;
      cfg.status = cfg.status === "生效中" ? "已停用回退" : "生效中";
      saveState();
      renderCurrentModule();
      showToast("规则 " + cfgId + " 状态已变更为：" + cfg.status);
    }

    function openNewProjectModal() {
      const bodyHtml =
        '<div class="form-row"><label>新甲方专案名称</label><input type="text" id="newProjName" value="兴业消金·华东M2新委外批次" /></div>' +
        '<div class="form-row"><label>委托机构全称</label><input type="text" id="newProjOrg" value="兴业消费金融股份公司" /></div>' +
        '<div class="form-row"><label>唯一性去重主键</label><input type="text" id="newProjPk" value="借据号 + 证件号后6位" /></div>' +
        '<div class="form-row"><label>默认回款率核算口径</label>' +
          '<select id="newProjCaliber">' +
            '<option value="principal_ratio">实收回款 / 委案本金</option>' +
            '<option value="total_amount_ratio">实收回款 / 委案总金额(含息费)</option>' +
          '</select>' +
        '</div>';
      const footerHtml =
        '<button class="btn" onclick="closeModal()">取消</button>' +
        '<button class="btn btn-primary" onclick="submitNewProjectModal()">完成接入并注册专案</button>';
      openModal("新项目接入向导", bodyHtml, footerHtml);
    }

    function submitNewProjectModal() {
      const name = document.getElementById("newProjName").value.trim() || "新接入甲方专案";
      const org = document.getElementById("newProjOrg").value.trim() || "委托机构";
      const pk = document.getElementById("newProjPk").value.trim() || "合同号";
      const calCode = document.getElementById("newProjCaliber").value;
      const calName = calCode === "total_amount_ratio" ? "实收回款 / 委案总金额(含息费)" : "实收回款 / 委案本金";
      const newId = "PRJ-NEW-" + String((appState.data.projects || []).length + 1).padStart(2, "0");

      appState.data.projects.push({
        project_id: newId,
        project_name: name,
        client_org: org,
        batch_period: "2026-10",
        primary_key_rule: pk,
        caliber_code: calCode,
        caliber_name: calName,
        caliber_formula: "回款率 = 已对账实收 ÷ " + (calCode === "total_amount_ratio" ? "委案总额" : "委案本金") + " × 100%",
        compliance_pack: "标准金融合规包 v1.0",
        daily_case_cap: 45,
        reconcile_window_days: 2,
        manager: getCurrentRole().user_name || "张建华",
        status: "执行中"
      });
      saveState();
      closeModal();
      initSelectors();
      renderCurrentModule();
      showToast("新甲方专案《" + name + "》已接入成功，顶部筛选与图表已同步加载！");
    }

    function openNewRuleModal() {
      const projects = appState.data.projects || [];
      let projOpts = "";
      projects.forEach(function(p) {
        projOpts += '<option value="' + escapeHtml(p.project_id) + '">' + escapeHtml(p.project_name) + '</option>';
      });

      const bodyHtml =
        '<div class="form-row"><label>所属甲方专案</label><select id="newRuleProject">' + projOpts + '</select></div>' +
        '<div class="form-row"><label>规则类别</label>' +
          '<select id="newRuleCategory">' +
            '<option value="同名异义字段映射">同名异义字段映射</option>' +
            '<option value="主键去重规则">主键去重规则</option>' +
            '<option value="准入硬性阻断规则">准入硬性阻断规则</option>' +
            '<option value="报表回款率口径">报表回款率口径</option>' +
          '</select>' +
        '</div>' +
        '<div class="form-row"><label>规则名称</label><input type="text" id="newRuleName" value="招联金融企微减免承诺字段隔离规则" /></div>' +
        '<div class="form-row"><label>规则表达式</label><input type="text" id="newRuleExpr" value="IF field=\'减免金额\' AND auth_code IS NULL THEN FLAG_REVIEW" /></div>' +
        '<div class="form-row"><label>版本变更原因说明</label><textarea id="newRuleReason" rows="2">防止未获甲方授权批文的手填减免金额直接计入对账表</textarea></div>';

      const footerHtml =
        '<button class="btn" onclick="closeModal()">取消</button>' +
        '<button class="btn btn-primary" onclick="submitNewRuleModal()">保存并发布新版本规则</button>';

      openModal("新增项目规则版本配置", bodyHtml, footerHtml);
    }

    function submitNewRuleModal() {
      const projId = document.getElementById("newRuleProject").value;
      const cat = document.getElementById("newRuleCategory").value;
      const name = document.getElementById("newRuleName").value.trim() || "自定义业务规则";
      const expr = document.getElementById("newRuleExpr").value.trim() || "STANDARD_RULE";
      const reason = document.getElementById("newRuleReason").value.trim() || "业务规则例行升级";
      const proj = (appState.data.projects || []).find(function(p) { return p.project_id === projId; }) || appState.data.projects[0];

      const newId = "CFG-0" + ((appState.data.rule_configs || []).length + 1);
      appState.data.rule_configs.unshift({
        config_id: newId,
        project_id: proj.project_id,
        project_name: proj.project_name,
        config_category: cat,
        rule_name: name,
        rule_expression: expr,
        version: "v3.0",
        effective_date: "2026-10-25",
        updated_by: getCurrentRole().user_name || "管理员",
        status: "生效中",
        change_reason: reason
      });

      saveState();
      closeModal();
      renderCurrentModule();
      showToast("已发布新规则配置 " + newId + "（版本 v3.0）！");
    }

    // =========================================================================
    // 抽屉、模态框、CSV 导出与重置辅助函数
    // =========================================================================
    function openDrawer(title, bodyHtml, footerHtml) {
      document.getElementById("drawerTitle").textContent = title;
      document.getElementById("drawerBody").innerHTML = bodyHtml;
      document.getElementById("drawerFooter").innerHTML = footerHtml || '<button class="btn" onclick="closeDrawer()">关闭</button>';
      const bd = document.getElementById("detailDrawerBackdrop");
      bd.setAttribute("role", "dialog");
      bd.setAttribute("aria-modal", "true");
      bd.classList.add("open");
    }

    function closeDrawer() {
      document.getElementById("detailDrawerBackdrop").classList.remove("open");
    }

    function openModal(title, bodyHtml, footerHtml) {
      document.getElementById("modalTitle").textContent = title;
      document.getElementById("modalBody").innerHTML = bodyHtml;
      document.getElementById("modalFooter").innerHTML = footerHtml || '<button class="btn" onclick="closeModal()">关闭</button>';
      const mb = document.getElementById("actionModalBackdrop");
      mb.setAttribute("role", "dialog");
      mb.setAttribute("aria-modal", "true");
      mb.classList.add("open");
    }

    function closeModal() {
      document.getElementById("actionModalBackdrop").classList.remove("open");
    }

    function handleBackdropClick(event, backdropId) {
      if (event.target && event.target.id === backdropId) {
        if (backdropId === "detailDrawerBackdrop") closeDrawer();
        if (backdropId === "actionModalBackdrop") closeModal();
        if (backdropId === "cmdPaletteBackdrop") closeCmdPalette();
      }
    }

    function exportCurrentViewCsv() {
      if (appState.selectedRoleId === "collector_agent" || appState.selectedRoleId === "operator") {
        showToast("权限拦截：当前一线角色禁止批量导出全量业务明细 CSV");
        return;
      }
      const d = appState.data || {};
      const lines = [];
      let rowCount = 0;

      if (isCollectionMode()) {
        const cases = (d.cases || []).filter(matchesGlobalFilter);
        const headers = ["案件编号", "合同编号", "所属专案", "债务人", "城市", "账龄", "逾期天数", "委案本金", "委案总额", "已对账实收", "待对账挂账", "准入状态", "承接坐席", "催收状态"];
        lines.push(headers.map(csvEscape).join(","));
        cases.forEach(function(c) {
          lines.push([
            c.case_id, c.contract_no, c.project_name, c.debtor_name, c.city,
            c.overdue_stage, c.overdue_days, c.principal_amount, c.total_debt_amount,
            c.repaid_amount, c.pending_reconcile_amount, c.admission_status,
            c.assigned_collector, c.collection_status
          ].map(csvEscape).join(","));
        });
        rowCount = cases.length;
      } else {
        const recs = (d.records || []).filter(matchesGlobalFilter);
        const cols = (d.ui_schema && d.ui_schema.columns) || [];
        lines.push(cols.map(function(col) { return csvEscape(col.label); }).join(","));
        recs.forEach(function(r) {
          lines.push(cols.map(function(col) { return csvEscape(r[col.key]); }).join(","));
        });
        rowCount = recs.length;
      }

      const blob = new Blob(["\uFEFF" + lines.join("\n")], { type: "text/csv;charset=utf-8;" });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = ((d.meta && d.meta.client_name) || "业务") + "_明细导出_" + appState.selectedProjectId + ".csv";
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);
      showToast("已导出 " + rowCount + " 条业务明细记录至 CSV 文件");
    }

    function resetDemoState() {
      localStorage.removeItem(getStorageKey());
      appState.data = cloneDeep(window.__DEMO_SEED_DATA__ || {});
      syncDerivedMetrics();
      appState.selectedProjectId = "ALL";
      appState.selectedRoleId = "admin";
      appState.searchKeyword = "";
      appState.overviewPage = 1;
      appState.assignmentPage = 1;
      appState.genericPage = 1;
      appState.historyQueryInput = "";
      appState.historyQueryResult = "";
      const si = document.getElementById("globalSearchInput");
      if (si) si.value = "";
      initSelectors();
      renderCurrentModule();
      showToast("已恢复系统初始业务种子数据！");
    }

    // =========================================================================
    // Cmd+K 全局快捷命令面板 (支持模块跳转、专案/角色切换与单据直达)
    // =========================================================================
    let _cmdItems = [];
    let _cmdSelectedIdx = 0;

    function openCmdPalette() {
      const bd = document.getElementById("cmdPaletteBackdrop");
      const inp = document.getElementById("cmdPaletteInput");
      if (!bd || !inp) return;
      bd.classList.add("open");
      inp.value = "";
      filterCmdPalette("");
      setTimeout(function() { inp.focus(); }, 20);
    }

    function closeCmdPalette() {
      const bd = document.getElementById("cmdPaletteBackdrop");
      if (bd) bd.classList.remove("open");
    }

    function filterCmdPalette(query) {
      const q = String(query || "").trim().toLowerCase();
      const d = appState.data || {};
      const items = [];

      getActiveModulesList().forEach(function(m) {
        if (!q || (m.label + " " + (m.title || "")).toLowerCase().indexOf(q) !== -1) {
          items.push({ group: "业务模块", label: m.label, sub: "切换视图", action: "module:" + m.key });
        }
      });

      (d.projects || []).forEach(function(p) {
        if (!q || p.project_name.toLowerCase().indexOf(q) !== -1) {
          items.push({ group: "专案过滤", label: p.project_name, sub: "筛选专案", action: "project:" + p.project_id });
        }
      });

      (d.roles || []).forEach(function(r) {
        if (!q || (r.role_name + " " + (r.user_name || "")).toLowerCase().indexOf(q) !== -1) {
          items.push({ group: "角色视角", label: (r.user_name || r.role_name) + " · " + r.role_name, sub: "切换岗位", action: "role:" + r.role_id });
        }
      });

      if (isCollectionMode()) {
        (d.cases || []).filter(function(c) {
          return !q || (c.case_id + " " + c.debtor_name + " " + c.assigned_collector).toLowerCase().indexOf(q) !== -1;
        }).slice(0, 6).forEach(function(c) {
          items.push({ group: "案件直达", label: c.case_id + " · " + c.debtor_name, sub: formatMoney(c.principal_amount), action: "case:" + c.case_id });
        });
      } else {
        (d.records || []).filter(function(r) {
          return !q || (r.record_id + " " + r.title).toLowerCase().indexOf(q) !== -1;
        }).slice(0, 6).forEach(function(r) {
          items.push({ group: "单据直达", label: r.record_id + " · " + r.title, sub: formatMoney(r.metric_primary), action: "record:" + r.record_id });
        });
      }

      _cmdItems = items;
      _cmdSelectedIdx = 0;
      renderCmdList();
    }

    function renderCmdList() {
      const listEl = document.getElementById("cmdPaletteList");
      if (!listEl) return;
      if (_cmdItems.length === 0) {
        listEl.innerHTML = '<div style="padding:24px;text-align:center;color:var(--text-muted)">未找到匹配的模块、专案或记录</div>';
        return;
      }
      let html = "";
      let lastGroup = "";
      _cmdItems.forEach(function(it, idx) {
        if (it.group !== lastGroup) {
          html += '<div class="cmd-group-label">' + escapeHtml(it.group) + '</div>';
          lastGroup = it.group;
        }
        html += '<button class="cmd-item' + (idx === _cmdSelectedIdx ? " selected" : "") + '" onclick="execCmdItem(' + idx + ')">' +
          '<span>' + escapeHtml(it.label) + '</span>' +
          '<span class="cmd-item-sub num">' + escapeHtml(it.sub) + '</span>' +
        '</button>';
      });
      listEl.innerHTML = html;
    }

    function execCmdItem(idx) {
      const it = _cmdItems[idx];
      if (!it) return;
      closeCmdPalette();
      const parts = it.action.split(":");
      const kind = parts[0];
      const val = parts.slice(1).join(":");
      if (kind === "module") switchModule(val);
      else if (kind === "project") {
        const ps = document.getElementById("globalProjectSelect");
        if (ps) ps.value = val;
        handleProjectChange(val);
      } else if (kind === "role") selectAccountRole(val);
      else if (kind === "case") openCaseDetailDrawer(val);
      else if (kind === "record") openGenericRecordDrawer(val);
    }

    function handleCmdInputKeydown(evt) {
      if (evt.key === "ArrowDown") {
        evt.preventDefault();
        if (_cmdItems.length > 0) {
          _cmdSelectedIdx = (_cmdSelectedIdx + 1) % _cmdItems.length;
          renderCmdList();
        }
      } else if (evt.key === "ArrowUp") {
        evt.preventDefault();
        if (_cmdItems.length > 0) {
          _cmdSelectedIdx = (_cmdSelectedIdx - 1 + _cmdItems.length) % _cmdItems.length;
          renderCmdList();
        }
      } else if (evt.key === "Enter") {
        evt.preventDefault();
        execCmdItem(_cmdSelectedIdx);
      }
    }

    // 启动应用
    window.addEventListener("DOMContentLoaded", function() {
      loadInitialState();
      initSelectors();
      renderCurrentModule();
      // 绑定中文输入法组合事件，避免拼音未上屏时高频触发全局重绘
      const searchEl = document.getElementById("globalSearchInput");
      if (searchEl) {
        searchEl.addEventListener("compositionstart", function() { _isSearchComposing = true; });
        searchEl.addEventListener("compositionend", function(e) {
          _isSearchComposing = false;
          handleSearchInputDebounced(e.target.value);
        });
      }
      // 全局快捷键：Cmd+K / Ctrl+K 打开命令面板；Escape 依次关闭最顶层弹窗
      document.addEventListener("keydown", function(e) {
        if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
          e.preventDefault();
          const cmdBd = document.getElementById("cmdPaletteBackdrop");
          if (cmdBd && cmdBd.classList.contains("open")) closeCmdPalette();
          else openCmdPalette();
          return;
        }
        if (e.key !== "Escape") return;
        const cmdBd = document.getElementById("cmdPaletteBackdrop");
        if (cmdBd && cmdBd.classList.contains("open")) { closeCmdPalette(); return; }
        const mb = document.getElementById("actionModalBackdrop");
        if (mb && mb.classList.contains("open")) { closeModal(); return; }
        const db = document.getElementById("detailDrawerBackdrop");
        if (db && db.classList.contains("open")) { closeDrawer(); return; }
        const pop = document.getElementById("accountPopover");
        if (pop && pop.classList.contains("open")) { pop.classList.remove("open"); }
      });
      // 点击页面空白处自动收起账号角色弹窗
      document.addEventListener("click", function(e) {
        const pop = document.getElementById("accountPopover");
        if (pop && pop.classList.contains("open") && !e.target.closest(".account-menu-wrap")) {
          pop.classList.remove("open");
        }
      });
    });
  </script>
</body>
</html>
"""


def scaffold_demo(
    client_name: str,
    industry: str,
    rows: int,
    output_dir: Path,
    prd_info: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """生成完整的纯业务 Web Demo 目录产物（index.html + demo_data.js + seed_data.json）"""
    output_dir.mkdir(parents=True, exist_ok=True)

    # 清理旧版本可能遗留的噪音文档文件
    for legacy_file in [
        "PITCH_PLAYBOOK.md",
        "DEMO_PLAYBOOK.md",
        "ARCHITECTURE_BRIEF.md",
        "mock_data.js",
        "demo_payload.json",
    ]:
        legacy_path = output_dir / legacy_file
        if legacy_path.exists():
            legacy_path.unlink()

    payload = generate_dataset(client_name=client_name, industry=industry, rows=rows, prd_info=prd_info)
    json_path = output_dir / "seed_data.json"
    js_path = output_dir / "demo_data.js"
    write_outputs(payload, json_path=json_path, js_path=js_path)

    # 按业务行业注入差异化视觉主题令牌（避免所有行业千篇一律单一靛蓝）
    industry_themes = {
        "collection-datacenter": ("#2563EB", "#1D4ED8", "#EFF6FF"),
        "ecommerce": ("#4F46E5", "#4338CA", "#EEF2FF"),
        "cloud-finops": ("#0284C7", "#0369A1", "#E0F2FE"),
        "gaming": ("#7C3AED", "#6D28D9", "#F5F3FF"),
    }
    primary_color, primary_hover, primary_light = industry_themes.get(
        industry, ("#0F766E", "#115E59", "#F0FDFA")
    )

    system_title = payload["meta"]["system_title"]
    html_content = (
        HTML_TEMPLATE.replace("__SYSTEM_TITLE__", system_title)
        .replace("__CLIENT_NAME__", client_name)
        .replace("__PRIMARY_COLOR__", primary_color)
        .replace("__PRIMARY_HOVER__", primary_hover)
        .replace("__PRIMARY_LIGHT__", primary_light)
    )
    index_path = output_dir / "index.html"
    index_path.write_text(html_content, encoding="utf-8")

    row_count = len(payload.get("cases") or payload.get("records") or [])
    return {
        "index_html": str(index_path),
        "demo_data_js": str(js_path),
        "seed_data_json": str(json_path),
        "record_count": row_count,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="生成清爽浅色 SaaS 风格的纯业务客户 Web Demo (v3.1.0)")
    parser.add_argument("--prd", default="", help="可选：需求说明书文档路径（自动提取客户名、行业模型与业务模块）")
    parser.add_argument("--client", default="", help="客户名称，例如：测试企业（若传入 --prd 可自动识别）")
    parser.add_argument(
        "--industry",
        default="",
        choices=["", "collection-datacenter", "ecommerce", "cloud-finops", "gaming", "custom-prd"],
        help="所属行业模板",
    )
    parser.add_argument("--rows", type=int, default=40, help="核心业务记录条数（默认 40）")
    parser.add_argument("--output-dir", required=True, help="Web Demo 输出目录路径")

    args = parser.parse_args()
    client_name = args.client.strip()
    industry = args.industry.strip()
    prd_info: Dict[str, Any] | None = None

    if args.prd:
        prd_info = parse_prd_document(Path(args.prd))
        if not client_name:
            client_name = prd_info["client_name"]
        if not industry:
            industry = prd_info["industry"]

    if not client_name:
        parser.error("请提供 --client <客户名称> 或 --prd <需求文档路径>")
    if not industry:
        industry = "collection-datacenter"

    out_dir = Path(args.output_dir)
    result = scaffold_demo(
        client_name=client_name,
        industry=industry,
        rows=args.rows,
        output_dir=out_dir,
        prd_info=prd_info,
    )
    print(f"[OK] 纯业务客户 Web Demo 已生成：{result['index_html']}（客户：{client_name}，行业：{industry}，含 {result['record_count']} 条业务记录）")


if __name__ == "__main__":
    main()
