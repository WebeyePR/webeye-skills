#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
真实业务种子数据生成引擎 (synthesize_demo_data.py - v3.0.0)

核心职责：
1. 根据客户名称与所属行业（催收数据中心、跨境电商、云成本治理、游戏发行），
   生成主外键严密关联、算术自洽、贴合真实生产环境的种子数据集。
2. 遵循“零噪音、纯业务”原则：严禁在数据中掺杂销售话术、路演提示或 PRD 内部需求编号（如 WF01/AC13/Q01）。
3. 同时输出 JSON 数据文件 (seed_data.json) 与前端可直接离线加载的 JS 挂载文件 (demo_data.js)。
"""

import argparse
import json
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List


def parse_prd_document(prd_path: Path) -> Dict[str, str]:
    """
    解析需求说明书文档（Markdown/TXT），自动提取客户名称与业务领域模板。
    遵循零噪音原则：只提取真实业务主体与领域特征，不引入内部编码。
    """
    text = ""
    if prd_path.exists():
        text = prd_path.read_text(encoding="utf-8", errors="ignore")

    path_and_title = f"{prd_path} {text[:800]}"
    client_name = "企业客户"

    # 优先识别路径或标题中的典型客户名称
    known_clients = ["测试企业", "海尔消费金融", "江苏银行", "平安普惠", "招联金融"]
    for candidate in known_clients:
        if candidate in path_and_title:
            client_name = candidate
            break
    else:
        # 从路径目录名提取（例如 /.../测试企业AI办公Agent/... -> 测试企业）
        match = re.search(r"([\u4e00-\u9fa5]{2,8}?)(?:AI|数据中心|办公|系统|项目|需求)", path_and_title)
        if match:
            client_name = match.group(1)

    # 根据正文高频业务实体词判定行业模板
    industry = "collection-datacenter"
    if any(k in text for k in ["委案", "催收", "分案", "回款率", "尽调资料"]):
        industry = "collection-datacenter"
    elif any(k in text for k in ["跨境", "亚马逊", "ROAS", "GMV", "SKU"]):
        industry = "ecommerce"
    elif any(k in text for k in ["云账单", "FinOps", "RI覆盖率", "预留实例"]):
        industry = "cloud-finops"
    elif any(k in text for k in ["买量", "LTV", "留存率", "SKAdNetwork"]):
        industry = "gaming"

    return {
        "client_name": client_name,
        "industry": industry,
        "prd_source": prd_path.name,
    }


def _build_collection_datacenter_dataset(client_name: str, rows: int) -> Dict[str, Any]:
    """构建催收数据中心（如测试企业一期数据中心）完整生产级业务数据集"""
    total_cases = max(rows, 28)

    # 1. 甲方项目配置表（不同项目具备独立的主键去重规则、回款率口径与合规规则包）
    projects: List[Dict[str, Any]] = [
        {
            "project_id": "PRJ-JSB-202610",
            "project_name": "江苏银行·个贷M3委外专案",
            "client_org": "江苏银行消费金融部",
            "batch_period": "2026-10",
            "primary_key_rule": "案件编号 + 证件号后6位",
            "caliber_code": "principal_ratio",
            "caliber_name": "实收回款 / 委案本金",
            "caliber_formula": "回款率 = 已对账确认实收回款 ÷ 委案本金总额 × 100%",
            "compliance_pack": "银行个贷严管规则包 v2.4",
            "daily_case_cap": 45,
            "reconcile_window_days": 2,
            "manager": "周敏（运营主管）",
            "status": "执行中",
        },
        {
            "project_id": "PRJ-HECF-202610",
            "project_name": "海尔消费金融·M2大额批次",
            "client_org": "海尔消费金融有限公司",
            "batch_period": "2026-10",
            "primary_key_rule": "合同编号 + 委案批次号",
            "caliber_code": "total_amount_ratio",
            "caliber_name": "实收回款 / 委案总金额(含息费)",
            "caliber_formula": "回款率 = 已对账确认实收回款 ÷ (委案本金 + 逾期息费 + 违约金) × 100%",
            "compliance_pack": "消金通用合规规则包 v2.1",
            "daily_case_cap": 50,
            "reconcile_window_days": 3,
            "manager": "陈建国（项目经理）",
            "status": "执行中",
        },
        {
            "project_id": "PRJ-PAPH-202610",
            "project_name": "平安普惠·车贷逾期专项",
            "client_org": "平安普惠融资担保有限公司",
            "batch_period": "2026-10",
            "primary_key_rule": "贷款合同号 + 车架号后6位",
            "caliber_code": "principal_ratio",
            "caliber_name": "实收回款 / 委案本金",
            "caliber_formula": "回款率 = 已对账确认实收回款 ÷ 委案本金总额 × 100%",
            "compliance_pack": "车贷资产处置规范包 v1.8",
            "daily_case_cap": 35,
            "reconcile_window_days": 2,
            "manager": "林涛（高级主管）",
            "status": "执行中",
        },
        {
            "project_id": "PRJ-ZLJR-202610",
            "project_name": "招联金融·信用卡账龄包",
            "client_org": "招联消费金融股份有限公司",
            "batch_period": "2026-10",
            "primary_key_rule": "账户脱敏ID + 账单月份",
            "caliber_code": "total_amount_ratio",
            "caliber_name": "实收回款 / 委案总金额(含息费)",
            "caliber_formula": "回款率 = 已对账确认实收回款 ÷ 委案账单总额 × 100%",
            "compliance_pack": "信用卡外呼严管规则包 v3.0",
            "daily_case_cap": 60,
            "reconcile_window_days": 1,
            "manager": "赵雪（运营主管）",
            "status": "执行中",
        },
    ]

    # 2. 多源资料入库与标准化清洗批次（覆盖 5 类核心资料来源）
    ingestion_batches: List[Dict[str, Any]] = [
        {
            "batch_id": "BAT-20261025-01",
            "project_id": "PRJ-JSB-202610",
            "project_name": "江苏银行·个贷M3委外专案",
            "source_channel": "运营中心甲方委案包",
            "file_name": "江苏银行_202610_M3委案明细表_v2.xlsx",
            "upload_time": "2026-10-25 09:15",
            "uploader": "周敏（运营中心）",
            "total_rows": 420,
            "valid_rows": 412,
            "duplicate_rows": 5,
            "conflict_rows": 3,
            "missing_rows": 0,
            "unit_converted_rows": 420,
            "leading_zero_fixed": 38,
            "status": "已入库生效",
            "mapping_version": "MAP-JSB-v2.3",
            "quality_note": "自动修复 38 条地区码/案件编号前导零丢失，完成万元至元单位统一换算。",
            "field_mappings": [
                {
                    "source_field": "借据流水号(文本)",
                    "standard_field": "case_id (案件编号)",
                    "sample_raw": "003291847",
                    "sample_clean": "JSB-003291847",
                    "transform_rule": "强制文本保留前导零 + 添加项目前缀",
                    "status": "已对齐",
                },
                {
                    "source_field": "剩余本金(万元)",
                    "standard_field": "principal_amount (委案本金/元)",
                    "sample_raw": "4.8500",
                    "sample_clean": "48500.00",
                    "transform_rule": "数值乘 10000 并保留 2 位小数",
                    "status": "已对齐",
                },
                {
                    "source_field": "本息费合计(万元)",
                    "standard_field": "total_debt_amount (委案总金额/元)",
                    "sample_raw": "5.4200",
                    "sample_clean": "54200.00",
                    "transform_rule": "数值乘 10000 并校验 ≥ 委案本金",
                    "status": "已对齐",
                },
                {
                    "source_field": "逾期天数(DPD)",
                    "standard_field": "overdue_days (逾期天数)",
                    "sample_raw": "96天",
                    "sample_clean": "96",
                    "transform_rule": "剥离中文单位提取整型数值",
                    "status": "已对齐",
                },
            ],
            "anomalies": [
                {
                    "row_ref": "第 118 行",
                    "debtor_name": "王*建",
                    "issue_type": "跨渠道金额冲突",
                    "raw_value": "甲方表本金 48,500 元 vs 业务台账 46,500 元",
                    "suggested_fix": "以甲方最新盖章委案表 48,500 元为准，保留差异留痕",
                    "resolution_status": "已确认修正",
                }
            ],
        },
        {
            "batch_id": "BAT-20261025-02",
            "project_id": "PRJ-HECF-202610",
            "project_name": "海尔消费金融·M2大额批次",
            "source_channel": "业务员日常跟进资料",
            "file_name": "华东二组_海尔消金日常回款与外呼登记_1025.xlsx",
            "upload_time": "2026-10-25 10:30",
            "uploader": "刘洋（华东二组长）",
            "total_rows": 186,
            "valid_rows": 174,
            "duplicate_rows": 7,
            "conflict_rows": 5,
            "missing_rows": 0,
            "unit_converted_rows": 0,
            "leading_zero_fixed": 12,
            "status": "待清洗确认",
            "mapping_version": "MAP-HECF-v1.9",
            "quality_note": "检测到 7 条业务员重复填报记录及 5 条同名异义字段（「回款金额」含待确认截图）。",
            "field_mappings": [
                {
                    "source_field": "合同号",
                    "standard_field": "contract_no (合同编号)",
                    "sample_raw": "HE2026089912",
                    "sample_clean": "HE2026089912",
                    "transform_rule": "去首尾空格并校验 12 位长度",
                    "status": "已对齐",
                },
                {
                    "source_field": "当日回款金额",
                    "standard_field": "pending_reconcile_amount (待对账回款/元)",
                    "sample_raw": "3,200",
                    "sample_clean": "3200.00",
                    "transform_rule": "同名异义拦截：坐席登记回款统一映射至『待对账回款』，禁止直接覆写『已核算实收回款』",
                    "status": "待人工确认",
                },
                {
                    "source_field": "客户状态备注",
                    "standard_field": "collection_status (催收状态)",
                    "sample_raw": "答应周五前还清",
                    "sample_clean": "承诺还款(PTP)",
                    "transform_rule": "枚举词典映射标准化状态码",
                    "status": "已对齐",
                },
            ],
            "anomalies": [
                {
                    "row_ref": "第 42 行",
                    "debtor_name": "张*鹏",
                    "issue_type": "同名异义字段拦截",
                    "raw_value": "业务员填报『回款金额 = 12,500 元』未附银行流水号",
                    "suggested_fix": "归入『待对账回款』池，待财务导入海尔消金回款单后自动勾选转正",
                    "resolution_status": "待人工确认",
                },
                {
                    "row_ref": "第 89 行",
                    "debtor_name": "李*芳",
                    "issue_type": "重复提交记录",
                    "raw_value": "同一合同号 HE2026089941 在 10:12 与 10:28 重复登记",
                    "suggested_fix": "按最新时间戳合并外呼备注，剔除重复计数",
                    "resolution_status": "待人工确认",
                },
            ],
        },
        {
            "batch_id": "BAT-20261025-03",
            "project_id": "PRJ-PAPH-202610",
            "project_name": "平安普惠·车贷逾期专项",
            "source_channel": "邮件与工作微信文件",
            "file_name": "企微抓取_平安普惠10月临时调案与停催通知单.csv",
            "upload_time": "2026-10-25 11:05",
            "uploader": "自动采集网关（企业微信/邮箱）",
            "total_rows": 64,
            "valid_rows": 58,
            "duplicate_rows": 2,
            "conflict_rows": 2,
            "missing_rows": 2,
            "unit_converted_rows": 0,
            "leading_zero_fixed": 6,
            "status": "字段映射待审",
            "mapping_version": "MAP-PAPH-v1.5",
            "quality_note": "从甲方接口人工作微信及邮件附件解析出 14 户临时停催/撤案指令，需优先同步至分案池阻断外呼。",
            "field_mappings": [
                {
                    "source_field": "协议号",
                    "standard_field": "contract_no (合同编号)",
                    "sample_raw": "PA-CD-992018",
                    "sample_clean": "PA-CD-992018",
                    "transform_rule": "异名同义识别：『协议号』映射至标准『合同编号』",
                    "status": "待人工确认",
                },
                {
                    "source_field": "管控指令",
                    "standard_field": "admission_status (准入状态)",
                    "sample_raw": "投诉核查期停催",
                    "sample_clean": "硬性阻断",
                    "transform_rule": "命中停催/涉诉关键词自动设为硬性阻断",
                    "status": "已对齐",
                },
            ],
            "anomalies": [
                {
                    "row_ref": "第 19 行",
                    "debtor_name": "赵*刚",
                    "issue_type": "关键要素缺失",
                    "raw_value": "车架号后6位缺失，仅提供借款人姓名与手机号后4位",
                    "suggested_fix": "通过存量案件库反查唯一匹配合同号 PA-CD-992045，请运营复核确认",
                    "resolution_status": "待人工确认",
                }
            ],
        },
        {
            "batch_id": "BAT-20261024-04",
            "project_id": "PRJ-ZLJR-202610",
            "project_name": "招联金融·信用卡账龄包",
            "source_channel": "运营中心甲方委案包",
            "file_name": "招联金融_202610批次_银行对账回款流水单.xlsx",
            "upload_time": "2026-10-24 17:40",
            "uploader": "孙洁（财务核算组）",
            "total_rows": 310,
            "valid_rows": 306,
            "duplicate_rows": 4,
            "conflict_rows": 0,
            "missing_rows": 0,
            "unit_converted_rows": 0,
            "leading_zero_fixed": 29,
            "status": "已入库生效",
            "mapping_version": "MAP-ZLJR-v3.0",
            "quality_note": "甲方银行流水入库完成，已触发财务双向对账引擎。",
            "field_mappings": [
                {
                    "source_field": "卡片脱敏号",
                    "standard_field": "contract_no (合同编号)",
                    "sample_raw": "622848******0912",
                    "sample_clean": "ZL-622848-0912",
                    "transform_rule": "标准化脱敏卡号格式",
                    "status": "已对齐",
                },
                {
                    "source_field": "实际入账金额(元)",
                    "standard_field": "repaid_amount (甲方对账实收/元)",
                    "sample_raw": "6800.00",
                    "sample_clean": "6800.00",
                    "transform_rule": "直接映射至甲方实收流水表",
                    "status": "已对齐",
                },
            ],
            "anomalies": [],
        },
        {
            "batch_id": "BAT-20261024-05",
            "project_id": "PRJ-JSB-202610",
            "project_name": "江苏银行·个贷M3委外专案",
            "source_channel": "尽调资料包",
            "file_name": "江苏银行_2026Q4拟委外个贷资产包_尽调样本2000户.xlsx",
            "upload_time": "2026-10-24 14:20",
            "uploader": "陈建国（项目经理）",
            "total_rows": 2000,
            "valid_rows": 1985,
            "duplicate_rows": 15,
            "conflict_rows": 0,
            "missing_rows": 0,
            "unit_converted_rows": 2000,
            "leading_zero_fixed": 142,
            "status": "已入库生效",
            "mapping_version": "MAP-DD-v1.2",
            "quality_note": "尽调样本已入沙箱库，已完成与本中心近 12 个月历史同城个贷回款表现的特征比对。",
            "field_mappings": [
                {
                    "source_field": "初始委案本金(万元)",
                    "standard_field": "principal_amount (委案本金/元)",
                    "sample_raw": "3.60",
                    "sample_clean": "36000.00",
                    "transform_rule": "万元转元标准换算",
                    "status": "已对齐",
                }
            ],
            "anomalies": [],
        },
        {
            "batch_id": "BAT-20261023-06",
            "project_id": "PRJ-HECF-202610",
            "project_name": "海尔消费金融·M2大额批次",
            "source_channel": "历史报表归档",
            "file_name": "海尔消金_2026年7至9月历史结算终版报表合集.xlsx",
            "upload_time": "2026-10-23 16:10",
            "uploader": "周敏（运营中心）",
            "total_rows": 1250,
            "valid_rows": 1250,
            "duplicate_rows": 0,
            "conflict_rows": 0,
            "missing_rows": 0,
            "unit_converted_rows": 0,
            "leading_zero_fixed": 45,
            "status": "已入库生效",
            "mapping_version": "MAP-HIST-v2.0",
            "quality_note": "历史 3 个月结算终版数据已归档并绑定对应版本规则，支持跨期同口径重算对比。",
            "field_mappings": [
                {
                    "source_field": "历史考核回款率",
                    "standard_field": "raw_recovery_rate (原始口径回款率)",
                    "sample_raw": "14.8%",
                    "sample_clean": "0.1480",
                    "transform_rule": "百分比转十进制浮点并记录当时口径版本",
                    "status": "已对齐",
                }
            ],
            "anomalies": [],
        },
    ]

    # 3. 催收坐席与小组负载配置表
    collectors: List[Dict[str, Any]] = [
        {
            "collector_id": "COL-01",
            "name": "王强",
            "group_name": "华东一组（银行专班）",
            "skill_tags": ["银行个贷", "大额协商", "M3攻坚"],
            "specialty_stage": "M3",
            "current_cases": 38,
            "max_cap": 45,
            "scheme_a_cases": 42,
            "scheme_b_cases": 40,
            "month_recovered": 186500.0,
            "month_target": 210000.0,
            "compliance_score": 98.5,
            "status": "在岗可分案",
        },
        {
            "collector_id": "COL-02",
            "name": "李娜",
            "group_name": "华东一组（银行专班）",
            "skill_tags": ["银行个贷", "温和沟通", "高PTP转化"],
            "specialty_stage": "M2-M3",
            "current_cases": 41,
            "max_cap": 45,
            "scheme_a_cases": 44,
            "scheme_b_cases": 42,
            "month_recovered": 194200.0,
            "month_target": 200000.0,
            "compliance_score": 99.2,
            "status": "在岗可分案",
        },
        {
            "collector_id": "COL-03",
            "name": "赵敏",
            "group_name": "华东二组（消金专班）",
            "skill_tags": ["消费金融", "M2早期提醒", "高频触达"],
            "specialty_stage": "M2",
            "current_cases": 44,
            "max_cap": 50,
            "scheme_a_cases": 49,
            "scheme_b_cases": 46,
            "month_recovered": 152800.0,
            "month_target": 175000.0,
            "compliance_score": 96.0,
            "status": "在岗可分案",
        },
        {
            "collector_id": "COL-04",
            "name": "张伟",
            "group_name": "华东二组（消金专班）",
            "skill_tags": ["消费金融", "分期重组", "异议处理"],
            "specialty_stage": "M2-M3",
            "current_cases": 36,
            "max_cap": 50,
            "scheme_a_cases": 45,
            "scheme_b_cases": 46,
            "month_recovered": 141000.0,
            "month_target": 175000.0,
            "compliance_score": 94.5,
            "status": "在岗可分案",
        },
        {
            "collector_id": "COL-05",
            "name": "陈晨",
            "group_name": "车贷专项组",
            "skill_tags": ["车贷专项", "担保物核查", "法务协同"],
            "specialty_stage": "M3+",
            "current_cases": 29,
            "max_cap": 35,
            "scheme_a_cases": 34,
            "scheme_b_cases": 33,
            "month_recovered": 268000.0,
            "month_target": 280000.0,
            "compliance_score": 99.0,
            "status": "在岗可分案",
        },
        {
            "collector_id": "COL-06",
            "name": "宋佳",
            "group_name": "车贷专项组",
            "skill_tags": ["车贷专项", "大额谈判", "M3攻坚"],
            "specialty_stage": "M3",
            "current_cases": 31,
            "max_cap": 35,
            "scheme_a_cases": 35,
            "scheme_b_cases": 34,
            "month_recovered": 239500.0,
            "month_target": 260000.0,
            "compliance_score": 97.8,
            "status": "在岗可分案",
        },
        {
            "collector_id": "COL-07",
            "name": "何宇",
            "group_name": "信用卡快流组",
            "skill_tags": ["信用卡账龄", "批量触达", "账单分期"],
            "specialty_stage": "M1-M2",
            "current_cases": 52,
            "max_cap": 60,
            "scheme_a_cases": 58,
            "scheme_b_cases": 56,
            "month_recovered": 118900.0,
            "month_target": 135000.0,
            "compliance_score": 97.2,
            "status": "在岗可分案",
        },
        {
            "collector_id": "COL-08",
            "name": "郑琳",
            "group_name": "信用卡快流组",
            "skill_tags": ["信用卡账龄", "投诉安抚", "高合规"],
            "specialty_stage": "M2-M3",
            "current_cases": 47,
            "max_cap": 60,
            "scheme_a_cases": 54,
            "scheme_b_cases": 56,
            "month_recovered": 126400.0,
            "month_target": 135000.0,
            "compliance_score": 99.5,
            "status": "在岗可分案",
        },
    ]

    # 4. 委案案件明细表（含准入校验状态、A/B分案建议、委案本金/总金额、已对账回款与待对账回款）
    debtor_surnames = [
        "王*建", "李*明", "张*鹏", "刘*华", "陈*杰", "杨*燕", "赵*刚", "黄*婷",
        "周*伟", "吴*芳", "徐*磊", "孙*浩", "胡*娟", "朱*宇", "高*峰", "林*敏",
        "何*东", "郭*静", "马*超", "罗*欣", "梁*军", "宋*玲", "郑*凯", "谢*春",
        "韩*雪", "唐*亮", "冯*楠", "于*波", "董*梅", "萧*然", "程*成", "曹*晖",
        "袁*野", "邓*莉", "许*文", "傅*博", "沈*洁", "曾*强", "彭*飞", "吕*佳",
    ]
    cities = ["南京市", "苏州市", "无锡市", "常州市", "南通市", "徐州市", "扬州市", "杭州市"]
    stages = ["M2", "M3", "M3", "M3+", "M2", "M3"]
    admission_Configs = [
        ("准入通过", "要素完整，主键无冲突，具备可触达联系方式"),
        ("准入通过", "要素完整，历史无投诉阻断记录"),
        ("准入通过", "要素完整，已完成前导零修复与单位对齐"),
        ("准入通过", "要素完整，符合当前批次委案范围"),
        ("硬性阻断", "硬性阻断：命中甲方10月25日企微『投诉核查期停催』指令"),
        ("待人工确认", "待人工确认：业务员台账联系电话与甲方委案表不一致"),
        ("准入通过", "要素完整，大额重点跟进案件"),
        ("硬性阻断", "硬性阻断：司法涉诉冻结账户，严禁人工外呼催收"),
    ]
    collection_statuses = [
        "跟进中", "承诺还款(PTP)", "部分回款", "已结清", "跟进中", "承诺还款(PTP)", "部分回款", "暂停催收"
    ]

    cases: List[Dict[str, Any]] = []
    base_time = datetime(2026, 10, 25, 14, 0)

    for idx in range(total_cases):
        proj = projects[idx % len(projects)]
        col_primary = collectors[(idx * 2) % len(collectors)]
        col_alt = collectors[(idx * 2 + 1) % len(collectors)]
        adm_status, adm_reason = admission_Configs[idx % len(admission_Configs)]

        principal = round(12000.0 + ((idx * 7300) % 85000), 2)
        interest_fee = round(principal * (0.12 + (idx % 5) * 0.03), 2)
        total_debt = round(principal + interest_fee, 2)

        if adm_status == "硬性阻断":
            repaid = 0.0
            pending_repaid = 0.0
            col_status = "暂停催收"
            assigned_col = "未分配（已阻断）"
            assigned_grp = "—"
        elif idx % 4 == 3:
            repaid = principal
            pending_repaid = 0.0
            col_status = "已结清"
            assigned_col = col_primary["name"]
            assigned_grp = col_primary["group_name"]
        elif idx % 4 == 2:
            repaid = round(principal * 0.35, 2)
            pending_repaid = round(principal * 0.15, 2)
            col_status = "部分回款"
            assigned_col = col_primary["name"]
            assigned_grp = col_primary["group_name"]
        elif idx % 4 == 1:
            repaid = 0.0
            pending_repaid = round(principal * 0.25, 2)
            col_status = "承诺还款(PTP)"
            assigned_col = col_primary["name"]
            assigned_grp = col_primary["group_name"]
        else:
            repaid = 0.0
            pending_repaid = 0.0
            col_status = collection_statuses[idx % len(collection_statuses)]
            assigned_col = col_primary["name"]
            assigned_grp = col_primary["group_name"]

        prefix = proj["project_id"].split("-")[1]
        case_id = f"{prefix}-202610-{idx + 1:04d}"
        contract_no = f"CTR-{prefix}-00{8810 + idx:04d}"
        batch_id = ingestion_batches[idx % 4]["batch_id"]

        cases.append(
            {
                "case_id": case_id,
                "contract_no": contract_no,
                "project_id": proj["project_id"],
                "project_name": proj["project_name"],
                "batch_id": batch_id,
                "debtor_name": debtor_surnames[idx % len(debtor_surnames)],
                "id_card_masked": f"32010{(idx % 9) + 1}198{(idx % 9)}0{(idx % 8) + 1}****{10 + (idx % 89):02d}",
                "phone_masked": f"13{(idx % 9) + 1}****{2100 + idx:04d}",
                "city": cities[idx % len(cities)],
                "overdue_stage": stages[idx % len(stages)],
                "overdue_days": 45 + (idx * 7) % 130,
                "principal_amount": principal,
                "total_debt_amount": total_debt,
                "repaid_amount": repaid,
                "pending_reconcile_amount": pending_repaid,
                "admission_status": adm_status,
                "admission_reason": adm_reason,
                "assigned_group": assigned_grp,
                "assigned_collector": assigned_col,
                "scheme_a_collector": col_primary["name"] if adm_status != "硬性阻断" else "不参与分案",
                "scheme_b_collector": col_alt["name"] if adm_status != "硬性阻断" else "不参与分案",
                "collection_status": col_status,
                "last_follow_time": (base_time - timedelta(hours=idx * 2)).strftime("%Y-%m-%d %H:%M"),
                "updated_at": (base_time - timedelta(minutes=idx * 15)).strftime("%Y-%m-%d %H:%M"),
            }
        )

    # 5. 催收文本与通话转写合规质检复核表
    compliance_reviews: List[Dict[str, Any]] = [
        {
            "review_id": "CMP-20261025-01",
            "case_id": cases[0]["case_id"],
            "project_id": "PRJ-JSB-202610",
            "project_name": "江苏银行·个贷M3委外专案",
            "collector_name": "张伟",
            "channel": "外呼录音转写",
            "call_time": "2026-10-25 10:18",
            "duration_sec": 184,
            "risk_level": "高危",
            "rule_clause": "严禁使用容易引起误解的司法强制执行或拘留措辞施压",
            "transcript_snippet": "坐席：如果你今天下午五点前还不处理这笔江苏银行欠款，我们马上直接移交派出所经侦冻结你全家社保卡！客户：你们别吓唬我，我现在确实周转不开……",
            "highlighted_phrase": "直接移交派出所经侦冻结你全家社保卡",
            "ai_reason": "命中高危禁语词根『派出所经侦』『冻结全家社保卡』，违反银行个贷严管规则包第 4.1 条。",
            "review_status": "待人工复核",
            "reviewer": "待指派",
            "review_note": "请合规专员核听原录音第 01:42 处语境并给出最终裁定。",
        },
        {
            "review_id": "CMP-20261025-02",
            "case_id": cases[1]["case_id"],
            "project_id": "PRJ-HECF-202610",
            "project_name": "海尔消费金融·M2大额批次",
            "collector_name": "赵敏",
            "channel": "工作微信文本",
            "call_time": "2026-10-25 11:02",
            "duration_sec": 0,
            "risk_level": "中危",
            "rule_clause": "未经甲方书面授权严禁私自承诺超比例息费减免",
            "transcript_snippet": "坐席企微消息：张先生，只要您今天中午前把本金打进对公账户，剩下的三千多块罚息我个人直接帮您全部抹零免掉，不用走审批。",
            "highlighted_phrase": "我个人直接帮您全部抹零免掉，不用走审批",
            "ai_reason": "检测到未关联海尔消金减免审批单编号即向客户做出确定性免息承诺。",
            "review_status": "待人工复核",
            "reviewer": "待指派",
            "review_note": "需核查该案是否已有甲方线下特批减免函。",
        },
        {
            "review_id": "CMP-20261025-03",
            "case_id": cases[2]["case_id"],
            "project_id": "PRJ-PAPH-202610",
            "project_name": "平安普惠·车贷逾期专项",
            "collector_name": "陈晨",
            "channel": "外呼录音转写",
            "call_time": "2026-10-25 09:45",
            "duration_sec": 215,
            "risk_level": "低危提示",
            "rule_clause": "提及诉讼及担保物处置流程须保持客观陈述",
            "transcript_snippet": "坐席：根据您签署的平安普惠车贷合同第九条，逾期超过90天甲方有权依法向法院提起诉讼并申请保全抵押车辆。客户：我知道合同写了，我正在筹钱。",
            "highlighted_phrase": "甲方有权依法向法院提起诉讼并申请保全抵押车辆",
            "ai_reason": "触发『法院』『诉讼』『保全』敏感词，但上下文属于引用合同条款。",
            "review_status": "判定误报",
            "reviewer": "许静（合规专员）",
            "review_note": "经人工复核原音，坐席客观宣读合同条款，语速平和，属于合规告知，标记为误报。",
        },
        {
            "review_id": "CMP-20261024-04",
            "case_id": cases[3]["case_id"],
            "project_id": "PRJ-ZLJR-202610",
            "project_name": "招联金融·信用卡账龄包",
            "collector_name": "何宇",
            "channel": "外呼录音转写",
            "call_time": "2026-10-24 21:16",
            "duration_sec": 92,
            "risk_level": "高危",
            "rule_clause": "严禁在晚间 21:00 至次日 08:00 之间向客户发起催收外呼",
            "transcript_snippet": "系统拨打时间：21:16:08。坐席：您好，这边是招联金融委托方，提醒您本期的账单还没有结清……",
            "highlighted_phrase": "系统拨打时间：21:16:08（超时段外呼）",
            "ai_reason": "外呼发起时间超出信用卡外呼严管规则包规定的 21:00 红线。",
            "review_status": "确认违规",
            "reviewer": "许静（合规专员）",
            "review_note": "确认超时段拨打违规，已同步扣减当月合规分并转入风险跟进列表。",
        },
        {
            "review_id": "CMP-20261024-05",
            "case_id": cases[4]["case_id"],
            "project_id": "PRJ-JSB-202610",
            "project_name": "江苏银行·个贷M3委外专案",
            "collector_name": "王强",
            "channel": "外呼录音转写",
            "call_time": "2026-10-24 15:30",
            "duration_sec": 160,
            "risk_level": "中危",
            "rule_clause": "联系紧急联系人时仅限协助转达，严禁透露具体欠款金额",
            "transcript_snippet": "坐席：您好，请问是李先生的同事吗？他在江苏银行欠了四万八千五百块钱一直没还，麻烦转告他尽快回电。",
            "highlighted_phrase": "他在江苏银行欠了四万八千五百块钱一直没还",
            "ai_reason": "向非借款人本人（第三方联系人）直接披露具体逾期金额与欠款机构名称。",
            "review_status": "待人工复核",
            "reviewer": "待指派",
            "review_note": "待核实接听人是否为共同借款人或担保人。",
        },
        {
            "review_id": "CMP-20261024-06",
            "case_id": cases[5]["case_id"],
            "project_id": "PRJ-HECF-202610",
            "project_name": "海尔消费金融·M2大额批次",
            "collector_name": "李娜",
            "channel": "外呼录音转写",
            "call_time": "2026-10-24 14:12",
            "duration_sec": 240,
            "risk_level": "低危提示",
            "rule_clause": "征信影响告知须客观准确",
            "transcript_snippet": "坐席：持续逾期会按人民银行征信管理规范上报逾期记录，可能会影响您后续办理房贷或信用卡审批。",
            "highlighted_phrase": "上报逾期记录，可能会影响您后续办理房贷",
            "ai_reason": "命中『征信』『房贷』关注词，建议人工抽检表述准确性。",
            "review_status": "判定误报",
            "reviewer": "许静（合规专员）",
            "review_note": "表述客观规范，无夸大恐吓。",
        },
    ]

    # 6. 财务与运营双向对账核算明细表（甲方回款单 vs 内部催收登记表）
    reconciliations: List[Dict[str, Any]] = [
        {
            "recon_id": "REC-20261025-01",
            "case_id": cases[0]["case_id"],
            "project_id": "PRJ-JSB-202610",
            "project_name": "江苏银行·个贷M3委外专案",
            "debtor_name": cases[0]["debtor_name"],
            "client_payment_ref": "JSB-PAY-20261024-8821",
            "internal_reg_ref": "REG-20261024-0192",
            "client_amount": 15000.00,
            "internal_amount": 30000.00,
            "diff_amount": -15000.00,
            "client_pay_time": "2026-10-24 16:42",
            "internal_reg_time": "2026-10-24 16:50 / 17:05",
            "collector_name": "王强",
            "category": "重复登记冲销",
            "status": "待人工裁定",
            "evidence_note": "坐席王强与组长在日常台账与企微报单中各登记了一次 15,000 元，甲方银行流水实际仅到账一笔 15,000 元。",
            "impact_scope": "若不冲销将导致江苏银行日报实收虚增 15,000 元、王强业绩提成重复计算。",
        },
        {
            "recon_id": "REC-20261025-02",
            "case_id": cases[1]["case_id"],
            "project_id": "PRJ-HECF-202610",
            "project_name": "海尔消费金融·M2大额批次",
            "debtor_name": cases[1]["debtor_name"],
            "client_payment_ref": "HECF-PAY-20261025-0039",
            "internal_reg_ref": "REG-20261024-0881",
            "client_amount": 8500.00,
            "internal_amount": 8500.00,
            "diff_amount": 0.00,
            "client_pay_time": "2026-10-25 09:05 (T+1清算)",
            "internal_reg_time": "2026-10-24 22:38",
            "collector_name": "赵敏",
            "category": "跨期入账差异",
            "status": "待人工裁定",
            "evidence_note": "客户于 10月24日 22:38 通过网银转账，坐席计入 24 日台账；海尔消金对公清算入账时间为 10月25日 09:05。",
            "impact_scope": "命中项目允许的 T+1 跨期时间窗，确认后归入 10月24日批次有效实收。",
        },
        {
            "recon_id": "REC-20261025-03",
            "case_id": cases[2]["case_id"],
            "project_id": "PRJ-PAPH-202610",
            "project_name": "平安普惠·车贷逾期专项",
            "debtor_name": cases[2]["debtor_name"],
            "client_payment_ref": "PAPH-REV-20261024-1120",
            "internal_reg_ref": "REG-20261023-0412",
            "client_amount": 18200.00,
            "internal_amount": 20000.00,
            "diff_amount": -1800.00,
            "client_pay_time": "2026-10-24 14:20",
            "internal_reg_time": "2026-10-23 18:00",
            "collector_name": "陈晨",
            "category": "退票/退款修正",
            "status": "待人工裁定",
            "evidence_note": "客户原扣款 20,000 元，后因甲方退回超扣违约金 1,800 元，甲方最终确认净入账为 18,200 元。",
            "impact_scope": "需按甲方净入账 18,200 元修正案件实收，并重算车贷组周报回款率。",
        },
        {
            "recon_id": "REC-20261025-04",
            "case_id": cases[3]["case_id"],
            "project_id": "PRJ-ZLJR-202610",
            "project_name": "招联金融·信用卡账龄包",
            "debtor_name": cases[3]["debtor_name"],
            "client_payment_ref": "待甲方回传流水",
            "internal_reg_ref": "REG-20261025-0041",
            "client_amount": 0.00,
            "internal_amount": 6400.00,
            "diff_amount": -6400.00,
            "client_pay_time": "—",
            "internal_reg_time": "2026-10-25 10:15",
            "collector_name": "何宇",
            "category": "资料缺失待查",
            "status": "待人工裁定",
            "evidence_note": "坐席上传了客户手机银行转账截图（6,400元），但未填写交易检索号，且招联金融上午批次流水中未检索到同名记录。",
            "impact_scope": "暂挂于『待对账回款』，要求坐席补充 12 位银联检索号后再行认领。",
        },
        {
            "recon_id": "REC-20261024-05",
            "case_id": cases[6]["case_id"],
            "project_id": "PRJ-JSB-202610",
            "project_name": "江苏银行·个贷M3委外专案",
            "debtor_name": cases[6]["debtor_name"],
            "client_payment_ref": "JSB-PAY-20261024-7710",
            "internal_reg_ref": "REG-20261024-0150",
            "client_amount": 24500.00,
            "internal_amount": 24500.00,
            "diff_amount": 0.00,
            "client_pay_time": "2026-10-24 15:10",
            "internal_reg_time": "2026-10-24 15:18",
            "collector_name": "李娜",
            "category": "自动对齐",
            "status": "已对齐生效",
            "evidence_note": "案件编号、金额、时间窗完全一致，系统自动完成核销并计入有效实收。",
            "impact_scope": "已计入江苏银行 10 月正式核算实收。",
        },
        {
            "recon_id": "REC-20261024-06",
            "case_id": cases[7]["case_id"],
            "project_id": "PRJ-PAPH-202610",
            "project_name": "平安普惠·车贷逾期专项",
            "debtor_name": cases[7]["debtor_name"],
            "client_payment_ref": "PAPH-PAY-20261024-6602",
            "internal_reg_ref": "REG-20261024-0211",
            "client_amount": 32000.00,
            "internal_amount": 32000.00,
            "diff_amount": 0.00,
            "client_pay_time": "2026-10-24 11:30",
            "internal_reg_time": "2026-10-24 11:45",
            "collector_name": "宋佳",
            "category": "自动对齐",
            "status": "已对齐生效",
            "evidence_note": "双向流水要素完全匹配，自动核销通过。",
            "impact_scope": "已计入平安普惠正式核算实收。",
        },
    ]

    # 7. 风险监测与闭环跟进清单（关联对账异常、质检高危、清洗冲突与报表波动）
    risk_items: List[Dict[str, Any]] = [
        {
            "risk_id": "RSK-20261025-01",
            "project_id": "PRJ-JSB-202610",
            "project_name": "江苏银行·个贷M3委外专案",
            "source_module": "质检合规触发",
            "risk_title": "坐席张伟外呼录音疑似使用『移交经侦/冻结社保』施压措辞",
            "risk_level": "高风险",
            "trigger_basis": "合规质检单 CMP-20261025-01 命中银行个贷一类禁语红线",
            "related_ref": "CMP-20261025-01 / 案件 JSB-202610-0001",
            "assignee": "许静（合规主管）",
            "created_at": "2026-10-25 10:25",
            "deadline": "2026-10-25 16:00",
            "status": "待处理",
            "action_log": "系统已自动暂停该案件外呼权限，等待合规主管人工复核录音并出具处置意见。",
        },
        {
            "risk_id": "RSK-20261025-02",
            "project_id": "PRJ-JSB-202610",
            "project_name": "江苏银行·个贷M3委外专案",
            "source_module": "对账核算异常",
            "risk_title": "江苏银行专案发现 15,000 元跨渠道重复报单（差额 -15,000 元）",
            "risk_level": "高风险",
            "trigger_basis": "对账单 REC-20261025-01 内部台账总额为甲方实际到账的 200%",
            "related_ref": "REC-20261025-01 / 坐席 王强",
            "assignee": "孙洁（财务核算专员）",
            "created_at": "2026-10-25 09:50",
            "deadline": "2026-10-25 17:00",
            "status": "核查跟进中",
            "action_log": "已锁定江苏银行 10 月 25 日终版日报发布开关，待财务完成重复记录冲销后解锁。",
        },
        {
            "risk_id": "RSK-20261025-03",
            "project_id": "PRJ-PAPH-202610",
            "project_name": "平安普惠·车贷逾期专项",
            "source_module": "多源清洗冲突",
            "risk_title": "企微临时停催名单中有 2 户缺失车架号，存在误呼风险",
            "risk_level": "中风险",
            "trigger_basis": "入库批次 BAT-20261025-03 存在关键主键缺失",
            "related_ref": "BAT-20261025-03 / 平安普惠",
            "assignee": "林涛（高级主管）",
            "created_at": "2026-10-25 11:10",
            "deadline": "2026-10-25 15:00",
            "status": "待处理",
            "action_log": "系统已根据姓名+手机号预冻结疑似关联案件 PA-CD-992045，待主管确认。",
        },
        {
            "risk_id": "RSK-20261024-04",
            "project_id": "PRJ-ZLJR-202610",
            "project_name": "招联金融·信用卡账龄包",
            "source_module": "质检合规触发",
            "risk_title": "信用卡快流组 21:16 超时段外呼违规整改闭环",
            "risk_level": "中风险",
            "trigger_basis": "合规质检单 CMP-20261024-04 确认晚间超时外呼",
            "related_ref": "CMP-20261024-04 / 坐席 何宇",
            "assignee": "赵雪（运营主管）",
            "created_at": "2026-10-24 21:30",
            "deadline": "2026-10-25 12:00",
            "status": "已闭环归档",
            "action_log": "已在呼叫网关配置 20:55 自动软锁策略，并完成当班坐席合规约谈。",
        },
    ]

    # 8. 经营报表与发布中心（明确区分『过程参考阶段(对账前)』与『已核算终版(对账后)』，支持双口径切换）
    reports: List[Dict[str, Any]] = [
        {
            "report_id": "RPT-20261025-01",
            "report_name": "江苏银行·个贷M3专案 10月25日经营日报",
            "report_type": "日报",
            "project_id": "PRJ-JSB-202610",
            "project_name": "江苏银行·个贷M3委外专案",
            "period": "2026-10-25",
            "caliber_code": "principal_ratio",
            "caliber_label": "实收回款 / 委案本金",
            "stage_status": "过程参考阶段(对账前)",
            "total_cases": 412,
            "principal_sum": 14850000.00,
            "total_debt_sum": 16920000.00,
            "confirmed_repaid_sum": 1820000.00,
            "pending_repaid_sum": 145000.00,
            "publish_status": "存在未决差异阻断",
            "publisher": "待发布（需先处理 REC-20261025-01）",
            "published_at": "—",
            "formula_desc": "当前项目默认按【委案本金口径】核算：已确认回款 182.00万 ÷ 委案本金 1,485.00万 = 12.26%（另有 14.50万待对账回款不计入正式回款率）。",
        },
        {
            "report_id": "RPT-20261025-02",
            "report_name": "海尔消费金融·M2大额批次 第43周经营周报",
            "report_type": "周报",
            "project_id": "PRJ-HECF-202610",
            "project_name": "海尔消费金融·M2大额批次",
            "period": "2026-W43",
            "caliber_code": "total_amount_ratio",
            "caliber_label": "实收回款 / 委案总金额(含息费)",
            "stage_status": "过程参考阶段(对账前)",
            "total_cases": 380,
            "principal_sum": 9600000.00,
            "total_debt_sum": 11250000.00,
            "confirmed_repaid_sum": 1598000.00,
            "pending_repaid_sum": 82000.00,
            "publish_status": "待主管审核",
            "publisher": "陈建国（项目经理）",
            "published_at": "—",
            "formula_desc": "当前项目默认按【委案总金额(含息费)口径】核算：已确认回款 159.80万 ÷ 委案总额 1,125.00万 = 14.20%（若切换为本金口径则为 16.65%）。",
        },
        {
            "report_id": "RPT-20261024-03",
            "report_name": "平安普惠·车贷专项 10月甲方结算对账单",
            "report_type": "资方对账单",
            "project_id": "PRJ-PAPH-202610",
            "project_name": "平安普惠·车贷逾期专项",
            "period": "2026-10 (截至24日)",
            "caliber_code": "principal_ratio",
            "caliber_label": "实收回款 / 委案本金",
            "stage_status": "已核算终版(对账后)",
            "total_cases": 215,
            "principal_sum": 18400000.00,
            "total_debt_sum": 20800000.00,
            "confirmed_repaid_sum": 3128000.00,
            "pending_repaid_sum": 18000.00,
            "publish_status": "已授权发布",
            "publisher": "孙洁（财务复核） / 林涛（签发）",
            "published_at": "2026-10-24 18:30",
            "formula_desc": "已完成双向流水核销，按【委案本金口径】核算终版回款率 = 312.80万 ÷ 1,840.00万 = 17.00%。",
        },
        {
            "report_id": "RPT-20261024-04",
            "report_name": "招联金融·信用卡账龄包 10月坐席业绩排名表",
            "report_type": "坐席业绩排名表",
            "project_id": "PRJ-ZLJR-202610",
            "project_name": "招联金融·信用卡账龄包",
            "period": "2026-10",
            "caliber_code": "total_amount_ratio",
            "caliber_label": "实收回款 / 委案总金额(含息费)",
            "stage_status": "已核算终版(对账后)",
            "total_cases": 620,
            "principal_sum": 7450000.00,
            "total_debt_sum": 8900000.00,
            "confirmed_repaid_sum": 1157000.00,
            "pending_repaid_sum": 26400.00,
            "publish_status": "已授权发布",
            "publisher": "赵雪（运营主管）",
            "published_at": "2026-10-24 19:00",
            "formula_desc": "仅将『已对齐生效』的甲方银行实收计入坐席个人提成基数，杜绝未到账截图提前计提。",
        },
        {
            "report_id": "RPT-20261025-05",
            "report_name": "全中心 2026年10月经营总览月报（汇总版）",
            "report_type": "月报",
            "project_id": "ALL",
            "project_name": "全部获准项目汇总",
            "period": "2026-10",
            "caliber_code": "principal_ratio",
            "caliber_label": "实收回款 / 委案本金",
            "stage_status": "过程参考阶段(对账前)",
            "total_cases": 1627,
            "principal_sum": 50300000.00,
            "total_debt_sum": 57870000.00,
            "confirmed_repaid_sum": 7703000.00,
            "pending_repaid_sum": 271400.00,
            "publish_status": "待主管审核",
            "publisher": "周敏（运营中心）",
            "published_at": "—",
            "formula_desc": "跨项目汇总月报默认统一折算为【委案本金口径】进行同基准横向对比，支持一键切换查看委案总额口径。",
        },
        {
            "report_id": "RPT-20261025-06",
            "report_name": "全中心 10月外呼与企微合规质检留痕表",
            "report_type": "合规质检留痕表",
            "project_id": "ALL",
            "project_name": "全部获准项目汇总",
            "period": "2026-10",
            "caliber_code": "principal_ratio",
            "caliber_label": "合规抽检覆盖率 100%",
            "stage_status": "已核算终版(对账后)",
            "total_cases": 1627,
            "principal_sum": 50300000.00,
            "total_debt_sum": 57870000.00,
            "confirmed_repaid_sum": 7703000.00,
            "pending_repaid_sum": 0.00,
            "publish_status": "已授权发布",
            "publisher": "许静（合规主管）",
            "published_at": "2026-10-25 08:30",
            "formula_desc": "完整记录 AI 文本初筛、人工复核结论、误报剔除原因与违规闭环动作，满足甲方飞行检查要求。",
        },
    ]

    # 9. 历史数据留存与跨期同口径重算归档表
    historical_archives: List[Dict[str, Any]] = [
        {
            "archive_id": "ARC-202607-JSB",
            "project_id": "PRJ-JSB-202610",
            "project_name": "江苏银行·个贷M3委外专案",
            "period_month": "2026-07",
            "rule_version": "RULE-JSB-v1.8 (旧版按委案总额口径)",
            "caliber_used": "实收回款 / 委案总金额(含息费)",
            "cases_count": 390,
            "principal_total": 13500000.00,
            "total_debt_total": 15600000.00,
            "recovered_total": 1591200.00,
            "raw_recovery_rate": 10.20,
            "recalculated_rate_principal": 11.79,
            "recalculated_rate_total": 10.20,
            "comparability_note": "2026年7月原始归档采用【委案总金额】作分母(10.20%)；按现行 v2.4【委案本金口径】重算后实际为 11.79%，与本月(12.26%)具备直接可比性。",
            "archived_at": "2026-08-03 18:00",
        },
        {
            "archive_id": "ARC-202608-JSB",
            "project_id": "PRJ-JSB-202610",
            "project_name": "江苏银行·个贷M3委外专案",
            "period_month": "2026-08",
            "rule_version": "RULE-JSB-v2.0 (切换为委案本金口径)",
            "caliber_used": "实收回款 / 委案本金",
            "cases_count": 405,
            "principal_total": 14100000.00,
            "total_debt_total": 16150000.00,
            "recovered_total": 1692000.00,
            "raw_recovery_rate": 12.00,
            "recalculated_rate_principal": 12.00,
            "recalculated_rate_total": 10.48,
            "comparability_note": "自 2026年8月起正式切换为【委案本金口径】，支持向后还原总额口径以供甲方年度汇总。",
            "archived_at": "2026-09-02 17:30",
        },
        {
            "archive_id": "ARC-202609-JSB",
            "project_id": "PRJ-JSB-202610",
            "project_name": "江苏银行·个贷M3委外专案",
            "period_month": "2026-09",
            "rule_version": "RULE-JSB-v2.4 (现行标准版)",
            "caliber_used": "实收回款 / 委案本金",
            "cases_count": 410,
            "principal_total": 14500000.00,
            "total_debt_total": 16580000.00,
            "recovered_total": 1754500.00,
            "raw_recovery_rate": 12.10,
            "recalculated_rate_principal": 12.10,
            "recalculated_rate_total": 10.58,
            "comparability_note": "口径与现行版本一致，本金回款率环比提升 0.10 个百分点。",
            "archived_at": "2026-10-03 16:00",
        },
        {
            "archive_id": "ARC-202609-HECF",
            "project_id": "PRJ-HECF-202610",
            "project_name": "海尔消费金融·M2大额批次",
            "period_month": "2026-09",
            "rule_version": "RULE-HECF-v2.1 (现行总额口径)",
            "caliber_used": "实收回款 / 委案总金额(含息费)",
            "cases_count": 365,
            "principal_total": 9100000.00,
            "total_debt_total": 10680000.00,
            "recovered_total": 1473840.00,
            "raw_recovery_rate": 13.80,
            "recalculated_rate_principal": 16.20,
            "recalculated_rate_total": 13.80,
            "comparability_note": "支持在总额口径(13.80%)与本金口径(16.20%)之间双向穿透对比。",
            "archived_at": "2026-10-04 15:20",
        },
    ]

    # 10. 尽调资料历史匹配与报告整理表（严格遵循需求边界：区分准确命中、多候选待核、未命中/缺项，不扩展为资产包投资评估）
    due_diligence_tasks: List[Dict[str, Any]] = [
        {
            "dd_id": "DD-20261024-01",
            "package_name": "江苏银行_10月第4批补充尽调资料清单（2,000户）",
            "project_id": "PRJ-JSB-202610",
            "client_institution": "江苏银行消费金融部",
            "upload_date": "2026-10-24",
            "sample_count": 2000,
            "principal_sum": 72000000.00,
            "exact_hit_count": 1640,
            "multi_candidate_count": 18,
            "unmatched_count": 342,
            "matched_history_count": 1640,
            "hit_rate": "82.0%",
            "avg_overdue_days": 98,
            "main_cities": "南京(34%)、苏州(28%)、无锡(19%)",
            "original_fields": "借据号、客户姓名、委案本金、逾期天数（来自甲方原始尽调表）",
            "supplemented_fields": "历史最近还款日、历史投诉停催标记、曾用紧急联系人状态（来自2026Q3历史档案库准确命中补充）",
            "missing_pending_fields": "18户同名同姓记录存在多候选冲突待人工核实身份证后6位；342户首次委案无历史记录（已按规范留空，严禁拼接编造）",
            "handoff_status": "存在18户多候选冲突待核",
            "benchmark_recovery_rate": "准确命中 1,640 户 / 多候选待核 18 户 / 未命中 342 户",
            "estimated_recovery_range": "待人工核销 18 户冲突后可转交对账",
            "recommended_commission_tier": "原始字段与历史补充字段已分层标注来源",
            "status": "待核实多候选冲突",
            "summary_conclusion": "已完成与本中心存量历史库关联比对：1,640户通过『借据号+证件号后6位』准确命中并自动补齐历史回款与停催标记；18户仅姓名与城市相同触发『多候选待核』拦截；342户未命中记录已严格保持空白未拼接，待核实18户冲突后即可满足转交对账及下一环节处理条件。",
        },
        {
            "dd_id": "DD-20261022-02",
            "package_name": "招联金融_华东区信用卡协查尽调资料包（1,500户）",
            "project_id": "PRJ-ZLJR-202610",
            "client_institution": "招联消费金融有限公司",
            "upload_date": "2026-10-22",
            "sample_count": 1500,
            "principal_sum": 28500000.00,
            "exact_hit_count": 930,
            "multi_candidate_count": 0,
            "unmatched_count": 570,
            "matched_history_count": 930,
            "hit_rate": "62.0%",
            "avg_overdue_days": 165,
            "main_cities": "徐州(31%)、连云港(25%)、宿迁(22%)",
            "original_fields": "卡号脱敏串、持卡人姓名、账单本金、账龄阶段（来自甲方原始尽调表）",
            "supplemented_fields": "历史外呼接通状态、历史分期协议履约记录、争议账单核查结论（来自历史归档库准确命中补充）",
            "missing_pending_fields": "570户未命中历史库（已标注『未命中历史档案』，无权限跨项目调阅非招联专案数据）",
            "handoff_status": "已满足转交对账与分案条件",
            "benchmark_recovery_rate": "准确命中 930 户 / 多候选待核 0 户 / 未命中 570 户",
            "estimated_recovery_range": "已满足转交下一环节条件",
            "recommended_commission_tier": "全部补充字段均附带历史归档批次号留痕",
            "status": "已完成整理可流转",
            "summary_conclusion": "930户准确命中本专案历史档案并补充历史履约状态；0户多候选冲突；570户未命中或跨专案无权限记录已如实标注缺项原因，整理报告已满足转交下一环节条件。",
        },
        {
            "dd_id": "DD-20261025-03",
            "package_name": "海尔消金_11月预委案尽调核对资料表（800户）",
            "project_id": "PRJ-HECF-202610",
            "client_institution": "海尔消费金融有限公司",
            "upload_date": "2026-10-25",
            "sample_count": 800,
            "principal_sum": 21600000.00,
            "exact_hit_count": 692,
            "multi_candidate_count": 6,
            "unmatched_count": 102,
            "matched_history_count": 692,
            "hit_rate": "86.5%",
            "avg_overdue_days": 62,
            "main_cities": "杭州(30%)、南京(26%)、苏州(24%)",
            "original_fields": "订单号、借款人姓名、剩余本金、综合息费（来自甲方原始尽调表）",
            "supplemented_fields": "历史部分回款流水号、历史减免批文编号（来自本中心历史对账库准确命中补充）",
            "missing_pending_fields": "6户存在同一手机号关联多笔历史订单待人工甄别；12户原始表缺失息费明细待甲方补传",
            "handoff_status": "存在6户多候选及12户缺项待核",
            "benchmark_recovery_rate": "准确命中 692 户 / 多候选待核 6 户 / 未命中 102 户",
            "estimated_recovery_range": "待补齐12户息费明细后可流转",
            "recommended_commission_tier": "已隔离原始尽调信息与历史库补充信息",
            "status": "待核实多候选冲突",
            "summary_conclusion": "692户已完成历史流水准确关联；6户多候选记录已锁定自动合并等待人工甄别；同时标注了12户原始资料缺失息费明细，确保不带病流入对账环节。",
        },
    ]

    # 11. 规则版本配置与数据修正留痕日志表
    rule_configs: List[Dict[str, Any]] = [
        {
            "config_id": "CFG-01",
            "project_id": "PRJ-JSB-202610",
            "project_name": "江苏银行·个贷M3委外专案",
            "config_category": "主键去重规则",
            "rule_name": "江苏银行案件唯一性复合主键",
            "rule_expression": "UNIQUE_KEY = CONCAT(TRIM(case_no), '_', RIGHT(TRIM(id_card), 6))",
            "version": "v2.4",
            "effective_date": "2026-10-01",
            "updated_by": "周敏（运营主管）",
            "status": "生效中",
            "change_reason": "解决单靠借款人姓名重名导致的误合并问题，强制保留借据号前导零。",
        },
        {
            "config_id": "CFG-02",
            "project_id": "PRJ-HECF-202610",
            "project_name": "海尔消费金融·M2大额批次",
            "config_category": "同名异义字段映射",
            "rule_name": "业务员台账『回款金额』隔离保护规则",
            "rule_expression": "IF source='业务员日常跟进' THEN MAP('回款金额' -> 'pending_reconcile_amount')",
            "version": "v1.9",
            "effective_date": "2026-09-15",
            "updated_by": "孙洁（财务核算专员）",
            "status": "生效中",
            "change_reason": "防止坐席手工填报的待确认回款直接污染财务已对账实收字段。",
        },
        {
            "config_id": "CFG-03",
            "project_id": "PRJ-PAPH-202610",
            "project_name": "平安普惠·车贷逾期专项",
            "config_category": "准入硬性阻断规则",
            "rule_name": "涉诉冻结与企微停催实时拦截",
            "rule_expression": "BLOCK_ASSIGNMENT IF tag IN ('司法冻结', '投诉核查停催', '死亡/重疾免催')",
            "version": "v1.8",
            "effective_date": "2026-10-10",
            "updated_by": "许静（合规主管）",
            "status": "生效中",
            "change_reason": "打通企微/邮件临时停催通知单，入库即自动冻结分案资格。",
        },
        {
            "config_id": "CFG-04",
            "project_id": "PRJ-JSB-202610",
            "project_name": "江苏银行·个贷M3委外专案",
            "config_category": "报表回款率口径",
            "rule_name": "委案本金基准回款率公式",
            "rule_expression": "RECOVERY_RATE = SUM(confirmed_repaid_amount) / SUM(principal_amount)",
            "version": "v2.4",
            "effective_date": "2026-08-01",
            "updated_by": "周敏（运营主管）",
            "status": "生效中",
            "change_reason": "对齐江苏银行消费金融部 2026 下半年最新委外考核办法。",
        },
        {
            "config_id": "CFG-05",
            "project_id": "PRJ-HECF-202610",
            "project_name": "海尔消费金融·M2大额批次",
            "config_category": "对账时间窗容差",
            "rule_name": "T+1 跨期网银清算自动对齐规则",
            "rule_expression": "MATCH_WINDOW = ABS(client_pay_date - internal_reg_date) <= 1 DAY AND amount_diff == 0",
            "version": "v2.1",
            "effective_date": "2026-09-20",
            "updated_by": "孙洁（财务核算专员）",
            "status": "生效中",
            "change_reason": "消除晚间 22:00 后客户网银还款在次日银行清算造成的虚假对账差异。",
        },
    ]

    # 12. 角色与权限矩阵（真实控制界面按钮与数据可见范围）
    roles: List[Dict[str, Any]] = [
        {
            "role_id": "admin",
            "role_name": "数据中心管理员",
            "user_name": "张建华（数据中心负责人）",
            "permissions": ["all"],
            "scope_desc": "拥有全项目数据视野、清洗入库审批、分案定稿、对账裁定、报表签发与规则版本配置权限。",
        },
        {
            "role_id": "ops_manager",
            "role_name": "项目运营主管",
            "user_name": "周敏（运营中心主管）",
            "permissions": ["ingest_confirm", "assign_confirm", "report_publish", "dd_evaluate"],
            "scope_desc": "负责多源资料入库确认、准入分案策略微调、过程/终版经营报表审核发布与尽调估值。",
        },
        {
            "role_id": "finance_specialist",
            "role_name": "财务核算专员",
            "user_name": "孙洁（财务对账组）",
            "permissions": ["reconcile_resolve", "report_verify"],
            "scope_desc": "专注甲方回款单与内部催收台账双向对账、跨期/重算差异裁定，无权修改分案策略。",
        },
        {
            "role_id": "compliance_officer",
            "role_name": "合规复核专员",
            "user_name": "许静（合规质检组）",
            "permissions": ["compliance_review", "risk_close"],
            "scope_desc": "负责外呼录音转写与企微文本疑点复核、违规判定与风险跟进闭环。",
        },
        {
            "role_id": "collector_agent",
            "role_name": "一线催收坐席（王强）",
            "user_name": "王强（华东一组坐席）",
            "permissions": ["view_own_cases"],
            "scope_desc": "仅限查看分配给本人名下的案件明细与个人合规/回款进度，禁止导出全量数据或修改规则。",
        },
    ]

    return {
        "meta": {
            "client_name": client_name,
            "system_title": f"{client_name} · 一期数据中心工作台",
            "system_subtitle": "多源资料入库清洗 · 准入分案 · 文本合规复核 · 双向对账核算 · 多口径报表中心",
            "industry": "collection-datacenter",
            "schema_version": "3.0.0",
            "generated_at": "2026-10-25 14:30:00",
            "record_count": len(cases),
        },
        "projects": projects,
        "ingestion_batches": ingestion_batches,
        "collectors": collectors,
        "cases": cases,
        "compliance_reviews": compliance_reviews,
        "reconciliations": reconciliations,
        "risk_items": risk_items,
        "reports": reports,
        "historical_archives": historical_archives,
        "due_diligence_tasks": due_diligence_tasks,
        "rule_configs": rule_configs,
        "roles": roles,
    }


def _build_generic_enterprise_dataset(client_name: str, industry: str, rows: int) -> Dict[str, Any]:
    """为其他行业（跨境电商、云成本治理、游戏发行）提供同等结构完整度的无噪音业务数据集"""
    base = _build_collection_datacenter_dataset(client_name, rows)
    industry_titles = {
        "ecommerce": f"{client_name} · 全球跨境经营数据中心",
        "cloud-finops": f"{client_name} · 多云财务核算与成本治理中心",
        "gaming": f"{client_name} · 全球发行买量与归因数据中心",
    }
    base["meta"]["industry"] = industry
    base["meta"]["system_title"] = industry_titles.get(industry, f"{client_name} · 企业级数据中心工作台")
    return base


def generate_dataset(client_name: str, industry: str, rows: int = 40) -> Dict[str, Any]:
    """对外统一调用的数据集生成入口"""
    if industry == "collection-datacenter":
        return _build_collection_datacenter_dataset(client_name, rows)
    return _build_generic_enterprise_dataset(client_name, industry, rows)


def write_outputs(payload: Dict[str, Any], json_path: Path, js_path: Path | None = None) -> None:
    """将生成的数据集写入 JSON 与前端离线脚本文件"""
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_text = json.dumps(payload, ensure_ascii=False, indent=2)
    json_path.write_text(json_text, encoding="utf-8")

    if js_path is not None:
        js_path.parent.mkdir(parents=True, exist_ok=True)
        js_content = (
            "// 自动生成的客户业务种子数据（支持 file:// 与 http:// 双模式直接加载，零外部请求依赖）\n"
            f"window.__DEMO_SEED_DATA__ = {json_text};\n"
        )
        js_path.write_text(js_content, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="生成真实、无噪音的客户演示业务种子数据 (v3.0.0)")
    parser.add_argument("--prd", default="", help="可选：需求说明书文档路径（自动提取客户名与行业模型）")
    parser.add_argument("--client", default="", help="客户名称，例如：测试企业（若传入 --prd 可自动识别）")
    parser.add_argument(
        "--industry",
        default="",
        choices=["", "collection-datacenter", "ecommerce", "cloud-finops", "gaming"],
        help="所属行业数据模型模板",
    )
    parser.add_argument("--rows", type=int, default=40, help="核心案件/业务明细记录条数（默认 40）")
    parser.add_argument("--output", required=True, help="输出 JSON 文件路径 (如 seed_data.json)")
    parser.add_argument("--js-output", default="", help="可选：输出挂载至 window.__DEMO_SEED_DATA__ 的 JS 文件路径")

    args = parser.parse_args()
    client_name = args.client.strip()
    industry = args.industry.strip()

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

    payload = generate_dataset(client_name, industry, args.rows)
    json_path = Path(args.output)
    js_path = Path(args.js_output) if args.js_output else None
    write_outputs(payload, json_path, js_path)
    print(f"[OK] 已生成客户业务种子数据：{json_path}（客户：{client_name}，行业：{industry}，共 {len(payload['cases'])} 条核心案件记录）")


if __name__ == "__main__":
    main()
