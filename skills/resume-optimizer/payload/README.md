# 简历整理优化助手

Open SeaWork 技能包：**双路径**简历助手——没有简历的用户通过分轮问答从零撰写；已有简历的（粘贴文本或上传 PDF/DOCX/MD）解析→诊断→STAR 量化改写→按 JD 定制。附简历质量静态检查脚本。

## 双路径设计

| 路径 | 入口 | 流程 |
|---|---|---|
| A 有简历 | 粘贴文本 / 上传文件 | 解析 → 静态检查 → 诊断报告 → 改写 → 回填迭代 |
| B 从零写 | 「不会写简历 / 没有简历」 | 分 2-3 轮采集问卷（定位→挖经历→补材料）→ 组稿 → 回填迭代 |

## 结构

```
resume-optimizer/
├── SKILL.md                    # 技能定义（六步流程：输入→解析→静态检查→诊断→改写→迭代）
├── references/
│   └── resume-guide.md         # 模块顺序规则、STAR 改写公式、动词库、量化提示词、JD 匹配法、红线
├── scripts/
│   └── resume_check.py         # 简历质量检查（模糊职责/缺量化/弱动词/敏感信息/缺日期/篇幅/套话）
├── templates/
│   └── resume-template.md      # 简历输出模板（含自查清单）
└── README.md
```

## 上架步骤

1. `category` 当前为 `office`，以提交页可选类目为准。
2. 打 zip：`cd .. && zip -r resume-optimizer.zip resume-optimizer`。
3. 上传 open.workbuddy.cn 开发者后台提审。

## 核心卖点

- 支持上传 PDF/DOCX 简历文件，不只处理粘贴文本。
- 绝不虚构：缺数据标注「建议补充」让用户回填，不做编造式美化。
- 隐私保护：自动识别身份证号等敏感信息并移除。

## 本地验证

```bash
cat > /tmp/resume-bad.md <<'EOF'
# 张三 — 前端工程师

## 工作经历

### 某公司 · 前端工程师
- 负责公司官网的开发和维护
- 参与移动端项目
- 协助测试团队定位问题

## 自我评价
- 吃苦耐劳，沟通能力强，抗压能力强

身份证号：440301199001011234
EOF
python3 scripts/resume_check.py /tmp/resume-bad.md   # 预期 problem: P1 弱职责句 + P4 敏感信息
```
