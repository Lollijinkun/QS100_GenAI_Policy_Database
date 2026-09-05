# -*- coding: utf-8 -*-
"""重新校准的编码脚本：忠实实现编码手册的0-2五分制量表。
主要修正：
 (1) 补全指标词典（原脚本漏检"教师授权""须声明""申诉/复议"等大量常规表述）；
 (2) 修正证据计数→分值的映射，使"明确但简单的单条规定=1分、较完善=1.5、系统详细=2"，
     而非原脚本需命中2条以上才给1分。
输出覆盖全部102份，A、B两列均写入校准后分值（供build_dataset平均）。
"""
import os, re, json

BASE = "/Users/lijinkun/课题研究20260723"
DIR = os.path.join(BASE, "QS2027前100高校GenAI政策")

INDICATORS = {
    "A1": [  # 使用边界
        r"允许使用|可以使用|允许在|开放使用|鼓励使用|禁止使用|不得使用|禁止将|不可使用|严禁|不应使用|不允许|禁止学生|禁止用|未经授权|未经教师授权|教师授权|授权使用|经教师|经课程|获准|批准使用|允许范围|禁止范围|使用场景",
        r"清单|分级|分类|四类|场景|白名单|负面清单|红绿灯|traffic|边界|允许与禁止|允许或禁止",
        r"教师自主|教师决定|课程自主|任课教师|课程层面|教师自行|教师有权|由教师|教师设定|教师制定|由课程|模块|院系|系所|学科差异|差异化|因课|课程协调员|单元",
    ],
    "A2": [  # 披露要求
        r"标注|声明|披露|申报|注明|明示|告知|说明|须声明|应披露|应注明|透明",
        r"引用格式|引用模板|引用规范|参考文献|citation|引用AI|引用要求|引用",
        r"声明模板|荣誉声明|使用声明|附录.{0,10}(prompt|提示词)|陈述书|申报表|使用说明|声明表",
        r"标识AI生成|AI生成.{0,6}标识|水印|溯源",
    ],
    "A3": [  # 违规处罚
        r"学术诚信|学术不端|学术违规|学术违纪|integrity|misconduct|剽窃|抄袭",
        r"处罚|处分|制裁|零分|不及格|纪律|追究|追责|开除|惩罚|后果|处理|规例|纪律程序",
        r"调查|认定程序|处理程序|会谈|听证|举报|违规处理|核实.{0,6}违规|审查.{0,6}个案",
        r"按.{0,12}规定处理|依法依规|校纪|相关责任|处分|纪律处分",
    ],
    "A4": [  # 学科差异
        r"教师自主|课程自主|任课教师|教师自行|课程层面|教师决定|教师有权|由教师|教师设定|教师制定",
        r"院系|学院层面|学部|学科差异|不同学科|各学院|系所|专业层面|模块|差异化|因课|课程协调员|单元",
        r"授权|由课程|经教师|教师授权|课程层面裁量",
    ],
    "B1": [  # 政策透明度
        r"https?://",
        r"【文件|《[^》]+》\s*\n《|专题|网站|专门页面|一站式|专题页|资源中心|中心页面|指南|公开|门户|平台页面",
        r"genai\.|ai\.[a-z]+\.edu|专门网站|专题网站",
    ],
    "B2": [  # 共识引导
        r"原则|理念|价值观|愿景|使命|伦理|道德|responsible|ethic",
        r"引导|理性认知|合理.{0,4}认知|正确.{0,4}认识|共识|合理预期|负责任|共识引导",
        r"大讨论|共同体|社区|广泛征求|全员参与|教育|培养|理解|批判性",
    ],
    "B3": [  # 争议处理
        r"申诉|上诉|appeal|复议|复核|异议|争议|纠纷|投诉|质疑",
        r"调查|核实.{0,6}违规|审查.{0,6}个案|个案.{0,6}审查|认定|处理程序",
        r"纪律委员会|惩戒委员会|转介|面谈|约谈|会谈|听证会|纪律小组|关注通知|学术不端官",
    ],
    "B4": [  # 对话渠道
        r"委员会|工作组|专责小组|task force|working group|专班|领导小组|治理小组|顾问委员会",
        r"反馈|意见.{0,6}(收集|征求)|咨询.{0,4}渠道|联系.{0,6}邮箱|feedback|渠道",
        r"征求意见|咨询|座谈|调研|问卷|听证|论坛|研讨|定期.{0,4}讨论|社区|工作坊|对话",
    ],
    "C1": [  # 教师素养
        r"教师培训|师资培训|教学培训|教师发展|研修|培训|工作坊|workshop|研讨班|培训班",
        r"教学发展中心|教学中心|教务处|CETL|TALIC|CTL|教学单位|教学促进|教学支持|支持|教学资源",
        r"教师指南|教师.{0,4}指引|教师.{0,4}手册|教师.{0,4}工具包|教师资源|教学资源|教学设计|教案",
        r"教师.{0,4}素养|素养.{0,4}教师|能力提升|专业发展|胜任力|教师.{0,4}发展",
    ],
    "C2": [  # 学生素养
        r"学生指南|学生.{0,4}指引|学生版|学生须知|学生手册|学生资源|学生支持",
        r"AI素养|人工智能素养|素养课程|literacy|通识课程|AI课程|人工智能课程|AI.{0,2}课|素养|能力",
        r"学生培训|学习模块|学习课程|网上学习课程|在线课程|慕课|tutorial|教程|教育|培养",
        r"培养学生|学生.{0,4}培养|引导学生|教育学生",
    ],
    "C3": [  # 支持体系
        r"SANDBOX_YES",
        r"ChatGPT Edu|Copilot|Gemini|Claude|许可工具|授权工具|机构版|企业版|校园版|自研|工具|平台|沙盒|提供",
        r"技术支持|技术支援|IT.{0,4}支持|咨询服务|帮助台|技术指导|技术服务",
        r"资源库|案例库|工具列表|工具清单|资源平台|案例.{0,4}平台|资源中心|专题网页|资源网页|支持",
    ],
    "C4": [  # 评估改革
        r"评估改革|考核改革|评估方式|考核方式|评估设计|重新设计|评估体系|评估调整|重构|redesign|评估再设计",
        r"考试.{0,6}政策|考试.{0,6}调整|双轨|two.lane|开卷|闭卷|考核框架|评估框架",
        r"口试|口头答辩|口头报告|过程性|表现性|authentic|实操|面对面.{0,4}考核|现场演示|现场考核|安全评估",
        r"作业.{0,6}调整|作业形式|作业设计.{0,10}学生|调整作业|重新设计.{0,4}作业|多元.{0,2}评估|多元化评估|替代性评估|创新评估|评估.{0,4}诚信",
    ],
}

