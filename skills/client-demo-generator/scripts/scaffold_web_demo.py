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
      --text-muted: #64748B;
      --primary: #4F46E5;
      --primary-hover: #4338CA;
      --primary-light: #EEF2FF;
      --success: #16A34A;
      --success-bg: #DCFCE7;
      --warning: #D97706;
      --warning-bg: #FEF3C7;
      --danger: #DC2626;
      --danger-bg: #FEE2E2;
      --info: #0284C7;
      --info-bg: #E0F2FE;
      --radius-sm: 6px;
      --radius-md: 10px;
      --radius-lg: 12px;
      --shadow-xs: 0 1px 2px rgba(15, 23, 42, 0.04);
      --shadow-sm: 0 1px 3px rgba(15, 23, 42, 0.06), 0 1px 2px rgba(15, 23, 42, 0.04);
      --shadow-lg: 0 10px 25px -5px rgba(15, 23, 42, 0.12), 0 8px 10px -6px rgba(15, 23, 42, 0.08);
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
      font-size: 13.5px;
      line-height: 1.55;
      -webkit-font-smoothing: antialiased;
    }

    .num {
      font-variant-numeric: tabular-nums;
      font-feature-settings: "tnum";
    }

    /* 整体双栏应用骨架 */
    .app-shell {
      display: grid;
      grid-template-columns: 236px 1fr;
      min-height: 100vh;
    }

    /* 左侧企业导航栏 */
    .sidebar {
      background: var(--surface);
      border-right: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      position: sticky;
      top: 0;
      height: 100vh;
      z-index: 20;
    }

    .brand-header {
      padding: 18px 18px 14px;
      border-bottom: 1px solid var(--border);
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
      background: var(--primary);
      color: #FFFFFF;
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 700;
      font-size: 15px;
      box-shadow: 0 2px 6px rgba(79, 70, 229, 0.28);
      flex-shrink: 0;
    }

    .brand-title {
      font-size: 15px;
      font-weight: 700;
      color: var(--text-main);
      letter-spacing: -0.01em;
    }

    .brand-sub {
      font-size: 11.5px;
      color: var(--text-muted);
      margin-top: 4px;
    }

    .nav-section-label {
      padding: 16px 18px 6px;
      font-size: 11px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--text-muted);
    }

    .nav-list {
      list-style: none;
      padding: 0 10px;
      flex: 1;
      overflow-y: auto;
    }

    .nav-item {
      display: flex;
      align-items: center;
      justify-content: space-between;
      width: 100%;
      padding: 10px 12px;
      margin-bottom: 4px;
      border: none;
      background: transparent;
      border-radius: var(--radius-sm);
      color: var(--text-secondary);
      font-size: 13.5px;
      font-weight: 500;
      cursor: pointer;
      text-align: left;
      transition: all 0.15s ease;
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
      gap: 9px;
    }

    .nav-badge {
      font-size: 11px;
      font-weight: 600;
      padding: 1px 7px;
      border-radius: 999px;
      background: var(--surface-hover);
      color: var(--text-secondary);
      white-space: nowrap;
      flex-shrink: 0;
    }

    .nav-item.active .nav-badge {
      background: #E0E7FF;
      color: var(--primary);
    }

    .nav-badge.warn {
      background: var(--warning-bg);
      color: var(--warning);
    }

    .sidebar-footer {
      padding: 14px 16px;
      border-top: 1px solid var(--border);
      background: var(--surface-subtle);
      font-size: 12px;
      color: var(--text-secondary);
    }

    .role-pill-box {
      display: flex;
      flex-direction: column;
      gap: 4px;
    }

    .role-pill-label {
      font-size: 11px;
      color: var(--text-muted);
    }

    .role-pill-current {
      font-weight: 600;
      color: var(--text-main);
    }

    /* 右侧主工作区 */
    .main-area {
      display: flex;
      flex-direction: column;
      min-width: 0;
    }

    /* 顶部全局工具栏 */
    .topbar {
      background: var(--surface);
      border-bottom: 1px solid var(--border);
      padding: 10px 22px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      position: sticky;
      top: 0;
      z-index: 15;
    }

    .topbar-left {
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: nowrap;
      min-width: 0;
    }

    .page-heading {
      font-size: 15px;
      font-weight: 700;
      color: var(--text-main);
      white-space: nowrap;
    }

    .control-group {
      display: flex;
      align-items: center;
      gap: 6px;
    }

    .control-label {
      font-size: 12px;
      color: var(--text-secondary);
      font-weight: 500;
      white-space: nowrap;
    }

    .select-input, .text-input {
      height: 32px;
      padding: 0 10px;
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      background: var(--surface);
      color: var(--text-main);
      font-size: 12.5px;
      outline: none;
      max-width: 210px;
      transition: border-color 0.15s ease;
    }

    .select-input:focus, .text-input:focus {
      border-color: var(--primary);
      box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.12);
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
      transition: all 0.15s ease;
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
      height: 27px;
      padding: 0 9px;
      font-size: 12px;
      border-radius: 5px;
    }

    /* 内容容器 */
    .workspace-body {
      padding: 20px 24px 36px;
      max-width: 1600px;
      width: 100%;
    }

    /* 权限与当前项目上下文提示条 */
    .context-strip {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 10px 16px;
      margin-bottom: 16px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      box-shadow: var(--shadow-xs);
      font-size: 12.5px;
    }

    .context-strip-left {
      display: flex;
      align-items: center;
      gap: 16px;
      flex-wrap: wrap;
    }

    .context-item {
      display: flex;
      align-items: center;
      gap: 6px;
      color: var(--text-secondary);
    }

    .context-item strong {
      color: var(--text-main);
    }

    /* KPI 指标卡片网格 */
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 16px;
      margin-bottom: 18px;
    }

    .kpi-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 16px 18px;
      box-shadow: var(--shadow-sm);
    }

    .kpi-label {
      font-size: 12.5px;
      color: var(--text-secondary);
      font-weight: 500;
      display: flex;
      align-items: center;
      justify-content: space-between;
    }

    .kpi-value {
      font-size: 23px;
      font-weight: 700;
      color: var(--text-main);
      margin: 8px 0 6px;
      letter-spacing: -0.02em;
    }

    .kpi-sub {
      font-size: 12px;
      color: var(--text-muted);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
    }

    /* 通用白底卡片 */
    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      box-shadow: var(--shadow-sm);
      margin-bottom: 18px;
      overflow: hidden;
    }

    .card-header {
      padding: 14px 18px;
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
      font-size: 14.5px;
      font-weight: 600;
      color: var(--text-main);
    }

    .card-subtitle {
      font-size: 12px;
      color: var(--text-muted);
    }

    .card-body {
      padding: 16px 18px;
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
      font-size: 13px;
      font-weight: 500;
      color: var(--text-secondary);
      cursor: pointer;
      transition: all 0.15s ease;
    }

    .subtab-btn.active {
      background: var(--surface);
      color: var(--primary);
      font-weight: 600;
      box-shadow: var(--shadow-xs);
    }

    /* 过滤胶囊栏 */
    .filter-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
      margin-bottom: 12px;
    }

    .chip-group {
      display: flex;
      align-items: center;
      gap: 6px;
      flex-wrap: wrap;
    }

    .filter-chip {
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text-secondary);
      padding: 5px 11px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 500;
      cursor: pointer;
      transition: all 0.15s ease;
    }

    .filter-chip:hover {
      background: var(--surface-hover);
      color: var(--text-main);
    }

    .filter-chip.active {
      background: var(--primary);
      border-color: var(--primary);
      color: #FFFFFF;
    }

    /* 语义状态标签 */
    .badge {
      display: inline-flex;
      align-items: center;
      padding: 2px 8px;
      border-radius: 999px;
      font-size: 11.5px;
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
      font-size: 12px;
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

    .cell-muted {
      color: var(--text-muted);
      font-size: 12px;
    }

    .highlight-risk {
      background: #FEE2E2;
      color: #B91C1C;
      padding: 1px 5px;
      border-radius: 4px;
      font-weight: 600;
    }

    /* 坐席负载卡片网格 */
    .collector-grid {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 12px;
      margin-bottom: 16px;
    }

    .collector-card {
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      padding: 12px;
      background: var(--surface-subtle);
    }

    .progress-bar-bg {
      height: 7px;
      background: #E2E8F0;
      border-radius: 999px;
      overflow: hidden;
      margin: 8px 0 6px;
    }

    .progress-bar-fill {
      height: 100%;
      background: var(--primary);
      border-radius: 999px;
      transition: width 0.25s ease;
    }

    /* 沙箱控制面板 */
    .sandbox-bar {
      background: var(--primary-light);
      border: 1px solid #C7D2FE;
      border-radius: var(--radius-md);
      padding: 14px 18px;
      margin-bottom: 16px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      flex-wrap: wrap;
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
      font-size: 15.5px;
      font-weight: 700;
      color: var(--text-main);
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
      font-size: 11.5px;
      color: var(--text-muted);
    }

    .kv-item-val {
      font-size: 13.5px;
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
      font-size: 12.5px;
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
      font-size: 12.5px;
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
      font-size: 12.5px;
      line-height: 1.65;
      color: var(--text-secondary);
    }

    .btn-locked {
      opacity: 0.48;
      cursor: not-allowed;
      background: var(--surface-subtle);
      color: var(--text-muted);
    }

    @media (max-width: 1100px) {
      .app-shell {
        grid-template-columns: 1fr;
      }
      .sidebar {
        position: fixed;
        left: -240px;
        top: 0;
        width: 220px;
        transition: left 0.2s ease;
        box-shadow: var(--shadow-lg);
      }
      .sidebar.mobile-open {
        left: 0;
      }
      .mobile-menu-btn {
        display: inline-flex;
      }
      .kpi-grid, .collector-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
      }
      .grid-2, .source-compare-box {
        grid-template-columns: 1fr;
      }
    }
  </style>
</head>
<body>
  <div class="app-shell">
    <!-- 左侧系统导航栏 -->
    <aside class="sidebar" id="appSidebar">
      <div class="brand-header">
        <div class="brand-logo-row">
          <div class="brand-icon" id="brandIcon">业</div>
          <div>
            <div class="brand-title" id="brandTitle">__SYSTEM_TITLE__</div>
            <div class="brand-sub" id="brandSub">智能业务工作台 v3.1</div>
          </div>
        </div>
      </div>

      <div class="nav-section-label">核心业务模块</div>
      <ul class="nav-list" id="sidebarNav"></ul>

      <div class="sidebar-footer">
        <div class="role-pill-box">
          <span class="role-pill-label">当前登录角色与操作范围</span>
          <span class="role-pill-current" id="sidebarRoleName">系统管理员</span>
          <span class="cell-muted" id="sidebarRoleDesc">加载中...</span>
        </div>
      </div>
    </aside>

    <!-- 右侧主工作区 -->
    <div class="main-area">
      <!-- 顶部全局工具栏 -->
      <header class="topbar">
        <div class="topbar-left">
          <button class="btn btn-xs mobile-menu-btn" onclick="toggleMobileSidebar()">☰ 菜单</button>
          <h1 class="page-heading" id="currentModuleTitle">工作台总览</h1>
          <div class="control-group">
            <span class="control-label">业务条线/项目：</span>
            <select id="globalProjectSelect" class="select-input" onchange="handleProjectChange(this.value)">
              <option value="ALL">全部获准项目</option>
            </select>
          </div>
          <div class="control-group">
            <input
              type="text"
              id="globalSearchInput"
              class="text-input search-input"
              placeholder="搜索业务编号 / 名称 / 负责人..."
              oninput="handleSearchChange(this.value)"
            />
          </div>
        </div>

        <div class="topbar-right">
          <div class="control-group">
            <span class="control-label">角色视角：</span>
            <select id="globalRoleSelect" class="select-input" onchange="handleRoleChange(this.value)"></select>
          </div>
          <button class="btn" id="exportCsvBtn" onclick="exportCurrentViewCsv()">⬇ 导出当前明细 CSV</button>
          <button class="btn" onclick="resetDemoState()">↺ 重置演示数据</button>
        </div>
      </header>

      <!-- 主内容渲染容器 -->
      <main class="workspace-body">
        <!-- 当前项目口径与角色权限上下文说明条 -->
        <div class="context-strip" id="projectContextStrip"></div>

        <!-- 动态业务视图挂载点 -->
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

  <!-- 引入种子数据脚本 -->
  <script src="demo_data.js"></script>
  <script>
    // =========================================================================
    // 状态管理、动态 Schema 驱动与真联动计算引擎 (v3.1.0)
    // =========================================================================
    const SCHEMA_VERSION = "3.1.0";

    const COLLECTION_MODULES = [
      { key: "overview", label: "工作台总览", icon: "📊", title: "工作台总览", badgeId: "badgeOverview", badgeDefault: "总览" },
      { key: "ingestion", label: "多源资料入库与清洗", icon: "📥", title: "多源资料入库与标准化清洗", badgeId: "badgeIngestion", badgeWarn: true },
      { key: "assignment", label: "准入分案与合规复核", icon: "⚖️", title: "案件准入、智能分案与合规复核", badgeId: "badgeAssignment", badgeWarn: true },
      { key: "reconciliation", label: "对账核算与风险跟进", icon: "🧾", title: "财务双向对账核算与风险跟进", badgeId: "badgeReconciliation", badgeWarn: true },
      { key: "reports", label: "经营报表与发布中心", icon: "📈", title: "多口径经营报表与发布中心", badgeId: "badgeReports" },
      { key: "archive", label: "历史留存、尽调与配置", icon: "🗄️", title: "历史数据留存、尽调匹配与规则配置", badgeId: "badgeArchive", badgeDefault: "配置" }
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

    function showToast(message) {
      const container = document.getElementById("toastContainer");
      if (!container) return;
      const item = document.createElement("div");
      item.className = "toast-msg";
      item.innerHTML = "<span>✅</span><span>" + escapeHtml(message) + "</span>";
      container.appendChild(item);
      setTimeout(function() {
        if (item.parentNode) item.parentNode.removeChild(item);
      }, 3200);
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

    // 通用原生 SVG 分组柱状图（带刻度网格与数值标注，零外部依赖）
    function renderSvgGroupedBarChart(items, labelA, labelB, isPercent) {
      if (!items || items.length === 0) return '<div class="cell-muted">暂无可展示的对比数据</div>';
      const w = 600, h = 230, padL = 46, padR = 18, padT = 26, padB = 46;
      const plotW = w - padL - padR;
      const plotH = h - padT - padB;
      let maxVal = 0;
      items.forEach(function(it) {
        maxVal = Math.max(maxVal, Number(it.valA || 0), Number(it.valB || 0));
      });
      if (maxVal <= 0) maxVal = 10;
      maxVal = maxVal * 1.18;

      let svg = '<div class="svg-chart-wrap"><svg viewBox="0 0 ' + w + ' ' + h + '" style="width:100%;height:auto;max-height:240px;display:block">';
      // 图例
      svg += '<rect x="' + padL + '" y="6" width="10" height="10" rx="2" fill="#4F46E5" />' +
             '<text x="' + (padL + 15) + '" y="15" font-size="11" fill="#475569">' + escapeHtml(labelA) + '</text>' +
             '<rect x="' + (padL + 135) + '" y="6" width="10" height="10" rx="2" fill="#16A34A" />' +
             '<text x="' + (padL + 150) + '" y="15" font-size="11" fill="#475569">' + escapeHtml(labelB) + '</text>';

      // 横向网格线
      for (let g = 0; g <= 4; g++) {
        const y = padT + plotH - (plotH * g / 4);
        const tickVal = (maxVal * g / 4);
        const tickText = isPercent ? tickVal.toFixed(1) + "%" : (tickVal >= 10000 ? (tickVal / 10000).toFixed(0) + "万" : tickVal.toFixed(0));
        svg += '<line x1="' + padL + '" y1="' + y.toFixed(1) + '" x2="' + (w - padR) + '" y2="' + y.toFixed(1) + '" stroke="#E2E8F0" stroke-dasharray="3 3" />' +
               '<text x="' + (padL - 6) + '" y="' + (y + 3).toFixed(1) + '" text-anchor="end" font-size="10" fill="#64748B">' + tickText + '</text>';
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

        svg += '<rect x="' + (cx - barW - 3).toFixed(1) + '" y="' + yA.toFixed(1) + '" width="' + barW.toFixed(1) + '" height="' + hA.toFixed(1) + '" rx="3" fill="#4F46E5">' +
                 '<title>' + escapeHtml(it.name) + ' · ' + escapeHtml(labelA) + ': ' + txtA + '</title></rect>' +
               '<text x="' + (cx - barW / 2 - 3).toFixed(1) + '" y="' + (yA - 4).toFixed(1) + '" text-anchor="middle" font-size="9.5" fill="#4F46E5" font-weight="600">' + txtA + '</text>' +
               '<rect x="' + (cx + 3).toFixed(1) + '" y="' + yB.toFixed(1) + '" width="' + barW.toFixed(1) + '" height="' + hB.toFixed(1) + '" rx="3" fill="#16A34A">' +
                 '<title>' + escapeHtml(it.name) + ' · ' + escapeHtml(labelB) + ': ' + txtB + '</title></rect>' +
               '<text x="' + (cx + barW / 2 + 3).toFixed(1) + '" y="' + (yB - 4).toFixed(1) + '" text-anchor="middle" font-size="9.5" fill="#16A34A" font-weight="600">' + txtB + '</text>' +
               '<text x="' + cx.toFixed(1) + '" y="' + (h - 22) + '" text-anchor="middle" font-size="11" fill="#334155" font-weight="600">' + escapeHtml(it.shortName || it.name) + '</text>' +
               '<text x="' + cx.toFixed(1) + '" y="' + (h - 8) + '" text-anchor="middle" font-size="9.5" fill="#64748B">' + escapeHtml(it.subLabel || "") + '</text>';
      });

      svg += '</svg></div>';
      return svg;
    }

    // 通用原生 SVG 折线趋势图
    function renderSvgLineChart(points, titleText) {
      if (!points || points.length === 0) return '<div class="cell-muted">暂无月度趋势数据</div>';
      const w = 640, h = 180, padL = 48, padR = 28, padT = 24, padB = 34;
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

      let svg = '<div class="svg-chart-wrap"><svg viewBox="0 0 ' + w + ' ' + h + '" style="width:100%;height:auto;max-height:190px;display:block">';
      svg += '<text x="' + padL + '" y="14" font-size="11" fill="#475569" font-weight="600">' + escapeHtml(titleText) + '</text>';
      for (let g = 0; g <= 3; g++) {
        const y = padT + plotH - (plotH * g / 3);
        const v = lo + (span * g / 3);
        svg += '<line x1="' + padL + '" y1="' + y.toFixed(1) + '" x2="' + (w - padR) + '" y2="' + y.toFixed(1) + '" stroke="#E2E8F0" stroke-dasharray="3 3" />' +
               '<text x="' + (padL - 6) + '" y="' + (y + 3).toFixed(1) + '" text-anchor="end" font-size="10" fill="#64748B">' + v.toFixed(1) + '%</text>';
      }

      const coords = points.map(function(p, idx) {
        const x = points.length === 1 ? padL + plotW / 2 : padL + (plotW * idx) / (points.length - 1);
        const y = padT + plotH - ((Number(p.value) - lo) / span) * plotH;
        return { x: x, y: y, label: p.label, value: Number(p.value) };
      });
      if (coords.length > 1) {
        const dPath = coords.map(function(c, i) { return (i === 0 ? "M" : "L") + c.x.toFixed(1) + " " + c.y.toFixed(1); }).join(" ");
        svg += '<path d="' + dPath + '" fill="none" stroke="#4F46E5" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" />';
      }
      coords.forEach(function(c) {
        svg += '<circle cx="' + c.x.toFixed(1) + '" cy="' + c.y.toFixed(1) + '" r="4.5" fill="#FFFFFF" stroke="#4F46E5" stroke-width="2.5"><title>' + escapeHtml(c.label) + ': ' + c.value.toFixed(2) + '%</title></circle>' +
               '<text x="' + c.x.toFixed(1) + '" y="' + (c.y - 9).toFixed(1) + '" text-anchor="middle" font-size="10.5" fill="#4F46E5" font-weight="700">' + c.value.toFixed(2) + '%</text>' +
               '<text x="' + c.x.toFixed(1) + '" y="' + (h - 10) + '" text-anchor="middle" font-size="10.5" fill="#475569">' + escapeHtml(c.label) + '</text>';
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
          '<select class="select-input" style="padding:4px 8px;font-size:12px" onchange="changeGlobalPageSize(this.value)">' +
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
      return (schema.modules || [{ key: "overview", label: "工作台总览", icon: "📊" }]).map(function(m) {
        return { key: m.key, label: m.label, icon: m.icon || "📋", title: m.label };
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
      if (brandSub) brandSub.textContent = isCollectionMode() ? "一期数据中心工作台 v3.1" : "企业级智能工作台 v3.1";
      if (searchInput) {
        searchInput.placeholder = isCollectionMode()
          ? "搜索案件号 / 债务人 / 合同号 / 坐席..."
          : (schema.search_placeholder || "搜索单号 / 业务名称 / 负责人...");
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
          navHtml += '<li><button class="nav-item' + activeCls + '" onclick="switchModule(\'' + m.key + '\')">' +
            '<span class="nav-item-left"><span>' + m.icon + '</span><span>' + escapeHtml(m.label) + '</span></span>' +
            badgeHtml + '</button></li>';
        });
        navEl.innerHTML = navHtml;
      }

      const projSelect = document.getElementById("globalProjectSelect");
      if (projSelect && d.projects) {
        let html = '<option value="ALL">全部获准项目（' + d.projects.length + '个条线汇总）</option>';
        d.projects.forEach(function(p) {
          html += '<option value="' + escapeHtml(p.project_id) + '">' + escapeHtml(p.project_name) + '（' + escapeHtml(p.caliber_name || "标准口径") + '）</option>';
        });
        projSelect.innerHTML = html;
        projSelect.value = appState.selectedProjectId;
      }

      const roleSelect = document.getElementById("globalRoleSelect");
      if (roleSelect && d.roles) {
        let rHtml = "";
        d.roles.forEach(function(r) {
          rHtml += '<option value="' + escapeHtml(r.role_id) + '">' + escapeHtml(r.role_name) + '</option>';
        });
        roleSelect.innerHTML = rHtml;
        roleSelect.value = appState.selectedRoleId;
      }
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
        if (bIngest) bIngest.textContent = pendingBatches > 0 ? pendingBatches + " 待审" : "正常";
        const bAssign = document.getElementById("badgeAssignment");
        if (bAssign) bAssign.textContent = pendingComp > 0 ? pendingComp + " 待复核" : "已对齐";
        const bRecon = document.getElementById("badgeReconciliation");
        if (bRecon) bRecon.textContent = (pendingRecon + openRisks) > 0 ? (pendingRecon + openRisks) + " 待办" : "已清零";
        const bReports = document.getElementById("badgeReports");
        if (bReports) bReports.textContent = (d.reports || []).length + " 份";
      }

      const role = getCurrentRole();
      const sRoleName = document.getElementById("sidebarRoleName");
      const sRoleDesc = document.getElementById("sidebarRoleDesc");
      if (sRoleName) sRoleName.textContent = role.user_name || role.role_name;
      if (sRoleDesc) sRoleDesc.textContent = role.scope_desc || "";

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

      const strip = document.getElementById("projectContextStrip");
      if (!strip) return;
      if (appState.selectedProjectId === "ALL") {
        strip.innerHTML =
          '<div class="context-strip-left">' +
            '<div class="context-item"><span>🏢 当前范围：</span><strong>全部获准项目（' + (d.projects || []).length + '个条线）</strong></div>' +
            '<div class="context-item"><span>📐 联动机制：</span><strong>所有明细、图表明细与报表同源实时计算</strong></div>' +
            '<div class="context-item"><span>👤 当前身份：</span><strong>' + escapeHtml(role.role_name) + '</strong></div>' +
          '</div>' +
          '<div><span class="badge badge-indigo">数据实时联动已开启</span></div>';
      } else {
        const proj = (d.projects || []).find(function(p) { return p.project_id === appState.selectedProjectId; });
        if (proj) {
          strip.innerHTML =
            '<div class="context-strip-left">' +
              '<div class="context-item"><span>🏦 专案/条线：</span><strong>' + escapeHtml(proj.project_name) + '</strong></div>' +
              (proj.primary_key_rule ? '<div class="context-item"><span>🔑 去重主键：</span><strong>' + escapeHtml(proj.primary_key_rule) + '</strong></div>' : '') +
              '<div class="context-item"><span>📐 口径规则：</span><strong style="color:var(--primary)">' + escapeHtml(proj.caliber_name || "标准口径") + '</strong></div>' +
              (proj.compliance_pack ? '<div class="context-item"><span>🛡️ 合规规则：</span><strong>' + escapeHtml(proj.compliance_pack) + '</strong></div>' : '') +
            '</div>' +
            '<div><span class="badge badge-success">独立规则生效中</span></div>';
        }
      }
    }

    // =========================================================================
    // 全局导航与过滤事件处理
    // =========================================================================
    function switchModule(moduleKey) {
      appState.activeModule = moduleKey;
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
      const role = getCurrentRole();
      updateBadgesAndContext();
      renderCurrentModule();
      showToast("已切换视角为：" + role.role_name);
    }

    function handleSearchChange(val) {
      appState.searchKeyword = val || "";
      appState.overviewPage = 1;
      appState.assignmentPage = 1;
      appState.genericPage = 1;
      renderCurrentModule();
    }

    function renderCurrentModule() {
      updateBadgesAndContext();
      const viewport = document.getElementById("moduleViewport");
      if (!viewport) return;

      if (!isCollectionMode()) {
        viewport.innerHTML = renderGenericIndustryModule();
        return;
      }

      switch (appState.activeModule) {
        case "overview": viewport.innerHTML = renderOverviewModule(); break;
        case "ingestion": viewport.innerHTML = renderIngestionModule(); break;
        case "assignment": viewport.innerHTML = renderAssignmentModule(); break;
        case "reconciliation": viewport.innerHTML = renderReconciliationModule(); break;
        case "reports": viewport.innerHTML = renderReportsModule(); break;
        case "archive": viewport.innerHTML = renderArchiveModule(); break;
        default: viewport.innerHTML = renderOverviewModule();
      }
    }

    // =========================================================================
    // 通用多行业 Schema 驱动工作台（支持电商/云成本/游戏/任意 PRD 解析结果）
    // =========================================================================
    function renderGenericIndustryModule() {
      const d = appState.data || {};
      const schema = d.ui_schema || {};
      const records = (d.records || []).filter(matchesGlobalFilter);
      const projects = d.projects || [];
      const mod = appState.activeModule || "overview";

      // 计算通用 4 张 KPI
      const kpis = schema.kpis || [];
      let html = '<div class="kpi-grid">';
      kpis.forEach(function(k) {
        let sum = 0;
        records.forEach(function(r) { sum += Number(r[k.field] || 0); });
        const colorStyle = k.color === "success" ? "color:var(--success)" : (k.color === "warning" ? "color:var(--warning)" : (k.color === "primary" ? "color:var(--primary)" : ""));
        html += '<div class="kpi-card">' +
          '<div class="kpi-label"><span>' + escapeHtml(k.label) + '</span><span class="badge badge-indigo">' + records.length + ' 条记录</span></div>' +
          '<div class="kpi-value num" style="' + colorStyle + '">' + formatMoney(sum) + '</div>' +
          '<div class="kpi-sub"><span>' + escapeHtml(schema.entity_label || "业务记录") + '实时聚合</span><span>100% 联动</span></div>' +
        '</div>';
      });
      html += '</div>';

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
        html += '<div class="card"><div class="card-header"><div class="card-title-group">' +
          '<div class="card-title">' + escapeHtml(schema.chart_title || "各条线核心指标对比") + '</div>' +
          '<div class="card-subtitle">动态 SVG 柱状对比图 · 支持鼠标悬停查看精确数值</div></div></div>' +
          '<div class="card-body">' + renderSvgGroupedBarChart(chartItems, schema.chart_primary_label || "计划值", schema.chart_secondary_label || "完成值", false) + '</div></div>';
      }

      if (mod === "rules") {
        html += '<div class="card"><div class="card-header"><div class="card-title-group">' +
          '<div class="card-title">业务条线与口径规则配置</div>' +
          '<div class="card-subtitle">管理各业务条线核算口径、负责主管与状态</div></div></div>' +
          '<div class="table-wrap"><table class="data-table"><thead><tr><th>条线编号</th><th>条线名称</th><th>责任人</th><th>核心口径公式</th><th>状态</th></tr></thead><tbody>';
        projects.forEach(function(p) {
          html += '<tr><td class="num"><strong>' + escapeHtml(p.project_id) + '</strong></td><td>' + escapeHtml(p.project_name) + '</td><td>' + escapeHtml(p.manager) + '</td><td>' + escapeHtml(p.caliber_name) + '</td><td><span class="badge badge-success">' + escapeHtml(p.status) + '</span></td></tr>';
        });
        html += '</tbody></table></div></div>';
        return html;
      }

      // 明细主表（支持状态筛选 + 真分页 + 核销操作）
      const statuses = [];
      records.forEach(function(r) { if (statuses.indexOf(r.status) === -1) statuses.push(r.status); });
      const filtered = records.filter(function(r) {
        if (mod === "reconcile" && appState.genericStatusFilter === "ALL") return true;
        if (appState.genericStatusFilter === "ALL") return true;
        return r.status === appState.genericStatusFilter;
      });

      html += '<div class="filter-row"><div class="chip-group">' +
        '<button class="filter-chip ' + (appState.genericStatusFilter === "ALL" ? "active" : "") + '" onclick="setGenericStatusFilter(\'ALL\')">全部 (' + records.length + ')</button>';
      statuses.forEach(function(st) {
        html += '<button class="filter-chip ' + (appState.genericStatusFilter === st ? "active" : "") + '" onclick="setGenericStatusFilter(\'' + escapeHtml(st) + '\')">' + escapeHtml(st) + '</button>';
      });
      html += '</div></div>';

      const pageSize = appState.pageSize;
      const start = (appState.genericPage - 1) * pageSize;
      const pageRows = filtered.slice(start, start + pageSize);
      const cols = schema.columns || [];

      html += '<div class="card"><div class="card-header"><div class="card-title-group">' +
        '<div class="card-title">' + escapeHtml(schema.entity_label || "业务明细") + '台账（共 ' + filtered.length + ' 条）</div>' +
        '<div class="card-subtitle">支持详情抽屉穿透查看与异常单据核验确认，结果实时联动顶部 KPI 与图表</div></div></div>' +
        '<div class="table-wrap"><table class="data-table"><thead><tr>';
      cols.forEach(function(c) { html += '<th>' + escapeHtml(c.label) + '</th>'; });
      html += '<th>操作</th></tr></thead><tbody>';

      pageRows.forEach(function(r) {
        html += '<tr>';
        cols.forEach(function(c) {
          const val = r[c.key];
          if (c.type === "money") html += '<td class="num">' + formatMoney(val) + '</td>';
          else if (c.type === "mono") html += '<td class="num"><strong>' + escapeHtml(val) + '</strong></td>';
          else if (c.type === "badge") html += '<td><span class="badge badge-indigo">' + escapeHtml(val) + '</span></td>';
          else if (c.type === "status") {
            const cls = (String(val).indexOf("异常") !== -1 || String(val).indexOf("闲置") !== -1 || String(val).indexOf("待") !== -1) ? "badge-warning" : "badge-success";
            html += '<td><span class="badge ' + cls + '">' + escapeHtml(val) + '</span></td>';
          } else html += '<td>' + escapeHtml(val) + '</td>';
        });
        html += '<td><div style="display:flex;gap:6px">' +
          '<button class="btn btn-xs" onclick="openGenericRecordDrawer(\'' + escapeHtml(r.record_id) + '\')">详情</button>' +
          (hasPermission("reconcile") && String(r.status).indexOf("已") !== 0
            ? '<button class="btn btn-xs btn-primary" onclick="approveGenericRecord(\'' + escapeHtml(r.record_id) + '\')">核验通过</button>'
            : '') +
          '</div></td></tr>';
      });
      html += '</tbody></table></div>' + renderPaginationBar(filtered.length, appState.genericPage, pageSize, "setGenericPage") + '</div>';
      return html;
    }

    function setGenericStatusFilter(st) {
      appState.genericStatusFilter = st;
      appState.genericPage = 1;
      renderCurrentModule();
    }

    function openGenericRecordDrawer(recId) {
      const r = (appState.data.records || []).find(function(item) { return item.record_id === recId; });
      if (!r) return;
      const bodyHtml = '<div class="kv-grid">' +
        '<div><div class="kv-item-label">单据编号</div><div class="kv-item-val num">' + escapeHtml(r.record_id) + '</div></div>' +
        '<div><div class="kv-item-label">所属条线</div><div class="kv-item-val">' + escapeHtml(r.project_name) + '</div></div>' +
        '<div><div class="kv-item-label">业务事项</div><div class="kv-item-val">' + escapeHtml(r.title) + '</div></div>' +
        '<div><div class="kv-item-label">当前状态</div><div class="kv-item-val">' + escapeHtml(r.status) + '</div></div>' +
        '<div><div class="kv-item-label">主规模金额</div><div class="kv-item-val num">' + formatMoney(r.metric_primary) + '</div></div>' +
        '<div><div class="kv-item-label">已核验金额</div><div class="kv-item-val num" style="color:var(--success)">' + formatMoney(r.metric_confirmed) + '</div></div>' +
        '</div><div class="card"><div class="card-header"><div class="card-title">业务校验与流转说明</div></div><div class="card-body"><p>' + escapeHtml(r.detail_note) + '</p></div></div>';
      const footerHtml = hasPermission("reconcile") && String(r.status).indexOf("已") !== 0
        ? '<button class="btn btn-primary" onclick="approveGenericRecord(\'' + escapeHtml(r.record_id) + '\')">确认核验并更新</button>'
        : '<button class="btn btn-primary" onclick="closeDrawer()">关闭</button>';
      openDrawer("单据详情穿透 · " + r.record_id, bodyHtml, footerHtml);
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

      // 渲染 4 张核心 KPI 卡片
      let html = '<div class="kpi-grid">' +
        '<div class="kpi-card">' +
          '<div class="kpi-label"><span>在管委案本金总额</span><span class="badge badge-indigo">' + cases.length + ' 户样本</span></div>' +
          '<div class="kpi-value num">' + formatMoney(principalSum) + '</div>' +
          '<div class="kpi-sub"><span>含息费委案总额：' + formatWan(totalDebtSum) + '</span><span>可分案 ' + validCaseCount + ' / 阻断 ' + blockedCaseCount + '</span></div>' +
        '</div>' +
        '<div class="kpi-card">' +
          '<div class="kpi-label"><span>已对账确认实收回款</span><span class="badge badge-success">本金口径 ' + principalRate + '%</span></div>' +
          '<div class="kpi-value num" style="color:var(--success)">' + formatMoney(repaidSum) + '</div>' +
          '<div class="kpi-sub"><span>待对账挂账：' + formatMoney(pendingRepaidSum) + '</span><span>总额口径：' + totalDebtRate + '%</span></div>' +
        '</div>' +
        '<div class="kpi-card">' +
          '<div class="kpi-label"><span>多源入库与清洗批次</span><span class="badge badge-info">' + batches.length + ' 个批次</span></div>' +
          '<div class="kpi-value num">' + totalIngestedRows.toLocaleString("zh-CN") + ' <span style="font-size:14px;font-weight:500">条记录</span></div>' +
          '<div class="kpi-sub"><span>自动修复前导零：' + totalZeroFixed + ' 处</span><span>单位换算与主键去重已开启</span></div>' +
        '</div>' +
        '<div class="kpi-card">' +
          '<div class="kpi-label"><span>待协同复核与风险事项</span><span class="badge ' + (openRiskCount > 0 ? 'badge-danger' : 'badge-success') + '">风险 ' + openRiskCount + ' 项</span></div>' +
          '<div class="kpi-value num" style="color:' + (pendingReconCount + pendingCompCount > 0 ? 'var(--warning)' : 'var(--text-main)') + '">' + (pendingReconCount + pendingCompCount + openRiskCount) + ' <span style="font-size:14px;font-weight:500">项待办</span></div>' +
          '<div class="kpi-sub"><span>待对账裁定 ' + pendingReconCount + ' 笔</span><span>待合规复核 ' + pendingCompCount + ' 条</span></div>' +
        '</div>' +
      '</div>';

      // 中部双栏：左侧各项目多口径回款对比图，右侧待办协同快速处理队列
      html += '<div class="grid-2">' +
        '<div class="card" style="margin-bottom:0">' +
          '<div class="card-header">' +
            '<div class="card-title-group">' +
              '<div class="card-title">各甲方专案回款率与待对账挂账对比</div>' +
              '<div class="card-subtitle">直观对比『委案本金口径』与『委案总金额(含息费)口径』下的实收表现</div>' +
            '</div>' +
            '<div class="chip-group">' +
              '<button class="filter-chip ' + (appState.overviewChartCaliber === "project_default" ? "active" : "") + '" onclick="setOverviewChartCaliber(\'project_default\')">按项目契约口径</button>' +
              '<button class="filter-chip ' + (appState.overviewChartCaliber === "principal" ? "active" : "") + '" onclick="setOverviewChartCaliber(\'principal\')">统一按本金口径</button>' +
              '<button class="filter-chip ' + (appState.overviewChartCaliber === "total" ? "active" : "") + '" onclick="setOverviewChartCaliber(\'total\')">统一按总额口径</button>' +
            '</div>' +
          '</div>' +
          '<div class="card-body">' + renderProjectComparisonChart() + '</div>' +
        '</div>' +
        '<div class="card" style="margin-bottom:0">' +
          '<div class="card-header">' +
            '<div class="card-title-group">' +
              '<div class="card-title">跨岗位待办协同与异常拦截队列</div>' +
              '<div class="card-subtitle">点击对应事项可直接跳转至处理视图或展开凭证抽屉</div>' +
            '</div>' +
          '</div>' +
          '<div class="card-body" style="padding:12px 18px">' + renderPendingQueueList() + '</div>' +
        '</div>' +
      '</div>';

      // 底部：在管案件准入、分案与回款明细总表
      const filteredCases = cases.filter(function(c) {
        if (appState.overviewCaseFilter === "ALL") return true;
        if (appState.overviewCaseFilter === "BLOCKED") return c.admission_status === "硬性阻断";
        if (appState.overviewCaseFilter === "PENDING_RECON") return Number(c.pending_reconcile_amount || 0) > 0;
        if (appState.overviewCaseFilter === "REPAID") return Number(c.repaid_amount || 0) > 0;
        return true;
      });

      html += '<div class="card">' +
        '<div class="card-header">' +
          '<div class="card-title-group">' +
            '<div class="card-title">在管案件准入、分案与实收核算总览表（共 ' + filteredCases.length + ' 户）</div>' +
            '<div class="card-subtitle">严格隔离『已对账实收回款』与『待对账回款』，点击任意案件可查看完整清洗与流转留痕</div>' +
          '</div>' +
          '<div class="chip-group">' +
            '<button class="filter-chip ' + (appState.overviewCaseFilter === "ALL" ? "active" : "") + '" onclick="setOverviewCaseFilter(\'ALL\')">全部案件 (' + cases.length + ')</button>' +
            '<button class="filter-chip ' + (appState.overviewCaseFilter === "REPAID" ? "active" : "") + '" onclick="setOverviewCaseFilter(\'REPAID\')">已有确认实收</button>' +
            '<button class="filter-chip ' + (appState.overviewCaseFilter === "PENDING_RECON" ? "active" : "") + '" onclick="setOverviewCaseFilter(\'PENDING_RECON\')">含待对账挂账</button>' +
            '<button class="filter-chip ' + (appState.overviewCaseFilter === "BLOCKED" ? "active" : "") + '" onclick="setOverviewCaseFilter(\'BLOCKED\')">准入硬性阻断 (' + blockedCaseCount + ')</button>' +
          '</div>' +
        '</div>' +
        '<div class="table-wrap">' +
          '<table class="data-table">' +
            '<thead>' +
              '<tr>' +
                '<th>案件编号 / 合同号</th>' +
                '<th>所属甲方专案</th>' +
                '<th>债务人 / 城市</th>' +
                '<th>账龄 / 逾期天数</th>' +
                '<th>委案本金</th>' +
                '<th>委案总金额(含息费)</th>' +
                '<th>已对账实收</th>' +
                '<th>待对账挂账</th>' +
                '<th>准入状态</th>' +
                '<th>承接坐席 / 催收状态</th>' +
                '<th>操作</th>' +
              '</tr>' +
            '</thead>' +
            '<tbody>';

      const pageSize = appState.pageSize;
      const start = (appState.overviewPage - 1) * pageSize;
      const pageCases = filteredCases.slice(start, start + pageSize);

      pageCases.forEach(function(c) {
        const admBadge = c.admission_status === "准入通过"
          ? "badge-success"
          : (c.admission_status === "硬性阻断" ? "badge-danger" : "badge-warning");
        html += '<tr>' +
          '<td class="num"><strong>' + escapeHtml(c.case_id) + '</strong><div class="cell-muted">' + escapeHtml(c.contract_no) + '</div></td>' +
          '<td>' + escapeHtml(c.project_name) + '</td>' +
          '<td><strong>' + escapeHtml(c.debtor_name) + '</strong><div class="cell-muted">' + escapeHtml(c.city) + ' · ' + escapeHtml(c.phone_masked) + '</div></td>' +
          '<td class="num"><span class="badge badge-neutral">' + escapeHtml(c.overdue_stage) + '</span> ' + c.overdue_days + ' 天</td>' +
          '<td class="num">' + formatMoney(c.principal_amount) + '</td>' +
          '<td class="num">' + formatMoney(c.total_debt_amount) + '</td>' +
          '<td class="num" style="color:var(--success);font-weight:600">' + formatMoney(c.repaid_amount) + '</td>' +
          '<td class="num" style="color:' + (c.pending_reconcile_amount > 0 ? 'var(--warning);font-weight:600' : 'var(--text-muted)') + '">' + formatMoney(c.pending_reconcile_amount) + '</td>' +
          '<td><span class="badge ' + admBadge + '">' + escapeHtml(c.admission_status) + '</span></td>' +
          '<td><strong>' + escapeHtml(c.assigned_collector) + '</strong><div class="cell-muted">' + escapeHtml(c.collection_status) + '</div></td>' +
          '<td><button class="btn btn-xs" onclick="openCaseDetailDrawer(\'' + escapeHtml(c.case_id) + '\')">详情穿透</button></td>' +
        '</tr>';
      });

      html += '</tbody></table></div>' + renderPaginationBar(filteredCases.length, appState.overviewPage, pageSize, "setOverviewPage") + '</div>';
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
        return '<div style="padding:28px 12px;text-align:center;color:var(--success);font-weight:600">🎉 当前筛选范围内的跨岗位待办事项已全部处理完毕！</div>';
      }

      let html = "";
      items.slice(0, 6).forEach(function(it) {
        html += '<div style="display:flex;align-items:center;justify-content:space-between;gap:10px;padding:9px 0;border-bottom:1px solid var(--border)">' +
          '<div style="display:flex;align-items:center;gap:8px;min-width:0">' +
            '<span class="badge ' + it.badge + '">' + it.tag + '</span>' +
            '<span style="font-size:12.8px;color:var(--text-main);overflow:hidden;text-overflow:ellipsis;white-space:nowrap">' + escapeHtml(it.title) + '</span>' +
          '</div>' +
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
        '<div class="card"><div class="card-header"><div class="card-title">准入校验与分案策略留痕</div></div><div class="card-body">' +
          '<p style="margin-bottom:8px"><strong>当前准入状态：</strong><span class="badge ' + (c.admission_status === "准入通过" ? "badge-success" : "badge-danger") + '">' + escapeHtml(c.admission_status) + '</span></p>' +
          '<p style="margin-bottom:8px"><strong>准入判定依据：</strong>' + escapeHtml(c.admission_reason) + '</p>' +
          '<p style="margin-bottom:8px"><strong>当前承接坐席：</strong>' + escapeHtml(c.assigned_collector) + '（' + escapeHtml(c.assigned_group) + '）</p>' +
          '<p style="margin-bottom:8px"><strong>项目主键规则：</strong>' + escapeHtml(proj.primary_key_rule || "标准合同号主键") + '</p>' +
          '<p><strong>项目考核口径：</strong>' + escapeHtml(proj.caliber_formula || "") + '</p>' +
        '</div></div>';

      const footerHtml =
        '<button class="btn" onclick="toggleCaseAdmissionStatus(\'' + escapeHtml(c.case_id) + '\')">' +
          (c.admission_status === "硬性阻断" ? "解除阻断并恢复准入" : "设为硬性阻断(暂停催收)") +
        '</button>' +
        '<button class="btn btn-primary" onclick="closeDrawer()">完成查阅</button>';

      openDrawer("案件全链路数据穿透 · " + c.case_id, bodyHtml, footerHtml);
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

      const filtered = batches.filter(function(b) {
        if (appState.ingestionChannelFilter === "ALL") return true;
        return b.source_channel === appState.ingestionChannelFilter;
      });

      let html = '<div class="filter-row">' +
        '<div class="chip-group">';
      channels.forEach(function(ch) {
        const label = ch === "ALL" ? "全部资料来源 (" + batches.length + ")" : ch;
        html += '<button class="filter-chip ' + (appState.ingestionChannelFilter === ch ? "active" : "") + '" onclick="setIngestionChannelFilter(\'' + ch + '\')">' + escapeHtml(label) + '</button>';
      });
      html += '</div>' +
        '<button class="btn btn-primary" onclick="openNewBatchModal()">+ 登记多源资料入库批次</button>' +
      '</div>';

      html += '<div class="card">' +
        '<div class="card-header">' +
          '<div class="card-title-group">' +
            '<div class="card-title">多源资料入库批次与字段标准化清洗台账</div>' +
            '<div class="card-subtitle">自动执行同名异义字段拦截（如业务员填报回款隔离至待对账池）、万元/元单位换算、案件号前导零保护与复合主键去重</div>' +
          '</div>' +
        '</div>' +
        '<div class="table-wrap">' +
          '<table class="data-table">' +
            '<thead>' +
              '<tr>' +
                '<th>批次编号 / 上传时间</th>' +
                '<th>所属甲方专案</th>' +
                '<th>来源渠道 / 原始文件名</th>' +
                '<th>总行数 / 有效行</th>' +
                '<th>去重 / 冲突 / 缺失</th>' +
                '<th>前导零修复 / 单位换算</th>' +
                '<th>映射规则版本</th>' +
                '<th>批次状态</th>' +
                '<th>操作</th>' +
              '</tr>' +
            '</thead>' +
            '<tbody>';

      filtered.forEach(function(b) {
        const stBadge = b.status === "已入库生效"
          ? "badge-success"
          : (b.status === "异常退回补件" ? "badge-danger" : "badge-warning");
        html += '<tr>' +
          '<td class="num"><strong>' + escapeHtml(b.batch_id) + '</strong><div class="cell-muted">' + escapeHtml(b.upload_time) + ' · ' + escapeHtml(b.uploader) + '</div></td>' +
          '<td>' + escapeHtml(b.project_name) + '</td>' +
          '<td><span class="badge badge-neutral">' + escapeHtml(b.source_channel) + '</span><div style="margin-top:4px;font-weight:500">' + escapeHtml(b.file_name) + '</div></td>' +
          '<td class="num"><strong>' + b.total_rows + '</strong> / ' + b.valid_rows + '</td>' +
          '<td class="num">去重 ' + b.duplicate_rows + ' · 冲突 <strong style="color:' + (b.conflict_rows > 0 ? 'var(--danger)' : 'inherit') + '">' + b.conflict_rows + '</strong> · 缺失 ' + b.missing_rows + '</td>' +
          '<td class="num">前导零 ' + b.leading_zero_fixed + ' 处 · 单位换算 ' + b.unit_converted_rows + ' 行</td>' +
          '<td class="num"><span class="badge badge-indigo">' + escapeHtml(b.mapping_version) + '</span></td>' +
          '<td><span class="badge ' + stBadge + '">' + escapeHtml(b.status) + '</span></td>' +
          '<td>' +
            '<div style="display:flex;gap:6px">' +
              '<button class="btn btn-xs" onclick="openBatchMappingDrawer(\'' + escapeHtml(b.batch_id) + '\')">字段映射与冲突审阅</button>' +
              (b.status !== "已入库生效"
                ? '<button class="btn btn-xs btn-primary" onclick="approveBatchIngestion(\'' + escapeHtml(b.batch_id) + '\')">确认入库</button>'
                : '') +
            '</div>' +
          '</td>' +
        '</tr>';
      });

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
          '<td>' + escapeHtml(m.transform_rule) + '</td>' +
          '<td><span class="badge ' + (m.status === "已对齐" ? "badge-success" : "badge-warning") + '">' + escapeHtml(m.status) + '</span></td>' +
        '</tr>';
      });

      let anomalyRows = "";
      if (!b.anomalies || b.anomalies.length === 0) {
        anomalyRows = '<div class="cell-muted">当前批次未检测到跨渠道字段冲突或关键要素缺失。</div>';
      } else {
        anomalyRows = '<table class="data-table"><thead><tr><th>定位行</th><th>债务人</th><th>异常类型</th><th>原始冲突值</th><th>人工纠偏确认值</th><th>状态</th></tr></thead><tbody>';
        b.anomalies.forEach(function(a, idx) {
          const curFix = a.resolved_value || a.suggested_fix;
          anomalyRows += '<tr>' +
            '<td class="num">' + escapeHtml(a.row_ref) + '</td>' +
            '<td><strong>' + escapeHtml(a.debtor_name) + '</strong></td>' +
            '<td><span class="badge badge-warning">' + escapeHtml(a.issue_type) + '</span></td>' +
            '<td style="max-width:200px">' + escapeHtml(a.raw_value) + '</td>' +
            '<td><input type="text" class="text-input" style="min-width:190px;padding:4px 8px;font-size:12px" id="anomalyFix_' + idx + '" value="' + escapeHtml(curFix) + '" /></td>' +
            '<td><span class="badge ' + (a.resolution_status === "已确认修正" ? "badge-success" : "badge-warning") + '">' + escapeHtml(a.resolution_status) + '</span></td>' +
          '</tr>';
        });
        anomalyRows += '</tbody></table>';
      }

      const rawExcerptHtml = b.raw_source_excerpt
        ? '<div class="source-compare-box">' +
            '<div class="source-raw-panel"><strong>📄 原始文本 / 邮件 / 企微截图抽取原件：</strong><div style="margin-top:6px">' + escapeHtml(b.raw_source_excerpt) + '</div></div>' +
            '<div class="source-raw-panel" style="background:#FFFFFF"><strong>🔧 清洗引擎自动识别结果：</strong><div style="margin-top:6px">' + escapeHtml(b.quality_note) + '</div><div class="cell-muted" style="margin-top:6px">映射规则：' + escapeHtml(b.mapping_version) + '</div></div>' +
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
        '<div class="card"><div class="card-header"><div class="card-title">同名异义 / 异名同义字段映射转换规则表</div></div>' +
        '<div class="table-wrap"><table class="data-table"><thead><tr><th>原始表字段</th><th>中心标准字段</th><th>样本转换前后对比</th><th>清洗转换规则</th><th>状态</th></tr></thead><tbody>' +
        mappingRows + '</tbody></table></div></div>' +
        '<div class="card"><div class="card-header"><div class="card-title">异常与冲突记录对照纠偏明细</div></div><div class="card-body">' +
        anomalyRows + '</div></div>';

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
        '<button class="subtab-btn ' + (subTab === "sandbox" ? "active" : "") + '" onclick="setAssignmentSubTab(\'sandbox\')">⚖️ 案件准入校验与智能分案沙箱</button>' +
        '<button class="subtab-btn ' + (subTab === "compliance" ? "active" : "") + '" onclick="setAssignmentSubTab(\'compliance\')">🛡️ 外呼录音转写与企微文本合规复核</button>' +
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

      // 顶部 A/B 分案策略与坐席负载上限沙箱控制条
      let html = '<div class="sandbox-bar">' +
        '<div>' +
          '<div style="font-weight:700;font-size:14px;color:var(--primary)">智能分案策略模拟沙箱（支持 A/B 方案切换与坐席负载上限微调）</div>' +
          '<div style="font-size:12px;color:var(--text-secondary);margin-top:2px">' +
            '硬性阻断案件（涉诉冻结、企微临时停催）已自动从分案池剔除；仅针对『准入通过』案件按坐席技能标签与剩余容量智能匹配。' +
          '</div>' +
        '</div>' +
        '<div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap">' +
          '<div class="control-group">' +
            '<span class="control-label">分案策略方案：</span>' +
            '<select class="select-input" onchange="switchAssignmentScheme(this.value)">' +
              '<option value="A" ' + (appState.activeScheme === "A" ? "selected" : "") + '>方案 A：组内负载均衡优先（推荐）</option>' +
              '<option value="B" ' + (appState.activeScheme === "B" ? "selected" : "") + '>方案 B：同账龄历史回款率优先</option>' +
            '</select>' +
          '</div>' +
          '<div class="control-group">' +
            '<span class="control-label">单坐席日均上限调节：</span>' +
            '<button class="btn btn-xs" onclick="adjustCollectorCap(-5)">-5 户</button>' +
            '<span class="badge badge-indigo num">' + (appState.customCapDelta >= 0 ? "+" + appState.customCapDelta : appState.customCapDelta) + ' 户</span>' +
            '<button class="btn btn-xs" onclick="adjustCollectorCap(5)">+5 户</button>' +
          '</div>' +
          '<button class="btn btn-primary" onclick="applyAssignmentSchemeToCases()">✓ 确认下发当前分案结果</button>' +
        '</div>' +
      '</div>';

      // 8 名坐席负载卡片网格（基于当前有效案件池实时统计，支持超限溢出警告）
      const validPool = cases.filter(function(c) { return c.admission_status === "准入通过"; });
      html += '<div class="collector-grid">';
      collectors.forEach(function(col) {
        const effectiveCap = Math.max(15, col.max_cap + appState.customCapDelta);
        const simCases = validPool.filter(function(c) {
          const target = appState.activeScheme === "A" ? c.scheme_a_collector : c.scheme_b_collector;
          return target === col.name;
        }).length;
        const activeCases = col.current_cases || 0;
        const pct = Math.min(100, Math.round((simCases / effectiveCap) * 100));
        const overloaded = simCases > effectiveCap;
        const barColor = overloaded ? "var(--danger)" : (pct > 85 ? "var(--warning)" : "var(--primary)");

        html += '<div class="collector-card">' +
          '<div style="display:flex;justify-content:space-between;align-items:center">' +
            '<strong>' + escapeHtml(col.name) + '</strong>' +
            '<span class="badge ' + (overloaded ? 'badge-danger' : 'badge-neutral') + '">' + (overloaded ? '超上限预警' : escapeHtml(col.specialty_stage) + ' 专长') + '</span>' +
          '</div>' +
          '<div class="cell-muted" style="margin-top:2px">' + escapeHtml(col.group_name) + ' · 当前在手 ' + activeCases + ' 户</div>' +
          '<div class="progress-bar-bg"><div class="progress-bar-fill" style="width:' + pct + '%;background:' + barColor + '"></div></div>' +
          '<div style="display:flex;justify-content:space-between;font-size:12px" class="num">' +
            '<span>方案' + appState.activeScheme + '预演：<strong>' + simCases + '</strong> / ' + effectiveCap + ' 户</span>' +
            '<span>合规分 ' + col.compliance_score + '</span>' +
          '</div>' +
        '</div>';
      });
      html += '</div>';

      // 案件准入校验与分案预览表
      const filteredCases = cases.filter(function(c) {
        if (appState.assignmentAdmissionFilter === "ALL") return true;
        return c.admission_status === appState.assignmentAdmissionFilter;
      });

      html += '<div class="card">' +
        '<div class="card-header">' +
          '<div class="card-title-group">' +
            '<div class="card-title">案件准入校验与 A/B 方案分案对照表（共 ' + filteredCases.length + ' 户）</div>' +
            '<div class="card-subtitle">支持人工覆写准入状态或单独调整承接坐席，下发时自动校验坐席负荷上限</div>' +
          '</div>' +
          '<div class="chip-group">' +
            '<button class="filter-chip ' + (appState.assignmentAdmissionFilter === "ALL" ? "active" : "") + '" onclick="setAssignmentAdmissionFilter(\'ALL\')">全部 (' + cases.length + ')</button>' +
            '<button class="filter-chip ' + (appState.assignmentAdmissionFilter === "准入通过" ? "active" : "") + '" onclick="setAssignmentAdmissionFilter(\'准入通过\')">准入通过</button>' +
            '<button class="filter-chip ' + (appState.assignmentAdmissionFilter === "硬性阻断" ? "active" : "") + '" onclick="setAssignmentAdmissionFilter(\'硬性阻断\')">硬性阻断</button>' +
            '<button class="filter-chip ' + (appState.assignmentAdmissionFilter === "待人工确认" ? "active" : "") + '" onclick="setAssignmentAdmissionFilter(\'待人工确认\')">待人工确认</button>' +
          '</div>' +
        '</div>' +
        '<div class="table-wrap">' +
          '<table class="data-table">' +
            '<thead>' +
              '<tr>' +
                '<th>案件编号</th>' +
                '<th>所属专案</th>' +
                '<th>债务人 / 城市</th>' +
                '<th>账龄 / 委案本金</th>' +
                '<th>准入校验状态</th>' +
                '<th>准入判定原因</th>' +
                '<th>方案A建议坐席</th>' +
                '<th>方案B建议坐席</th>' +
                '<th>当前生效坐席</th>' +
                '<th>人工干预</th>' +
              '</tr>' +
            '</thead>' +
            '<tbody>';

      const pageSize = appState.pageSize;
      const start = (appState.assignmentPage - 1) * pageSize;
      const pageRows = filteredCases.slice(start, start + pageSize);

      pageRows.forEach(function(c) {
        const badgeCls = c.admission_status === "准入通过"
          ? "badge-success"
          : (c.admission_status === "硬性阻断" ? "badge-danger" : "badge-warning");
        html += '<tr>' +
          '<td class="num"><strong>' + escapeHtml(c.case_id) + '</strong></td>' +
          '<td>' + escapeHtml(c.project_name) + '</td>' +
          '<td>' + escapeHtml(c.debtor_name) + '（' + escapeHtml(c.city) + '）</td>' +
          '<td class="num"><span class="badge badge-neutral">' + escapeHtml(c.overdue_stage) + '</span> ' + formatMoney(c.principal_amount) + '</td>' +
          '<td><span class="badge ' + badgeCls + '">' + escapeHtml(c.admission_status) + '</span></td>' +
          '<td style="max-width:260px">' + escapeHtml(c.admission_reason) + '</td>' +
          '<td>' + escapeHtml(c.scheme_a_collector) + '</td>' +
          '<td>' + escapeHtml(c.scheme_b_collector) + '</td>' +
          '<td><strong style="color:var(--primary)">' + escapeHtml(c.assigned_collector) + '</strong></td>' +
          '<td><button class="btn btn-xs" onclick="openCaseDetailDrawer(\'' + escapeHtml(c.case_id) + '\')">调整准入/坐席</button></td>' +
        '</tr>';
      });

      html += '</tbody></table></div>' + renderPaginationBar(filteredCases.length, appState.assignmentPage, pageSize, "setAssignmentPage") + '</div>';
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

      let html = '<div class="filter-row">' +
        '<div class="chip-group">' +
          '<button class="filter-chip ' + (appState.complianceStatusFilter === "ALL" ? "active" : "") + '" onclick="setComplianceStatusFilter(\'ALL\')">全部质检记录 (' + reviews.length + ')</button>' +
          '<button class="filter-chip ' + (appState.complianceStatusFilter === "待人工复核" ? "active" : "") + '" onclick="setComplianceStatusFilter(\'待人工复核\')">待人工复核 (' + pendingCnt + ')</button>' +
          '<button class="filter-chip ' + (appState.complianceStatusFilter === "确认违规" ? "active" : "") + '" onclick="setComplianceStatusFilter(\'确认违规\')">确认违规 (' + violationCnt + ')</button>' +
          '<button class="filter-chip ' + (appState.complianceStatusFilter === "判定误报" ? "active" : "") + '" onclick="setComplianceStatusFilter(\'判定误报\')">误报剔除 (' + fpCnt + ')</button>' +
          '<button class="filter-chip ' + (appState.complianceStatusFilter === "待补充上下文" ? "active" : "") + '" onclick="setComplianceStatusFilter(\'待补充上下文\')">待补充上下文 (' + needCtxCnt + ')</button>' +
        '</div>' +
      '</div>';

      html += '<div class="card">' +
        '<div class="card-header">' +
          '<div class="card-title-group">' +
            '<div class="card-title">外呼录音转写与工作微信文本合规复核工作台</div>' +
            '<div class="card-subtitle">上下文不足时支持『退回补充上下文』暂不裁定；确认违规后自动生成风险闭环单并扣减坐席合规分</div>' +
          '</div>' +
        '</div>' +
        '<div class="table-wrap">' +
          '<table class="data-table">' +
            '<thead>' +
              '<tr>' +
                '<th>质检单号 / 时间</th>' +
                '<th>关联案件 / 专案</th>' +
                '<th>坐席 / 渠道</th>' +
                '<th>风险等级</th>' +
                '<th>触发合规条款</th>' +
                '<th>转写文本与高亮疑点片段</th>' +
                '<th>复核状态</th>' +
                '<th>人工复核操作</th>' +
              '</tr>' +
            '</thead>' +
            '<tbody>';

      filtered.forEach(function(r) {
        const riskBadge = r.risk_level === "高危" ? "badge-danger" : (r.risk_level === "中危" ? "badge-warning" : "badge-info");
        const stBadge = r.review_status === "待人工复核"
          ? "badge-warning"
          : (r.review_status === "确认违规" ? "badge-danger" : (r.review_status === "待补充上下文" ? "badge-info" : "badge-success"));

        const snippetHtml = escapeHtml(r.transcript_snippet).replace(
          escapeHtml(r.highlighted_phrase),
          '<span class="highlight-risk">' + escapeHtml(r.highlighted_phrase) + '</span>'
        );

        const canReview = hasPermission("compliance_review") && (r.review_status === "待人工复核" || r.review_status === "待补充上下文");

        html += '<tr>' +
          '<td class="num"><strong>' + escapeHtml(r.review_id) + '</strong><div class="cell-muted">' + escapeHtml(r.call_time) + '</div></td>' +
          '<td><strong>' + escapeHtml(r.case_id) + '</strong><div class="cell-muted">' + escapeHtml(r.project_name) + '</div></td>' +
          '<td><strong>' + escapeHtml(r.collector_name) + '</strong><div class="cell-muted">' + escapeHtml(r.channel) + '</div></td>' +
          '<td><span class="badge ' + riskBadge + '">' + escapeHtml(r.risk_level) + '</span></td>' +
          '<td style="max-width:190px"><strong>' + escapeHtml(r.rule_clause) + '</strong></td>' +
          '<td style="max-width:340px">' + snippetHtml + '</td>' +
          '<td><span class="badge ' + stBadge + '">' + escapeHtml(r.review_status) + '</span><div class="cell-muted">' + escapeHtml(r.reviewer) + '</div></td>' +
          '<td>' +
            '<div style="display:flex;gap:6px;flex-wrap:wrap">' +
              '<button class="btn btn-xs" onclick="openComplianceDrawer(\'' + escapeHtml(r.review_id) + '\')">审阅详情</button>' +
              (canReview
                ? '<button class="btn btn-xs btn-danger-outline" onclick="decideCompliance(\'' + escapeHtml(r.review_id) + '\', \'确认违规\')">确认违规</button>' +
                  '<button class="btn btn-xs" onclick="decideCompliance(\'' + escapeHtml(r.review_id) + '\', \'判定误报\')">误报</button>' +
                  '<button class="btn btn-xs" onclick="decideCompliance(\'' + escapeHtml(r.review_id) + '\', \'待补充上下文\')">退回补充</button>'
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
        '<div class="card"><div class="card-header"><div class="card-title">转写原文与命中规则上下文</div></div><div class="card-body">' +
          '<p style="margin-bottom:10px"><strong>触发条款：</strong>' + escapeHtml(r.rule_clause) + '</p>' +
          '<div style="background:var(--surface-subtle);padding:12px;border-radius:6px;border:1px solid var(--border);margin-bottom:10px">' + snippetHtml + '</div>' +
          '<p style="margin-bottom:8px"><strong>AI 初筛依据：</strong>' + escapeHtml(r.ai_reason) + '</p>' +
          '<p><strong>人工复核备注：</strong>' + escapeHtml(r.review_note) + '</p>' +
        '</div></div>';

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
        '<button class="subtab-btn ' + (subTab === "ledger" ? "active" : "") + '" onclick="setReconcileSubTab(\'ledger\')">🧾 甲方回款单 vs 内部催收登记双向对账</button>' +
        '<button class="subtab-btn ' + (subTab === "risk" ? "active" : "") + '" onclick="setReconcileSubTab(\'risk\')">🚨 风险监测与闭环跟进清单</button>' +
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

      let html = '<div class="sandbox-bar" style="background:#F8FAFC;border-color:var(--border)">' +
        '<div style="display:flex;gap:28px;flex-wrap:wrap">' +
          '<div><div class="cell-muted">甲方回款单入账总额</div><div class="num" style="font-size:18px;font-weight:700;color:var(--success)">' + formatMoney(clientSum) + '</div></div>' +
          '<div><div class="cell-muted">内部催收台账登记总额</div><div class="num" style="font-size:18px;font-weight:700">' + formatMoney(internalSum) + '</div></div>' +
          '<div><div class="cell-muted">双向净差额（甲方 - 内部）</div><div class="num" style="font-size:18px;font-weight:700;color:' + (clientSum - internalSum !== 0 ? 'var(--danger)' : 'var(--success)') + '">' + formatMoney(clientSum - internalSum) + '</div></div>' +
          '<div><div class="cell-muted">待裁定差异笔数</div><div class="num" style="font-size:18px;font-weight:700;color:var(--warning)">' + unresolvedCount + ' 笔</div></div>' +
        '</div>' +
      '</div>';

      html += '<div class="filter-row"><div class="chip-group">';
      categories.forEach(function(cat) {
        const label = cat === "ALL" ? "全部对账记录 (" + recons.length + ")" : cat;
        html += '<button class="filter-chip ' + (appState.reconcileCategoryFilter === cat ? "active" : "") + '" onclick="setReconcileCategoryFilter(\'' + cat + '\')">' + escapeHtml(label) + '</button>';
      });
      html += '</div></div>';

      html += '<div class="card">' +
        '<div class="card-header">' +
          '<div class="card-title-group">' +
            '<div class="card-title">财务与运营双向对账核算工作台</div>' +
            '<div class="card-subtitle">支持按甲方银行流水一键冲销重复报单、确认 T+1 跨期入账、修正退票差额，并实时解锁下游终版报表</div>' +
          '</div>' +
        '</div>' +
        '<div class="table-wrap">' +
          '<table class="data-table">' +
            '<thead>' +
              '<tr>' +
                '<th>对账单号 / 案件</th>' +
                '<th>所属专案 / 债务人</th>' +
                '<th>甲方回款流水 (金额 / 时间)</th>' +
                '<th>内部催收登记 (金额 / 坐席)</th>' +
                '<th>差异金额</th>' +
                '<th>差异归因分类</th>' +
                '<th>核算影响范围</th>' +
                '<th>当前状态</th>' +
                '<th>操作</th>' +
              '</tr>' +
            '</thead>' +
            '<tbody>';

      filtered.forEach(function(r) {
        const stBadge = r.status === "待人工裁定" ? "badge-warning" : "badge-success";
        html += '<tr>' +
          '<td class="num"><strong>' + escapeHtml(r.recon_id) + '</strong><div class="cell-muted">' + escapeHtml(r.case_id) + '</div></td>' +
          '<td>' + escapeHtml(r.project_name) + '<div class="cell-muted">债务人：' + escapeHtml(r.debtor_name) + '</div></td>' +
          '<td class="num"><strong style="color:var(--success)">' + formatMoney(r.client_amount) + '</strong><div class="cell-muted">' + escapeHtml(r.client_pay_time) + '</div></td>' +
          '<td class="num"><strong>' + formatMoney(r.internal_amount) + '</strong><div class="cell-muted">坐席：' + escapeHtml(r.collector_name) + '</div></td>' +
          '<td class="num" style="color:' + (r.diff_amount !== 0 ? 'var(--danger);font-weight:700' : 'var(--text-muted)') + '">' + formatMoney(r.diff_amount) + '</td>' +
          '<td><span class="badge badge-indigo">' + escapeHtml(r.category) + '</span></td>' +
          '<td style="max-width:250px">' + escapeHtml(r.impact_scope) + '</td>' +
          '<td><span class="badge ' + stBadge + '">' + escapeHtml(r.status) + '</span></td>' +
          '<td>' +
            '<div style="display:flex;gap:6px">' +
              '<button class="btn btn-xs" onclick="openReconcileDrawer(\'' + escapeHtml(r.recon_id) + '\')">凭证比对</button>' +
              (r.status === "待人工裁定"
                ? '<button class="btn btn-xs btn-primary" onclick="resolveReconciliation(\'' + escapeHtml(r.recon_id) + '\')">按甲方流水裁定重算</button>'
                : '') +
            '</div>' +
          '</td>' +
        '</tr>';
      });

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
        '<div class="card"><div class="card-header"><div class="card-title">双向差异原因与影响分析</div></div><div class="card-body">' +
          '<p style="margin-bottom:8px"><strong>差异归因分类：</strong><span class="badge badge-indigo">' + escapeHtml(r.category) + '</span></p>' +
          '<p style="margin-bottom:8px"><strong>核查留痕说明：</strong>' + escapeHtml(r.evidence_note) + '</p>' +
          '<p><strong>对下游报表与提成影响：</strong>' + escapeHtml(r.impact_scope) + '</p>' +
        '</div></div>';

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

      let html = '<div class="filter-row"><div class="chip-group">' +
        '<button class="filter-chip ' + (appState.riskStatusFilter === "ALL" ? "active" : "") + '" onclick="setRiskStatusFilter(\'ALL\')">全部风险项 (' + risks.length + ')</button>' +
        '<button class="filter-chip ' + (appState.riskStatusFilter === "待处理" ? "active" : "") + '" onclick="setRiskStatusFilter(\'待处理\')">待处理</button>' +
        '<button class="filter-chip ' + (appState.riskStatusFilter === "核查跟进中" ? "active" : "") + '" onclick="setRiskStatusFilter(\'核查跟进中\')">核查跟进中</button>' +
        '<button class="filter-chip ' + (appState.riskStatusFilter === "已闭环归档" ? "active" : "") + '" onclick="setRiskStatusFilter(\'已闭环归档\')">已闭环归档</button>' +
      '</div></div>';

      html += '<div class="card">' +
        '<div class="card-header">' +
          '<div class="card-title-group">' +
            '<div class="card-title">跨环节风险监测与闭环跟进台账</div>' +
            '<div class="card-subtitle">汇总多源清洗冲突、外呼合规高危触发与财务对账异常，落实责任人与整改留痕</div>' +
          '</div>' +
        '</div>' +
        '<div class="table-wrap">' +
          '<table class="data-table">' +
            '<thead>' +
              '<tr>' +
                '<th>风险单号 / 触发时间</th>' +
                '<th>所属专案 / 来源环节</th>' +
                '<th>风险等级</th>' +
                '<th>风险事项标题与触发依据</th>' +
                '<th>关联单据</th>' +
                '<th>责任人 / 截止时间</th>' +
                '<th>跟进处置留痕</th>' +
                '<th>状态</th>' +
                '<th>操作</th>' +
              '</tr>' +
            '</thead>' +
            '<tbody>';

      filtered.forEach(function(rk) {
        const lvlBadge = rk.risk_level === "高风险" ? "badge-danger" : "badge-warning";
        const stBadge = rk.status === "已闭环归档" ? "badge-success" : (rk.status === "待处理" ? "badge-danger" : "badge-warning");
        html += '<tr>' +
          '<td class="num"><strong>' + escapeHtml(rk.risk_id) + '</strong><div class="cell-muted">' + escapeHtml(rk.created_at) + '</div></td>' +
          '<td>' + escapeHtml(rk.project_name) + '<div class="cell-muted">' + escapeHtml(rk.source_module) + '</div></td>' +
          '<td><span class="badge ' + lvlBadge + '">' + escapeHtml(rk.risk_level) + '</span></td>' +
          '<td style="max-width:260px"><strong>' + escapeHtml(rk.risk_title) + '</strong><div class="cell-muted">' + escapeHtml(rk.trigger_basis) + '</div></td>' +
          '<td class="num">' + escapeHtml(rk.related_ref) + '</td>' +
          '<td><strong>' + escapeHtml(rk.assignee) + '</strong><div class="cell-muted">截止：' + escapeHtml(rk.deadline) + '</div></td>' +
          '<td style="max-width:240px">' + escapeHtml(rk.action_log) + '</td>' +
          '<td><span class="badge ' + stBadge + '">' + escapeHtml(rk.status) + '</span></td>' +
          '<td>' +
            (rk.status !== "已闭环归档"
              ? '<button class="btn btn-xs btn-primary" onclick="closeRiskItem(\'' + escapeHtml(rk.risk_id) + '\')">完成整改闭环</button>'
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

      let html = '<div class="sandbox-bar">' +
        '<div>' +
          '<div style="font-weight:700;font-size:14px;color:var(--primary)">多口径报表引擎（过程参考阶段 vs 对账后终版隔离 · 支持本金/总额双口径实时重算）</div>' +
          '<div style="font-size:12px;color:var(--text-secondary);margin-top:2px">' +
            '未完成财务对账核销的报表自动标记为『过程参考阶段(对账前)』，严禁直接作为甲方结算终版对外签发。' +
          '</div>' +
        '</div>' +
        '<div class="control-group">' +
          '<span class="control-label">报表回款率核算口径切换：</span>' +
          '<select class="select-input" onchange="setReportCaliberOverride(this.value)">' +
            '<option value="project_default" ' + (appState.reportCaliberOverride === "project_default" ? "selected" : "") + '>按各项目契约默认口径展示</option>' +
            '<option value="principal_ratio" ' + (appState.reportCaliberOverride === "principal_ratio" ? "selected" : "") + '>统一折算为：实收回款 / 委案本金</option>' +
            '<option value="total_amount_ratio" ' + (appState.reportCaliberOverride === "total_amount_ratio" ? "selected" : "") + '>统一折算为：实收回款 / 委案总金额(含息费)</option>' +
          '</select>' +
        '</div>' +
      '</div>';

      html += '<div class="filter-row"><div class="chip-group">' +
        '<button class="filter-chip ' + (appState.reportStageFilter === "ALL" ? "active" : "") + '" onclick="setReportStageFilter(\'ALL\')">全部报表 (' + reports.length + ')</button>' +
        '<button class="filter-chip ' + (appState.reportStageFilter === "过程参考阶段(对账前)" ? "active" : "") + '" onclick="setReportStageFilter(\'过程参考阶段(对账前)\')">过程参考阶段(对账前)</button>' +
        '<button class="filter-chip ' + (appState.reportStageFilter === "已核算终版(对账后)" ? "active" : "") + '" onclick="setReportStageFilter(\'已核算终版(对账后)\')">已核算终版(对账后)</button>' +
      '</div></div>';

      html += '<div class="card">' +
        '<div class="card-header">' +
          '<div class="card-title-group">' +
            '<div class="card-title">日报 / 周报 / 月报 / 资方对账单 / 坐席业绩表 / 合规留痕表</div>' +
            '<div class="card-subtitle">所有报表绑定计算公式说明，支持一键穿透查看分子分母构成与签发状态</div>' +
          '</div>' +
        '</div>' +
        '<div class="table-wrap">' +
          '<table class="data-table">' +
            '<thead>' +
              '<tr>' +
                '<th>报表编号 / 名称</th>' +
                '<th>类型 / 周期</th>' +
                '<th>核算阶段标识</th>' +
                '<th>当前生效口径</th>' +
                '<th>委案本金 / 委案总额</th>' +
                '<th>已对账实收 / 待对账</th>' +
                '<th>核算回款率</th>' +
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
        const caliberLabel = useCaliber === "total_amount_ratio" ? "实收回款 / 委案总额(含息费)" : "实收回款 / 委案本金";

        const stageBadge = rp.stage_status.indexOf("终版") !== -1 ? "badge-success" : "badge-warning";
        const pubBadge = rp.publish_status === "已授权发布"
          ? "badge-success"
          : (rp.publish_status.indexOf("阻断") !== -1 ? "badge-danger" : "badge-info");

        html += '<tr>' +
          '<td><strong>' + escapeHtml(rp.report_name) + '</strong><div class="cell-muted num">' + escapeHtml(rp.report_id) + ' · ' + escapeHtml(rp.project_name) + '</div></td>' +
          '<td class="num"><span class="badge badge-neutral">' + escapeHtml(rp.report_type) + '</span><div class="cell-muted">' + escapeHtml(rp.period) + '</div></td>' +
          '<td><span class="badge ' + stageBadge + '">' + escapeHtml(rp.stage_status) + '</span></td>' +
          '<td><span class="badge badge-indigo">' + escapeHtml(caliberLabel) + '</span></td>' +
          '<td class="num">本金 ' + formatWan(rp.principal_sum) + '<div class="cell-muted">总额 ' + formatWan(rp.total_debt_sum) + '</div></td>' +
          '<td class="num"><strong style="color:var(--success)">' + formatWan(rp.confirmed_repaid_sum) + '</strong><div class="cell-muted">待对账 ' + formatWan(rp.pending_repaid_sum) + '</div></td>' +
          '<td class="num"><strong style="font-size:15px;color:var(--primary)">' + rateVal + '</strong></td>' +
          '<td><span class="badge ' + pubBadge + '">' + escapeHtml(rp.publish_status) + '</span><div class="cell-muted">' + escapeHtml(rp.publisher) + '</div></td>' +
          '<td>' +
            '<div style="display:flex;gap:6px">' +
              '<button class="btn btn-xs" onclick="openReportDrawer(\'' + escapeHtml(rp.report_id) + '\')">公式与明细</button>' +
              (rp.publish_status !== "已授权发布"
                ? '<button class="btn btn-xs btn-primary" onclick="publishReport(\'' + escapeHtml(rp.report_id) + '\')">授权签发</button>'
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
        '<div class="card"><div class="card-header"><div class="card-title">口径公式说明与签发校验</div></div><div class="card-body">' +
          '<p style="margin-bottom:8px"><strong>口径解释：</strong>' + escapeHtml(rp.formula_desc) + '</p>' +
          '<p style="margin-bottom:8px"><strong>当前发布状态：</strong>' + escapeHtml(rp.publish_status) + '</p>' +
          '<p><strong>签发责任人：</strong>' + escapeHtml(rp.publisher) + '（' + escapeHtml(rp.published_at) + '）</p>' +
        '</div></div>';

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
        '<button class="subtab-btn ' + (subTab === "history" ? "active" : "") + '" onclick="setArchiveSubTab(\'history\')">🗄️ 历史数据留存、口径澄清查询与同口径重算</button>' +
        '<button class="subtab-btn ' + (subTab === "duediligence" ? "active" : "") + '" onclick="setArchiveSubTab(\'duediligence\')">🔍 尽调资料历史匹配与逐户冲突核对</button>' +
        '<button class="subtab-btn ' + (subTab === "rules" ? "active" : "") + '" onclick="setArchiveSubTab(\'rules\')">⚙️ 新项目接入与规则版本配置</button>' +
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

      let html = '<div class="sandbox-bar" style="flex-direction:column;align-items:stretch;gap:12px">' +
        '<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap">' +
          '<div style="flex:1;min-width:260px">' +
            '<div style="font-weight:700;font-size:14px;color:var(--primary)">历史数据自然语言查询、四要素澄清与跨期同口径比对</div>' +
            '<div style="font-size:12.5px;color:var(--text-secondary);margin-top:4px">' + escapeHtml(queryBanner) + '</div>' +
          '</div>' +
        '</div>' +
        '<div class="sandbox-controls" style="justify-content:flex-start">' +
          '<input type="text" id="histNlQueryInput" class="text-input" style="min-width:260px;flex:1" placeholder="输入自然语言查询，如：江苏银行 7到9月 本金口径 回款率..." value="' + escapeHtml(appState.historyQueryInput) + '" />' +
          '<select id="histQueryAdoption" class="select-input">' +
            '<option value="monthly_final" ' + (appState.historyAdoptVer === "monthly_final" ? "selected" : "") + '>采信版本：对账后月报终版（正式结算基准）</option>' +
            '<option value="daily_process" ' + (appState.historyAdoptVer === "daily_process" ? "selected" : "") + '>采信版本：对账前日报过程口径（仅内部参考）</option>' +
          '</select>' +
          '<select id="histQueryCaliber" class="select-input">' +
            '<option value="principal" ' + (appState.historyCompareCaliber === "principal" ? "selected" : "") + '>对比口径：统一按委案本金重算</option>' +
            '<option value="total" ' + (appState.historyCompareCaliber === "total" ? "selected" : "") + '>对比口径：统一按委案总额(含息费)重算</option>' +
          '</select>' +
          '<button class="btn btn-primary" onclick="runHistoricalQueryCheck()">执行澄清与同口径重算</button>' +
        '</div>' +
      '</div>';

      // SVG 跨月趋势折线图
      const trendPoints = archives.map(function(a) {
        const val = appState.historyCompareCaliber === "total" ? a.recalculated_rate_total : a.recalculated_rate_principal;
        return { label: a.period_month + " (" + a.project_name.split("·")[0] + ")", value: val };
      });
      html += '<div class="card"><div class="card-header"><div class="card-title-group">' +
        '<div class="card-title">跨期同口径重算趋势图（' + (appState.historyCompareCaliber === "total" ? "委案总额口径" : "委案本金口径") + '）</div>' +
        '<div class="card-subtitle">已将不同历史时期的口径差异统一折算至同一基准，消除同比/环比失真</div></div></div>' +
        '<div class="card-body">' + renderSvgLineChart(trendPoints, "历史归档期回款率变化曲线 (%)") + '</div></div>';

      html += '<div class="card">' +
        '<div class="card-header">' +
          '<div class="card-title-group">' +
            '<div class="card-title">历史归档快照与跨周期同口径可比性重算表</div>' +
            '<div class="card-subtitle">保留历史各月原始口径版本，同时支持按现行『委案本金口径』或『委案总额口径』一键重算</div>' +
          '</div>' +
        '</div>' +
        '<div class="table-wrap">' +
          '<table class="data-table">' +
            '<thead>' +
              '<tr>' +
                '<th>归档编号 / 月份</th>' +
                '<th>所属甲方专案</th>' +
                '<th>当时生效规则版本与口径</th>' +
                '<th>案件户数 / 委案本金</th>' +
                '<th>已确认总回款</th>' +
                '<th>原始归档回款率</th>' +
                '<th>按现行【本金口径】重算</th>' +
                '<th>按现行【总额口径】重算</th>' +
                '<th>跨期可比性说明</th>' +
              '</tr>' +
            '</thead>' +
            '<tbody>';

      archives.forEach(function(a) {
        html += '<tr>' +
          '<td class="num"><strong>' + escapeHtml(a.archive_id) + '</strong><div class="cell-muted">' + escapeHtml(a.period_month) + '</div></td>' +
          '<td>' + escapeHtml(a.project_name) + '</td>' +
          '<td><span class="badge badge-neutral">' + escapeHtml(a.rule_version) + '</span><div class="cell-muted">' + escapeHtml(a.caliber_used) + '</div></td>' +
          '<td class="num">' + a.cases_count + ' 户 / ' + formatWan(a.principal_total) + '</td>' +
          '<td class="num" style="color:var(--success);font-weight:600">' + formatWan(a.recovered_total) + '</td>' +
          '<td class="num">' + a.raw_recovery_rate.toFixed(2) + '%</td>' +
          '<td class="num"><strong style="color:var(--primary)">' + a.recalculated_rate_principal.toFixed(2) + '%</strong></td>' +
          '<td class="num">' + a.recalculated_rate_total.toFixed(2) + '%</td>' +
          '<td style="max-width:300px">' + escapeHtml(a.comparability_note) + '</td>' +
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
      let html = '<div class="card">' +
        '<div class="card-header">' +
          '<div class="card-title-group">' +
            '<div class="card-title">新进尽调资料历史匹配、缺项标注与逐户冲突核对台账</div>' +
            '<div class="card-subtitle">严格区分『准确命中』『多候选冲突待核』『未命中或无权限』三类结果；多候选记录须逐户人工裁定，未命中严禁编造事实</div>' +
          '</div>' +
        '</div>' +
        '<div class="table-wrap">' +
          '<table class="data-table">' +
            '<thead>' +
              '<tr>' +
                '<th>尽调单号 / 日期</th>' +
                '<th>尽调资料名称 / 甲方机构</th>' +
                '<th>样本规模 / 本金总额</th>' +
                '<th>三类匹配结果明细</th>' +
                '<th>原始字段与历史补充字段标注</th>' +
                '<th>仍缺失或待核实项</th>' +
                '<th>转交下一环节条件</th>' +
                '<th>状态</th>' +
                '<th>操作</th>' +
              '</tr>' +
            '</thead>' +
            '<tbody>';

      tasks.forEach(function(dd) {
        const stBadge = dd.status === "已完成整理可流转" ? "badge-success" : "badge-warning";
        html += '<tr>' +
          '<td class="num"><strong>' + escapeHtml(dd.dd_id) + '</strong><div class="cell-muted">' + escapeHtml(dd.upload_date) + '</div></td>' +
          '<td><strong>' + escapeHtml(dd.package_name) + '</strong><div class="cell-muted">' + escapeHtml(dd.client_institution) + '</div></td>' +
          '<td class="num">' + dd.sample_count + ' 户 / ' + formatWan(dd.principal_sum) + '</td>' +
          '<td class="num">' +
            '<div><span class="badge badge-success">准确命中 ' + (dd.exact_hit_count || dd.matched_history_count) + ' 户</span></div>' +
            '<div style="margin-top:4px"><span class="badge ' + ((dd.multi_candidate_count || 0) > 0 ? 'badge-warning' : 'badge-neutral') + '">多候选待核 ' + (dd.multi_candidate_count || 0) + ' 户</span> ' +
            '<span class="badge badge-neutral">未命中 ' + (dd.unmatched_count || 0) + ' 户</span></div>' +
          '</td>' +
          '<td style="max-width:240px">' +
            '<div><strong>原始：</strong><span class="cell-muted">' + escapeHtml(dd.original_fields || "") + '</span></div>' +
            '<div style="margin-top:3px"><strong>补充：</strong><span class="cell-muted">' + escapeHtml(dd.supplemented_fields || "") + '</span></div>' +
          '</td>' +
          '<td style="max-width:220px">' + escapeHtml(dd.missing_pending_fields || "") + '</td>' +
          '<td><strong style="color:' + (dd.status === "已完成整理可流转" ? "var(--success)" : "var(--warning)") + '">' + escapeHtml(dd.handoff_status || dd.estimated_recovery_range) + '</strong></td>' +
          '<td><span class="badge ' + stBadge + '">' + escapeHtml(dd.status) + '</span></td>' +
          '<td>' +
            '<div style="display:flex;gap:6px">' +
              '<button class="btn btn-xs btn-primary" onclick="openDueDiligenceDrawer(\'' + escapeHtml(dd.dd_id) + '\')">' +
                (dd.status !== "已完成整理可流转" ? "逐户核对冲突" : "查阅整理报告") +
              '</button>' +
            '</div>' +
          '</td>' +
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
        conflictHtml = '<div class="card"><div class="card-header"><div class="card-title">多候选冲突逐户核对裁定明细（严禁仅按相似度自动合并）</div></div><div class="card-body">';
        cands.forEach(function(cf) {
          conflictHtml += '<div style="padding:10px 12px;border:1px solid var(--border);border-radius:8px;margin-bottom:10px;background:#F8FAFC">' +
            '<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px">' +
              '<strong>' + escapeHtml(cf.sample_debtor) + '（' + escapeHtml(cf.sample_city) + ' · 本金 ' + formatMoney(cf.sample_principal) + '）</strong>' +
              '<span class="badge ' + (cf.resolution === "待核实" ? "badge-warning" : "badge-success") + '">' + escapeHtml(cf.resolution) + '</span>' +
            '</div>' +
            '<div class="cell-muted" style="margin-bottom:4px">• 候选 A：' + escapeHtml(cf.candidate_a) + '</div>' +
            '<div class="cell-muted" style="margin-bottom:8px">• 候选 B：' + escapeHtml(cf.candidate_b) + '</div>' +
            (hasPermission("dd_evaluate") && cf.resolution === "待核实"
              ? '<div style="display:flex;gap:6px;flex-wrap:wrap">' +
                  '<button class="btn btn-xs btn-primary" onclick="resolveSingleConflictCandidate(\'' + escapeHtml(dd.dd_id) + '\', \'' + escapeHtml(cf.conflict_id) + '\', \'确认匹配候选A\')">确认为候选 A</button>' +
                  '<button class="btn btn-xs btn-primary" onclick="resolveSingleConflictCandidate(\'' + escapeHtml(dd.dd_id) + '\', \'' + escapeHtml(cf.conflict_id) + '\', \'确认匹配候选B\')">确认为候选 B</button>' +
                  '<button class="btn btn-xs" onclick="resolveSingleConflictCandidate(\'' + escapeHtml(dd.dd_id) + '\', \'' + escapeHtml(cf.conflict_id) + '\', \'判定均不匹配(留空)\')">均不匹配(保持留空)</button>' +
                '</div>'
              : '') +
          '</div>';
        });
        conflictHtml += '</div></div>';
      }

      const bodyHtml =
        '<div class="kv-grid">' +
          '<div><div class="kv-item-label">尽调资料批次</div><div class="kv-item-val">' + escapeHtml(dd.package_name) + '</div></div>' +
          '<div><div class="kv-item-label">甲方委托机构</div><div class="kv-item-val">' + escapeHtml(dd.client_institution) + '</div></div>' +
          '<div><div class="kv-item-label">准确命中 / 多候选待核 / 未命中</div><div class="kv-item-val num">' +
            (dd.exact_hit_count || dd.matched_history_count) + ' 户 / ' + (dd.multi_candidate_count || 0) + ' 户 / ' + (dd.unmatched_count || 0) + ' 户' +
          '</div></div>' +
          '<div><div class="kv-item-label">下游流转条件判定</div><div class="kv-item-val" style="color:var(--primary)">' + escapeHtml(dd.handoff_status || dd.estimated_recovery_range) + '</div></div>' +
        '</div>' +
        conflictHtml +
        '<div class="card"><div class="card-header"><div class="card-title">尽调资料信息来源分层与缺项核实说明</div></div><div class="card-body">' +
          '<p style="margin-bottom:10px"><strong>1. 来自原始尽调资料字段：</strong>' + escapeHtml(dd.original_fields || "") + '</p>' +
          '<p style="margin-bottom:10px"><strong>2. 来自历史档案库准确命中补充：</strong>' + escapeHtml(dd.supplemented_fields || "") + '</p>' +
          '<p style="margin-bottom:10px"><strong>3. 仍缺失或待人工核实字段（未命中严禁拼接）：</strong>' + escapeHtml(dd.missing_pending_fields || "") + '</p>' +
          '<p><strong>4. 报告整理结论：</strong>' + escapeHtml(dd.summary_conclusion) + '</p>' +
        '</div></div>';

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
        '<div class="cell-muted">支持接入新甲方专案，以及独立配置主键去重、同名异义映射、准入阻断与回款率公式（含版本留痕）。</div>' +
        '<div style="display:flex;gap:8px">' +
          (hasPermission("all") ? '<button class="btn" onclick="openNewProjectModal()">+ 接入新甲方专案</button>' : '') +
          (hasPermission("all") ? '<button class="btn btn-primary" onclick="openNewRuleModal()">+ 新增项目规则配置</button>' : '') +
        '</div>' +
      '</div>';

      html += '<div class="card">' +
        '<div class="card-header">' +
          '<div class="card-title-group">' +
            '<div class="card-title">项目规则配置中心与版本变更留痕</div>' +
            '<div class="card-subtitle">任何口径或清洗规则调整均绑定版本号，支持一键停用/回退并保留变更原因</div>' +
          '</div>' +
        '</div>' +
        '<div class="table-wrap">' +
          '<table class="data-table">' +
            '<thead>' +
              '<tr>' +
                '<th>规则编号 / 版本</th>' +
                '<th>所属甲方专案</th>' +
                '<th>规则分类</th>' +
                '<th>规则名称与表达式定义</th>' +
                '<th>生效日期 / 维护人</th>' +
                '<th>变更原因留痕</th>' +
                '<th>状态</th>' +
                '<th>操作</th>' +
              '</tr>' +
            '</thead>' +
            '<tbody>';

      rules.forEach(function(cfg) {
        html += '<tr>' +
          '<td class="num"><strong>' + escapeHtml(cfg.config_id) + '</strong><div class="cell-muted">版本 ' + escapeHtml(cfg.version) + '</div></td>' +
          '<td>' + escapeHtml(cfg.project_name) + '</td>' +
          '<td><span class="badge badge-indigo">' + escapeHtml(cfg.config_category) + '</span></td>' +
          '<td><strong>' + escapeHtml(cfg.rule_name) + '</strong><div class="cell-muted num" style="margin-top:3px">' + escapeHtml(cfg.rule_expression) + '</div></td>' +
          '<td class="num">' + escapeHtml(cfg.effective_date) + '<div class="cell-muted">' + escapeHtml(cfg.updated_by) + '</div></td>' +
          '<td style="max-width:260px">' + escapeHtml(cfg.change_reason) + '</td>' +
          '<td><span class="badge ' + (cfg.status === "生效中" ? "badge-success" : "badge-neutral") + '">' + escapeHtml(cfg.status) + '</span></td>' +
          '<td>' +
            (hasPermission("all")
              ? '<button class="btn btn-xs" onclick="toggleRuleStatus(\'' + escapeHtml(cfg.config_id) + '\')">' + (cfg.status === "生效中" ? "停用/回退" : "重新启用") + '</button>'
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
      document.getElementById("detailDrawerBackdrop").classList.add("open");
    }

    function closeDrawer() {
      document.getElementById("detailDrawerBackdrop").classList.remove("open");
    }

    function openModal(title, bodyHtml, footerHtml) {
      document.getElementById("modalTitle").textContent = title;
      document.getElementById("modalBody").innerHTML = bodyHtml;
      document.getElementById("modalFooter").innerHTML = footerHtml || '<button class="btn" onclick="closeModal()">关闭</button>';
      document.getElementById("actionModalBackdrop").classList.add("open");
    }

    function closeModal() {
      document.getElementById("actionModalBackdrop").classList.remove("open");
    }

    function handleBackdropClick(event, backdropId) {
      if (event.target && event.target.id === backdropId) {
        if (backdropId === "detailDrawerBackdrop") closeDrawer();
        if (backdropId === "actionModalBackdrop") closeModal();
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

    // 启动应用
    window.addEventListener("DOMContentLoaded", function() {
      loadInitialState();
      initSelectors();
      renderCurrentModule();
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

    system_title = payload["meta"]["system_title"]
    html_content = (
        HTML_TEMPLATE.replace("__SYSTEM_TITLE__", system_title)
        .replace("__CLIENT_NAME__", client_name)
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