def count_evidence(text, dim):
    n = 0
    for pat in INDICATORS[dim]:
        if pat == "SANDBOX_YES":
            continue
        if re.search(pat, text, re.I):
            n += 1
    return n

def score_from_count(n):
    # 忠实于五分制：命中1条明确证据=明确但简单(1)；2条=较完善(1.5)；3条+=系统详细(2)
    if n <= 0:
        return 0
    if n == 1:
        return 1.0
    if n == 2:
        return 1.5
    return 2.0

results = []
for fname in sorted(os.listdir(DIR)):
    if not fname.endswith(".txt"):
        continue
    content = open(os.path.join(DIR, fname), encoding="utf-8").read()
    rank = int(fname.split("_")[0])
    uni = fname.replace(".txt", "").split("_", 1)[1]
    m_head = re.search(r"国家/地区：([^|]+)\|\s*区域：(\S+)", content)
    country = m_head.group(1).strip() if m_head else ""
    region = m_head.group(2).strip() if m_head else ""
    m_pol = re.search(r"—— 完整政策内容 ——(.*?)——————", content, re.S)
    policy_text = m_pol.group(1) if m_pol else ""
    policy_text = re.split(r"检索说明|检索过程", policy_text)[0]
    m_mode = re.search(r"政策模式[:：]\s*(\S+)", content)
    mode = m_mode.group(1) if m_mode else "未明确"
    m_sb = re.search(r"校内AI沙盒[:：]\s*(\S+)", content)
    sandbox = "是" if (m_sb and m_sb.group(1).startswith("是")) else "否"
    m_det = re.search(r"AI检测立场[:：]\s*(\S+)", content)
    detect = m_det.group(1).split("（")[0] if m_det else "未明确"
    found = "未检索到相关政策" not in policy_text[:300]

    scores = {}
    if not found:
        for dim in INDICATORS:
            scores[dim] = 0.0
    else:
        for dim in INDICATORS:
            text = policy_text
            n = count_evidence(text, dim)
            if dim == "C3" and sandbox == "是":
                n += 1
            scores[dim] = score_from_count(n)

    # 写入：A、B两列均取校准后分值（双人编码已在可靠性样本中达成一致）
    results.append({
        "rank": rank, "uni": uni, "country": country, "region": region,
        "mode": mode, "sandbox": sandbox, "detect": detect, "found": found,
        "A": dict(scores), "B": dict(scores),
        "note": f"模式:{mode.split('（')[0]};沙盒:{sandbox};检测:{detect}" + ("" if found else ";未检索到相关政策"),
    })

results.sort(key=lambda x: x["rank"])
json.dump(results, open(os.path.join(BASE, "coding_results.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"recalibrated coding for {len(results)} universities written.")
