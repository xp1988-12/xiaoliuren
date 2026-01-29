import os
import datetime
from typing import Dict, Tuple, List, Optional

# 2. 页面个性化（替换默认标题，适配小六壬工具）
try:
    import streamlit as st
    STREAMLIT_AVAILABLE = True
    # 1. 适配千帆平台的端口（必须读取环境变量 PORT）
    port = int(os.environ.get("PORT", 8501))
except ImportError:
    STREAMLIT_AVAILABLE = False
    st = None
    port = 8501

# ===================== 核心数据定义（保留原逻辑，新增命盘/神煞盘数据） =====================
BASE_PALACES = ["大安", "留连", "速喜", "赤口", "小吉", "空亡"]

SIX_GODS = {
    "大安": "青龙",
    "留连": "朱雀",
    "速喜": "六合",
    "赤口": "白虎",
    "小吉": "玄武",
    "空亡": "勾陈"
}

# 新增：江氏小六壬命盘六宫定义（固定顺序）
LIFE_PALACES = ["命宫", "兄弟宫", "妻财宫", "官鬼宫", "父母宫", "子孙宫"]

# 新增：命宫六神对应（江氏标准）
LIFE_SIX_GODS = {
    "命宫": "腾蛇",
    "兄弟宫": "勾陈",
    "妻财宫": "玄武",
    "官鬼宫": "青龙",
    "父母宫": "朱雀",
    "子孙宫": "白虎"
}

# 新增：神煞定义（江氏小六壬常用神煞，含地支对应、吉凶、含义）
SHEN_SHA = {
    "将星": {"地支": ["子", "午", "卯", "酉"], "吉凶": "吉", "含义": "主权力、地位、领导力，有掌权之象，适合公职、管理岗位"},
    "华盖": {"地支": ["辰", "戌", "丑", "未"], "吉凶": "平", "含义": "主艺术、智慧、宗教缘，利思考创作，忌孤独寡合"},
    "驿马": {"地支": ["申", "寅", "巳", "亥"], "吉凶": "平", "含义": "主变动、远行、迁移，利外出发展，忌奔波劳碌"},
    "桃花": {"地支": ["酉", "午", "卯", "子"], "吉凶": "平", "含义": "主感情、人缘、魅力，利社交婚恋，忌桃花泛滥"},
    "天医": {"地支": ["卯", "亥", "子", "午"], "吉凶": "吉", "含义": "主健康、医药、贵人相助，利治病求医，忌讳疾忌医"},
    "贵人": {"地支": ["丑", "未", "寅", "辰", "巳", "午", "申", "戌"], "吉凶": "吉", "含义": "主贵人扶持、逢凶化吉，利求助他人，忌依赖成性"},
    "禄神": {"地支": ["寅", "卯", "巳", "午", "申", "酉", "亥", "子"], "吉凶": "吉", "含义": "主福禄、财富、稳定收入，利事业发展，忌贪得无厌"},
    "羊刃": {"地支": ["卯", "寅", "午", "巳", "酉", "申", "子", "亥"], "吉凶": "凶", "含义": "主刚烈、竞争、风险，利突破创新，忌冲动鲁莽"},
    "文昌": {"地支": ["亥", "子", "寅", "卯", "巳", "午"], "吉凶": "吉", "含义": "主学业、文书、智慧，利考试升学，忌投机取巧"},
    "天喜": {"地支": ["戌", "辰", "丑", "未"], "吉凶": "吉", "含义": "主喜庆、喜事、吉祥，利婚恋生育，忌乐极生悲"},
    "劫煞": {"地支": ["巳", "寅", "亥", "申"], "吉凶": "凶", "含义": "主破财、争斗、意外，防小人陷害，忌冒险行事"},
    "灾煞": {"地支": ["子", "午", "卯", "酉"], "吉凶": "凶", "含义": "主灾祸、疾病、意外，防突发变故，忌疏忽大意"}
}

# 新增：地支与数字对应（用于计算）
ZHI_TO_NUM = {"子":1, "丑":2, "寅":3, "卯":4, "辰":5, "巳":6, "午":7, "未":8, "申":9, "酉":10, "戌":11, "亥":12}
NUM_TO_ZHI = {v:k for k,v in ZHI_TO_NUM.items()}

# 新增：命盘断语库
LIFE_PALACE_ANALYSIS = {
    "命宫": {
        "大安": "命宫大安，主一生安稳，性格平和，事业稳步发展，家庭和睦，无大起大落，忌缺乏进取",
        "留连": "命宫留连，主一生多波折，性格犹豫，易遇阻碍，需耐心应对，忌拖延耗损",
        "速喜": "命宫速喜，主一生多机遇，性格开朗，事业有成，易有意外之喜，忌急躁冒进",
        "赤口": "命宫赤口，主一生多挑战，性格刚强，易有口舌是非，需谨慎行事，忌强硬冲动",
        "小吉": "命宫小吉，主一生多贵人，性格温和，事业顺利，家庭美满，忌依赖他人",
        "空亡": "命宫空亡，主一生多迷茫，性格忠厚，需明确目标，忌空想妄为"
    },
    "兄弟宫": {
        "大安": "兄弟和睦，互相扶持，有贵人相助，家庭氛围好",
        "留连": "兄弟间易有矛盾，互相牵制，需主动沟通，化解隔阂",
        "速喜": "兄弟间多助力，事业上有合作机会，关系融洽",
        "赤口": "兄弟间易有争执，甚至反目，需保持距离，避免利益冲突",
        "小吉": "兄弟间多和睦，有共同兴趣，互相帮助，感情深厚",
        "空亡": "兄弟缘薄，多各自为政，需主动维护关系"
    },
    "妻财宫": {
        "大安": "财运稳定，婚姻美满，夫妻和睦，利守财",
        "留连": "财运起伏，婚姻多波折，需耐心经营，防破财",
        "速喜": "财运亨通，婚姻幸福，易有意外之财，忌挥霍",
        "赤口": "财运不佳，婚姻易有矛盾，防口舌是非，破财伤身",
        "小吉": "财运顺利，婚姻和睦，有贵人相助，利理财",
        "空亡": "财运一般，婚姻平淡，需主动争取，忌消极等待"
    },
    "官鬼宫": {
        "大安": "事业稳定，官运亨通，无小人作祟，稳步晋升",
        "留连": "事业多阻碍，官运不畅，易遇小人，需耐心等待时机",
        "速喜": "事业顺利，官运亨通，易有晋升机会，宜把握时机",
        "赤口": "事业多挑战，官运受阻，易有官司是非，需谨慎行事",
        "小吉": "事业顺利，官运亨通，有贵人相助，易有突破",
        "空亡": "事业平淡，官运不畅，需明确目标，主动进取"
    },
    "父母宫": {
        "大安": "父母安康，家庭和睦，长辈助力多，宜孝顺",
        "留连": "父母健康多忧，家庭多琐事，需耐心照顾，化解矛盾",
        "速喜": "父母安康，家庭幸福，易有喜事，宜珍惜",
        "赤口": "父母健康不佳，家庭易有矛盾，需谨慎处理，防意外",
        "小吉": "父母安康，家庭和睦，有贵人相助，宜感恩",
        "空亡": "父母缘薄，家庭平淡，需主动关心，忌疏远"
    },
    "子孙宫": {
        "大安": "子孙孝顺，家庭幸福，后代兴旺，宜培养",
        "留连": "子孙多波折，需耐心教育，防叛逆，化解矛盾",
        "速喜": "子孙聪明，家庭幸福，易有喜事，宜引导",
        "赤口": "子孙多挑战，易有意外，需严加管教，防灾祸",
        "小吉": "子孙孝顺，家庭和睦，有贵人相助，宜关爱",
        "空亡": "子孙缘薄，需主动付出，忌冷漠"
    }
}

# 保留原有数据结构（SIX_RELATIVES、FIVE_STARS、PALACE_DETAIL等）
SIX_RELATIVES = {
    "大安": "父母",
    "留连": "兄弟",
    "速喜": "官鬼",
    "赤口": "妻财",
    "小吉": "子孙",
    "空亡": "本人"
}

FIVE_STARS = {
    "大安": "木",
    "留连": "水",
    "速喜": "火",
    "赤口": "金",
    "小吉": "木",
    "空亡": "土"
}

FIVE_STARS_BASE = {
    "木": "木主生发、安稳，利谋划、利人际，忌冲动，对应东方、春季",
    "水": "水主迟缓、流动，利远行、利智慧，忌拖延，对应北方、冬季",
    "火": "火主急速、光明，利速成、利行动，忌急躁，对应南方、夏季",
    "金": "金主刚硬、刑克，利决断、利竞争，忌口舌，对应西方、秋季",
    "土": "土主稳重、空亡，利守成、利等待，忌空想，对应中央、四季末"
}

PALACE_DETAIL = {
    "大安": {
        "宫位本象": "安定宫、吉祥宫，主静不主动，对应江氏小六壬「安稳之象」",
        "核心特质": "安稳、顺遂、平和、无灾，性刚直、善良、固执，遇事不急躁，适合守成",
        "吉凶倾向": "吉，主平安、顺利、贵人暗助，无大凶大险，忌盲目冲动、急于求成",
        "对应场景": "主工作、学业、官职、婚事等家庭内部安稳之事，多代表长辈助力、事情稳步推进，无突发变故"
    },
    "留连": {
        "宫位本象": "阻滞宫、纠缠宫，主滞不主速，对应江氏小六壬「拖延之象」",
        "核心特质": "迟缓、纠缠、反复、拖沓，性多疑、犹豫，遇事易牵扯不清，难以快速推进",
        "吉凶倾向": "平中带凶，主阻碍、拖延、小人作祟，忌拖延耗损、优柔寡断，易有财务、人际纠纷",
        "对应场景": "主钱财田宅、女人阴私、小人是非之事，多代表事情进展不顺、反复波折，需耐心应对"
    },
    "速喜": {
        "宫位本象": "喜庆宫、速捷宫，主速不主滞，对应江氏小六壬「吉庆之象」",
        "核心特质": "急速、喜庆、顺利、明快，性聪明、活跃，遇事见效快，易有意外惊喜",
        "吉凶倾向": "吉，主喜庆、速成、喜讯来临，忌急躁冒进、得意忘形，避免乐极生悲",
        "对应场景": "主婚姻喜事、信息传播、名誉成就之事，多代表事情快速落地、有喜讯传来，适合主动推进"
    },
    "赤口": {
        "宫位本象": "凶煞宫、口舌宫，主刑不主和，对应江氏小六壬「凶险之象」",
        "核心特质": "刚硬、凶险、口舌、刑克，性强悍、好勇，遇事易起争执、有灾祸隐患",
        "吉凶倾向": "凶，主口舌是非、官司争斗、意外伤害，忌强硬冲动、言语过激，谨防破财、伤身",
        "对应场景": "主灾祸、争斗、官司、疾厄之事，多代表口舌纠纷、意外伤害，需谨慎行事、避祸躲灾"
    },
    "小吉": {
        "宫位本象": "和合宫、贵人宫，主顺不主逆，对应江氏小六壬「顺遂之象」",
        "核心特质": "顺利、和合、贵人、平稳，性温和、谦和，遇事有贵人相助，进展平稳无大波澜",
        "吉凶倾向": "吉，主顺利、贵人、和合美满，忌懈怠懒散、依赖他人，需主动把握机会",
        "对应场景": "主人际和合、出行顺利、贵人相助之事，多代表事情平稳推进、有贵人扶持，宜顺势而为"
    },
    "空亡": {
        "宫位本象": "虚空宫、待填宫，主空不主实，对应江氏小六壬「虚空之象」",
        "核心特质": "虚空、不实、待填、迷茫，性忠厚、寡断，遇事多无实利、易有迷茫",
        "吉凶倾向": "平中带凶，主虚空、无果、计划落空，忌空想妄为、盲目投入，需暂缓行事、待时而动",
        "对应场景": "主计划落空、寻人无果、虚实难定之事，多代表事情无实质性进展，需等待时机、补空填实"
    }
}

DUE_DATE_RULES = {
    "大安": "应期主静，多在辰日、寅日，或当月/当日",
    "留连": "应期迟缓，多在辰戌丑未日，或延后3/6/9日",
    "速喜": "应期急速，多在巳午日，或当日/即时",
    "赤口": "应期相冲，多在申酉日，或逢冲之日（如子冲午）",
    "小吉": "应期相合，多在亥子日，或逢合之日（如子合丑）",
    "空亡": "应期填实，多在寅卯日，或补空之日（如空亡填实）"
}

THREE_PALACES_POSITION = {
    "月宫": "天宫，主事情「起因/源头/趋势」，代表初始状态、外界大环境、先天因素",
    "日宫": "地宫，主事情「经过/发展/阻碍」，代表中间过程、实际执行、人为因素",
    "时宫": "人宫，主事情「结果/结局/应期」，代表最终走向、实际结果、自身选择"
}

THREE_PALACES_RULES = {
    "核心解读": "三宫为「月宫（天）-日宫（地）-时宫（人）」，代表事情发展的完整链路，天地人合则事顺，相克则事阻",
    "五行生克": {
        "相生": "三宫五行相生（如木生火→火生土），主事情发展顺理成章，步步为营，有贵人相助，先天趋势+后天执行+最终结果一致，圆满度高",
        "相克": "三宫五行相克（如木克土→土克水），主事情先天趋势与后天执行相悖，易遇外在阻碍/人为失误，结果难料，需主动化解矛盾",
        "比和": "三宫五行相同（如木→木→木），主事情力量集中，先天/后天/结果趋势一致，易成也易败，成在顺势而为，败在盲目冒进"
    },
    "宫位组合": {
        "大安→留连→速喜": "起因安稳（天顺），过程阻滞（地阻），结果速捷（人合），先难后易，宜坚持到底，突破中间阻碍则终有收获",
        "大安→速喜→赤口": "起因安稳（天顺），过程顺利（地合），结果凶险（人逆），先吉后凶，宜见好就收，谨防后期大意导致变故",
        "留连→速喜→小吉": "起因拖延（天阻），过程加速（地合），结果顺利（人合），先慢后快，有贵人相助化解初始阻碍，事情终将圆满",
        "赤口→小吉→空亡": "起因凶险（天逆），过程平顺（地合），结果虚空（人虚），先凶后平，宜及时止损，避免为无结果的事情耗费精力",
        "速喜→速喜→速喜": "三宫皆速喜，天地人三合，主事情急速发展，喜讯连连，先天趋势+后天执行+最终结果皆顺，宜快速行动，把握时机",
        "空亡→空亡→空亡": "三宫皆空亡，天地人皆虚，主事情多无实利，计划易落空，先天无趋势+后天无执行+结果无实质，宜暂缓行事，待时而动",
        "大安→大安→大安": "三宫皆大安，天地人皆稳，主事情稳步推进，无大起大落，先天趋势平稳+后天执行顺利+结果安稳，宜守成，忌急于求成",
        "赤口→赤口→赤口": "三宫皆赤口，天地人皆凶，主事情多口舌争斗，阻碍重重，先天趋势凶险+后天执行易起争执+结果不利，宜避祸，忌硬刚"
    },
    "宫位角色": {
        "月宫": "代表事情的起因、开始阶段、外部环境、上级/长辈影响",
        "日宫": "代表事情的过程、发展阶段、内部状况、同事/朋友影响",
        "时宫": "代表事情的结果、结束阶段、最终状态、下级/晚辈影响"
    },
    "吉凶组合": {
        "吉→吉→吉": "三吉宫组合，主事情大吉大利，一帆风顺，有贵人相助，结果圆满",
        "吉→吉→凶": "前吉后凶组合，主事情先顺利后凶险，宜见好就收，谨防后期变故",
        "吉→凶→吉": "中间凶险组合，主事情先顺后逆再顺，宜坚持到底，终有收获",
        "吉→凶→凶": "先吉后凶组合，主事情开始顺利后多阻碍，宜及时调整，避免损失",
        "凶→吉→吉": "先凶后吉组合，主事情开始困难后顺利，宜坚持努力，终会成功",
        "凶→凶→吉": "前凶后吉组合，主事情先多阻碍后顺利，宜耐心应对，终有转机",
        "凶→凶→凶": "三凶宫组合，主事情凶险重重，宜避祸为上，不宜强行推进"
    }
}

ANALYSIS_LIB = {
    "求财": {
        "大安": "求财安稳，宜静不宜动，主慢财（五星木：木主生，父母助力，稳中有进；宫位主守成，忌冲动投资），应期在辰日",
        "留连": "求财拖延，易有波折，防破财（五星水：水主滞，兄弟争财，资金周转慢；宫位主纠缠，易有财务纠纷），应期在戌日",
        "速喜": "求财速成，有意外之财，宜速取（五星火：火主速，官鬼催财，短期见利；宫位主喜庆，易有意外财喜），应期在当日",
        "赤口": "求财不利，易有口舌是非，防破财（五星金：金主刑，妻财损耗，谨防纠纷；宫位主凶煞，易因求财起争执、破财），应期在申日",
        "小吉": "求财顺利，有贵人相助，宜轻举（五星木：木主和，子孙生财，小额得利；宫位主贵人，易有他人相助得财），应期在亥日",
        "空亡": "求财虚空，多无实利，宜暂缓（五星土：土主空，本人无财，不宜冒进；宫位主虚空，求财多无结果，忌盲目投入），应期在寅日"
    },
    "问病": {
        "大安": "病情安稳，无大碍，宜静养（五星木：木主生，父母照料，气血调和；宫位主安定，病情无凶险，稳步康复），应期在寅日",
        "留连": "病情缠绵，反复难愈，防拖延（五星水：水主滞，兄弟无助力，湿气/慢病；宫位主纠缠，病情反复，难以快速痊愈），应期在丑日",
        "速喜": "病情好转，宜速治，见效快（五星火：火主速，官鬼<医药>有效，炎症/急症易愈；宫位主速捷，治疗见效快，易康复），应期在当日",
        "赤口": "病情加重，易有凶险，防意外（五星金：金主刑，妻财<花费>大，外伤/重症；宫位主凶煞，病情易恶化，谨防意外凶险），应期在酉日",
        "小吉": "病情缓和，有贵人（医生）相助（五星木：木主和，子孙探望，恢复顺利；宫位主贵人，易遇良医，病情平稳好转），应期在子日",
        "空亡": "病情虚实难定，宜复查（五星土：土主空，本人心态影响，脏腑虚弱；宫位主虚空，病情虚实难辨，需复查确诊，忌盲目用药），应期在寅日"
    },
    "寻人": {
        "大安": "寻人在东方，未远走，主静（五星木：木主生，父母知下落，东方树林/草木处；宫位主安定，寻人未远走，处于安稳之地），应期在辰日",
        "留连": "寻人在南方，拖延不归，防迷路（五星水：水主滞，兄弟同行，水边/潮湿处；宫位主纠缠，寻人易有阻滞，拖延不归），应期在戌日",
        "速喜": "寻人在西方，很快找到，宜速追（五星火：火主速，官鬼<警方>助力，南方/热闹处；宫位主速捷，寻人可快速找到，宜主动追寻），应期在当日",
        "赤口": "寻人在北方，易有口舌，防争执（五星金：金主刑，妻财<花费>寻人，西方/金属处；宫位主凶煞，寻人易起争执，谨防意外），应期在申日",
        "小吉": "寻人在东南，有贵人相助（五星木：木主和，子孙报信，东南绿植处；宫位主贵人，易有他人报信、相助，顺利找到），应期在亥日",
        "空亡": "寻人无踪迹，宜暂缓（五星土：土主空，本人记不清方向，中央/空旷处；宫位主虚空，寻人无踪迹，暂无线索，宜暂缓），应期在寅日"
    },
    "求官": {
        "大安": "求官安稳，宜等待，主慢成（五星木：木主生，父母提携，文职/教育类；宫位主安定，求官稳步推进，忌急于求成），应期在辰日",
        "留连": "求官拖延，易有阻碍，防小人（五星水：水主滞，兄弟竞争，水利/文旅类；宫位主纠缠，求官易有阻碍、小人作祟，进展缓慢），应期在丑日",
        "速喜": "求官速成，有贵人举荐，宜速进（五星火：火主速，官鬼<上级>赏识，消防/政务类；宫位主速捷，求官有惊喜，易快速成事），应期在当日",
        "赤口": "求官不利，易有口舌，防弹劾（五星金：金主刑，妻财<送礼>无用，司法/军警类；宫位主凶煞，求官易有口舌、弹劾风险），应期在酉日",
        "小吉": "求官顺利，有意外机会（五星木：木主和，子孙添福，农林/环保类；宫位主贵人，求官有贵人相助，易有意外机会），应期在子日",
        "空亡": "求官虚空，多无结果，宜暂缓（五星土：土主空，本人准备不足，土建/仓储类；宫位主虚空，求官多无结果，宜暂缓准备），应期在卯日"
    },
    "出行": {
        "大安": "出行安稳，宜东方，无风险（五星木：木主生，父母同行，东方/绿植路线；宫位主安定，出行顺利无风险，适合平稳出行），应期在寅日",
        "留连": "出行拖延，易遇阻碍，防延误（五星水：水主滞，兄弟同行，北方/水路；宫位主纠缠，出行易遇阻碍、延误，需预留充足时间），应期在戌日",
        "速喜": "出行顺利，宜速行，有惊喜（五星火：火主速，官鬼<证件>齐全，南方/陆路；宫位主速捷，出行顺利，易有意外惊喜），应期在当日",
        "赤口": "出行不利，易有口舌/意外，防事故（五星金：金主刑，妻财<花费>多，西方/高速；宫位主凶煞，出行易有口舌、意外事故），应期在申日",
        "小吉": "出行顺利，有贵人相助（五星木：木主和，子孙同行，东南/乡村路线；宫位主贵人，出行易有他人相助，顺利抵达），应期在亥日",
        "空亡": "出行虚空，易迷路/改期，宜暂缓（五星土：土主空，本人准备不足，中央/郊区；宫位主虚空，出行易迷路、改期，宜暂缓出行），应期在寅日"
    },
    "寻物": {
        "大安": "寻物顺利，失物未远，宜在东方寻找（五星木：木主生，父母知线索，绿植/木类物品旁；宫位主安定，失物在安全之地），应期在辰日",
        "留连": "寻物拖延，易有波折，失物在南方（五星水：水主滞，兄弟可能知情，水边/潮湿处；宫位主纠缠，失物易被掩盖），应期在戌日",
        "速喜": "寻物速成，很快找到，宜速寻（五星火：火主速，官鬼<他人>知情，南方/热闹处；宫位主速捷，失物容易找到），应期在当日",
        "赤口": "寻物不利，易有口舌，失物在北方（五星金：金主刑，妻财<花费>寻物，金属/尖锐物品旁；宫位主凶煞，失物可能受损），应期在申日",
        "小吉": "寻物顺利，有贵人相助，宜轻寻（五星木：木主和，子孙<晚辈>知情，东南/低矮处；宫位主贵人，易有他人相助找到），应期在亥日",
        "空亡": "寻物虚空，多无实利，宜暂缓（五星土：土主空，本人记不清位置，中央/空旷处；宫位主虚空，失物暂时难寻），应期在寅日"
    },
    "婚姻": {
        "大安": "婚姻安稳，宜静不宜动，主慢成（五星木：木主生，父母支持，感情稳定；宫位主安定，婚姻可成但需时间），应期在辰日",
        "留连": "婚姻拖延，易有波折，防争执（五星水：水主滞，兄弟<竞争者>介入，感情纠葛；宫位主纠缠，婚姻进展缓慢），应期在戌日",
        "速喜": "婚姻速成，有意外之喜，宜速定（五星火：火主速，官鬼<媒人>助力，感情升温快；宫位主喜庆，婚姻易成），应期在当日",
        "赤口": "婚姻不利，易有口舌，防破裂（五星金：金主刑，妻财<花费>多，感情不和；宫位主凶煞，婚姻易起争执），应期在申日",
        "小吉": "婚姻顺利，有贵人相助，宜顺势（五星木：木主和，子孙<晚辈>祝福，感情和谐；宫位主贵人，易有他人相助成婚姻），应期在亥日",
        "空亡": "婚姻虚空，多无实利，宜暂缓（五星土：土主空，本人犹豫不定，感情迷茫；宫位主虚空，婚姻暂时难成），应期在寅日"
    },
    "考试": {
        "大安": "考试安稳，宜静不宜动，主慢成（五星木：木主生，父母助力，基础扎实；宫位主安定，考试成绩稳定），应期在辰日",
        "留连": "考试拖延，易有波折，防失误（五星水：水主滞，兄弟竞争，复习不充分；宫位主纠缠，考试过程不顺利），应期在戌日",
        "速喜": "考试速成，有意外之喜，宜速战（五星火：火主速，官鬼<考题>顺利，发挥良好；宫位主喜庆，考试成绩理想），应期在当日",
        "赤口": "考试不利，易有口舌，防失败（五星金：金主刑，妻财<花费>多，压力大；宫位主凶煞，考试易失误），应期在申日",
        "小吉": "考试顺利，有贵人相助，宜轻考（五星木：木主和，子孙<晚辈>助力，状态良好；宫位主贵人，易有他人相助），应期在亥日",
        "空亡": "考试虚空，多无实利，宜暂缓（五星土：土主空，本人准备不足，信心不足；宫位主虚空，考试结果不确定），应期在寅日"
    },
    "求学": {
        "大安": "求学安稳，宜静不宜动，主慢成（五星木：木主生，父母支持，学习环境稳定；宫位主安定，求学过程顺利），应期在辰日",
        "留连": "求学拖延，易有波折，防阻碍（五星水：水主滞，兄弟竞争，学习进度慢；宫位主纠缠，求学过程有阻碍），应期在戌日",
        "速喜": "求学速成，有意外之喜，宜速定（五星火：火主速，官鬼<学校>顺利，录取顺利；宫位主喜庆，求学愿望易实现），应期在当日",
        "赤口": "求学不利，易有口舌，防失败（五星金：金主刑，妻财<花费>多，竞争激烈；宫位主凶煞，求学过程易有争执），应期在申日",
        "小吉": "求学顺利，有贵人相助，宜轻就（五星木：木主和，子孙<晚辈>助力，学习氛围好；宫位主贵人，易有他人相助），应期在亥日",
        "空亡": "求学虚空，多无实利，宜暂缓（五星土：土主空，本人目标不明确，方向迷茫；宫位主虚空，求学计划暂时难实现），应期在寅日"
    },
    "求职": {
        "大安": "求职安稳，宜静不宜动，主慢成（五星木：木主生，父母推荐，工作环境稳定；宫位主安定，求职过程顺利），应期在辰日",
        "留连": "求职拖延，易有波折，防阻碍（五星水：水主滞，兄弟竞争，求职进度慢；宫位主纠缠，求职过程有阻碍），应期在戌日",
        "速喜": "求职速成，有意外之喜，宜速定（五星火：火主速，官鬼<面试官>赏识，面试顺利；宫位主喜庆，求职易成功），应期在当日",
        "赤口": "求职不利，易有口舌，防失败（五星金：金主刑，妻财<花费>多，竞争激烈；宫位主凶煞，求职过程易有争执），应期在申日",
        "小吉": "求职顺利，有贵人相助，宜轻就（五星木：木主和，子孙<晚辈>推荐，人际关系好；宫位主贵人，易有他人相助），应期在亥日",
        "空亡": "求职虚空，多无实利，宜暂缓（五星土：土主空，本人准备不足，方向迷茫；宫位主虚空，求职计划暂时难实现），应期在寅日"
    },
    "谋事": {
        "大安": "谋事安稳，宜静不宜动，主慢成（五星木：木主生，父母支持，计划周全；宫位主安定，谋事过程顺利），应期在辰日",
        "留连": "谋事拖延，易有波折，防阻碍（五星水：水主滞，兄弟反对，计划执行慢；宫位主纠缠，谋事过程有阻碍），应期在戌日",
        "速喜": "谋事速成，有意外之喜，宜速行（五星火：火主速，官鬼<机遇>来临，进展顺利；宫位主喜庆，谋事易成功），应期在当日",
        "赤口": "谋事不利，易有口舌，防失败（五星金：金主刑，妻财<花费>多，阻力大；宫位主凶煞，谋事过程易有争执），应期在申日",
        "小吉": "谋事顺利，有贵人相助，宜轻举（五星木：木主和，子孙<晚辈>助力，人缘好；宫位主贵人，易有他人相助），应期在亥日",
        "空亡": "谋事虚空，多无实利，宜暂缓（五星土：土主空，本人计划不周，信心不足；宫位主虚空，谋事计划暂时难实现），应期在寅日"
    },
    "合作": {
        "大安": "合作安稳，宜静不宜动，主慢成（五星木：木主生，父母支持，合作基础扎实；宫位主安定，合作过程顺利），应期在辰日",
        "留连": "合作拖延，易有波折，防阻碍（五星水：水主滞，兄弟分歧，合作进展慢；宫位主纠缠，合作过程有阻碍），应期在戌日",
        "速喜": "合作速成，有意外之喜，宜速定（五星火：火主速，官鬼<合同>顺利，谈判成功；宫位主喜庆，合作易成功），应期在当日",
        "赤口": "合作不利，易有口舌，防破裂（五星金：金主刑，妻财<利益>分歧，矛盾多；宫位主凶煞，合作过程易有争执），应期在申日",
        "小吉": "合作顺利，有贵人相助，宜轻合（五星木：木主和，子孙<晚辈>助力，关系融洽；宫位主贵人，易有他人相助），应期在亥日",
        "空亡": "合作虚空，多无实利，宜暂缓（五星土：土主空，本人诚意不足，信心不足；宫位主虚空，合作计划暂时难实现），应期在寅日"
    },
    "交易": {
        "大安": "交易安稳，宜静不宜动，主慢成（五星木：木主生，父母支持，交易基础扎实；宫位主安定，交易过程顺利），应期在辰日",
        "留连": "交易拖延，易有波折，防阻碍（五星水：水主滞，兄弟竞争，交易进展慢；宫位主纠缠，交易过程有阻碍），应期在戌日",
        "速喜": "交易速成，有意外之喜，宜速定（五星火：火主速，官鬼<市场>顺利，价格理想；宫位主喜庆，交易易成功），应期在当日",
        "赤口": "交易不利，易有口舌，防损失（五星金：金主刑，妻财<利益>分歧，风险大；宫位主凶煞，交易过程易有争执），应期在申日",
        "小吉": "交易顺利，有贵人相助，宜轻交（五星木：木主和，子孙<晚辈>助力，信息灵通；宫位主贵人，易有他人相助），应期在亥日",
        "空亡": "交易虚空，多无实利，宜暂缓（五星土：土主空，本人准备不足，信心不足；宫位主虚空，交易计划暂时难实现），应期在寅日"
    },
    "官司": {
        "大安": "官司安稳，宜静不宜动，主慢成（五星木：木主生，父母支持，证据充分；宫位主安定，官司过程顺利），应期在辰日",
        "留连": "官司拖延，易有波折，防阻碍（五星水：水主滞，兄弟反对，进展缓慢；宫位主纠缠，官司过程有阻碍），应期在戌日",
        "速喜": "官司速成，有意外之喜，宜速战（五星火：火主速，官鬼<法官>有利，进展顺利；宫位主喜庆，官司易胜诉），应期在当日",
        "赤口": "官司不利，易有口舌，防失败（五星金：金主刑，妻财<花费>多，矛盾激烈；宫位主凶煞，官司过程易有争执），应期在申日",
        "小吉": "官司顺利，有贵人相助，宜轻诉（五星木：木主和，子孙<晚辈>助力，人脉好；宫位主贵人，易有他人相助），应期在亥日",
        "空亡": "官司虚空，多无实利，宜暂缓（五星土：土主空，本人证据不足，信心不足；宫位主虚空，官司结果不确定），应期在寅日"
    },
    "是非": {
        "大安": "是非安稳，宜静不宜动，主慢解（五星木：木主生，父母调解，矛盾缓和；宫位主安定，是非过程顺利解决），应期在辰日",
        "留连": "是非拖延，易有波折，防扩大（五星水：水主滞，兄弟参与，矛盾升级；宫位主纠缠，是非过程有阻碍），应期在戌日",
        "速喜": "是非速成，有意外之解，宜速了（五星火：火主速，官鬼<权威>介入，解决顺利；宫位主喜庆，是非易解决），应期在当日",
        "赤口": "是非不利，易有口舌，防恶化（五星金：金主刑，妻财<利益>冲突，矛盾激烈；宫位主凶煞，是非过程易有争执），应期在申日",
        "小吉": "是非顺利，有贵人相助，宜轻解（五星木：木主和，子孙<晚辈>调解，关系缓和；宫位主贵人，易有他人相助），应期在亥日",
        "空亡": "是非虚空，多无实利，宜暂缓（五星土：土主空，本人理据不足，信心不足；宫位主虚空，是非结果不确定），应期在寅日"
    }
}

# ===================== 核心排盘函数 =====================
def get_palace_by_number(num: int) -> str:
    """
    报数排盘：根据输入数字计算对应宫位
    :param num: 报数（正整数）
    :return: 对应宫位名称
    """
    remainder = (num - 1) % 6  # 1→大安(0), 6→空亡(5)
    return BASE_PALACES[remainder]

def get_palace_by_month_day_hour(month: int, day: int, hour: int) -> str:
    """
    月日时排盘：月+日+时 计算对应宫位
    :param month: 月份（1-12）
    :param day: 日期（1-31）
    :param hour: 时辰（1-12，子=1，丑=2...亥=12）
    :return: 对应宫位名称
    """
    total = month + day + hour
    remainder = (total - 1) % 6
    return BASE_PALACES[remainder]

def get_palace_by_day_hour_ke(day: int, hour: int, ke: int) -> str:
    """
    日时刻排盘：日+时+刻 计算对应宫位
    :param day: 日期（1-31）
    :param hour: 时辰（1-12）
    :param ke: 刻数（1-12，1刻=15分钟）
    :return: 对应宫位名称
    """
    total = day + hour + ke
    remainder = (total - 1) % 6
    return BASE_PALACES[remainder]

def get_palace_by_hour_ke(hour: int, ke: int) -> str:
    """
    时刻排盘：时+刻 计算对应宫位
    :param hour: 时辰（1-12）
    :param ke: 刻数（1-12）
    :return: 对应宫位名称
    """
    total = hour + ke
    remainder = (total - 1) % 6
    return BASE_PALACES[remainder]

# ===================== 三宫计算函数 =====================
def calculate_three_palaces(month: int, day: int, hour: int) -> Tuple[str, str, str]:
    """
    计算三宫（月宫、日宫、时宫）
    :param month: 月份（1-12）
    :param day: 日期（1-31）
    :param hour: 时辰（1-12，子=1，丑=2...亥=12）
    :return: 三宫元组（月宫, 日宫, 时宫）
    """
    # 月宫计算：月数直接对应
    moon_palace = BASE_PALACES[(month - 1) % 6]
    
    # 日宫计算：月数 + 日数
    sun_palace = BASE_PALACES[(month + day - 1) % 6]
    
    # 时宫计算：月数 + 日数 + 时数
    time_palace = BASE_PALACES[(month + day + hour - 1) % 6]
    
    return moon_palace, sun_palace, time_palace

def analyze_three_palaces(moon_palace: str, sun_palace: str, time_palace: str) -> Dict[str, str]:
    """
    分析三宫组合
    :param moon_palace: 月宫
    :param sun_palace: 日宫
    :param time_palace: 时宫
    :return: 三宫分析结果字典
    """
    # 构建宫位组合键
    combo_key = f"{moon_palace}→{sun_palace}→{time_palace}"
    
    # 获取宫位组合分析
    if combo_key in THREE_PALACES_RULES["宫位组合"]:
        combo_analysis = THREE_PALACES_RULES["宫位组合"][combo_key]
    else:
        # 生成通用分析
        吉凶组合 = f"{get_palace_luck(moon_palace)}→{get_palace_luck(sun_palace)}→{get_palace_luck(time_palace)}"
        if 吉凶组合 in THREE_PALACES_RULES["吉凶组合"]:
            combo_analysis = THREE_PALACES_RULES["吉凶组合"][吉凶组合]
        else:
            combo_analysis = f"宫位组合{combo_key}，需结合具体事因综合判断"
    
    # 计算五行生克
    five_elements = [FIVE_STARS[moon_palace], FIVE_STARS[sun_palace], FIVE_STARS[time_palace]]
    wuxing_analysis = analyze_wuxing_combination(five_elements)
    
    return {
        "月宫": moon_palace,
        "日宫": sun_palace,
        "时宫": time_palace,
        "宫位组合": combo_key,
        "组合分析": combo_analysis,
        "五行组合": "→".join(five_elements),
        "五行分析": wuxing_analysis,
        "月宫定位": THREE_PALACES_POSITION["月宫"],
        "日宫定位": THREE_PALACES_POSITION["日宫"],
        "时宫定位": THREE_PALACES_POSITION["时宫"],
        "月宫角色": THREE_PALACES_RULES["宫位角色"]["月宫"],
        "日宫角色": THREE_PALACES_RULES["宫位角色"]["日宫"],
        "时宫角色": THREE_PALACES_RULES["宫位角色"]["时宫"]
    }

def get_palace_luck(palace: str) -> str:
    """
    获取宫位吉凶倾向
    :param palace: 宫位名称
    :return: 吉凶倾向（吉/凶）
    """
    luck = PALACE_DETAIL[palace]["吉凶倾向"]
    if "吉" in luck:
        return "吉"
    elif "凶" in luck:
        return "凶"
    else:
        return "平"

def analyze_wuxing_combination(elements: List[str]) -> str:
    """
    分析五行组合
    :param elements: 五行列表 [月宫五行, 日宫五行, 时宫五行]
    :return: 五行分析结果
    """
    # 检查是否为相生
    if is_wuxing_sheng(elements):
        return THREE_PALACES_RULES["五行生克"]["相生"]
    # 检查是否为相克
    elif is_wuxing_ke(elements):
        return THREE_PALACES_RULES["五行生克"]["相克"]
    # 检查是否为比和
    elif len(set(elements)) == 1:
        return THREE_PALACES_RULES["五行生克"]["比和"]
    else:
        return f"五行组合{elements}，需结合具体情况综合判断"

def is_wuxing_sheng(elements: List[str]) -> bool:
    """
    检查五行是否相生
    :param elements: 五行列表
    :return: 是否相生
    """
    sheng_order = ["木", "火", "土", "金", "水", "木"]
    for i in range(len(elements) - 1):
        current = elements[i]
        next_el = elements[i + 1]
        if sheng_order[sheng_order.index(current) + 1] != next_el:
            return False
    return True

def is_wuxing_ke(elements: List[str]) -> bool:
    """
    检查五行是否相克
    :param elements: 五行列表
    :return: 是否相克
    """
    ke_order = ["木", "土", "水", "火", "金", "木"]
    for i in range(len(elements) - 1):
        current = elements[i]
        next_el = elements[i + 1]
        if ke_order[ke_order.index(current) + 1] != next_el:
            return False
    return True

# ===================== 智能分析函数 =====================
def analyze_palace(palace: str, matter: str) -> Dict[str, str]:
    """
    根据宫位和事因生成智能分析结果
    :param palace: 排盘得到的宫位
    :param matter: 事因（如求财、问病）
    :return: 分析结果字典（含六神、六亲、应期、断语）
    """
    # 基础信息
    six_god = SIX_GODS[palace]
    six_relative = SIX_RELATIVES[palace]
    due_date = DUE_DATE_RULES[palace]
    five_star = FIVE_STARS[palace]
    five_star_info = FIVE_STARS_BASE[five_star]
    
    # 智能断语（若事因不在库中，返回通用断语）
    if matter in ANALYSIS_LIB:
        conclusion = ANALYSIS_LIB[matter][palace]
    else:
        conclusion = f"{palace}宫，六神{six_god}，六亲{six_relative}，事因非核心类，主{palace}本象：{DUE_DATE_RULES[palace]}"
    
    return {
        "宫位": palace,
        "六神": six_god,
        "六亲": six_relative,
        "五星": five_star,
        "五星断语": five_star_info,
        "应期": due_date,
        "综合断语": conclusion
    }

# ===================== 命盘和神煞分析函数 =====================
def analyze_life_palaces(palace: str) -> List[Dict[str, str]]:
    """
    分析命盘六宫
    :param palace: 主宫位
    :return: 命盘六宫分析结果列表
    """
    life_palace_analysis = []
    for life_palace in LIFE_PALACES:
        life_god = LIFE_SIX_GODS[life_palace]
        life_analysis = LIFE_PALACE_ANALYSIS[life_palace].get(palace, f"{life_palace}宫，{life_god}，主{palace}本象")
        life_palace_analysis.append({
            "宫位": life_palace,
            "六神": life_god,
            "分析": life_analysis
        })
    return life_palace_analysis

def analyze_shen_sha(hour: int) -> List[Dict[str, str]]:
    """
    分析神煞
    :param hour: 时辰（1-12）
    :return: 神煞分析结果列表
    """
    shen_sha_analysis = []
    current_zhi = NUM_TO_ZHI.get(hour, "子")
    
    for sha_name, sha_info in SHEN_SHA.items():
        if current_zhi in sha_info["地支"]:
            shen_sha_analysis.append({
                "神煞": sha_name,
                "吉凶": sha_info["吉凶"],
                "含义": sha_info["含义"]
            })
    
    return shen_sha_analysis

# ===================== 用户交互函数 =====================
def get_valid_int_input(prompt: str, min_val: int, max_val: int) -> int:
    """
    获取有效的整数输入（带范围校验）
    :param prompt: 输入提示
    :param min_val: 最小值
    :param max_val: 最大值
    :return: 有效整数
    """
    while True:
        try:
            num = int(input(prompt))
            if min_val <= num <= max_val:
                return num
            else:
                print(f"输入无效！请输入{min_val}-{max_val}之间的整数。")
        except ValueError:
            print("输入无效！请输入整数。")

def main():
    """
    主交互流程
    """
    print("===== 江氏小六壬智能排盘程序 ======")
    print("支持排盘方式：1-报数  2-月日时  3-日时刻  4-时刻  5-三宫排盘")
    
    # 选择排盘方式
    mode = get_valid_int_input("请选择排盘方式（输入数字1-5）：", 1, 5)
    
    # 根据排盘方式获取宫位
    palace = ""
    three_palaces = None
    hour = 1  # 默认时辰
    
    if mode == 1:
        # 报数排盘
        num = get_valid_int_input("请输入报数（任意正整数）：", 1, 9999)
        palace = get_palace_by_number(num)
    elif mode == 2:
        # 月日时排盘
        month = get_valid_int_input("请输入月份（1-12）：", 1, 12)
        day = get_valid_int_input("请输入日期（1-31）：", 1, 31)
        hour = get_valid_int_input("请输入时辰（1-12，子=1，丑=2...亥=12）：", 1, 12)
        palace = get_palace_by_month_day_hour(month, day, hour)
        # 同时计算三宫
        three_palaces = calculate_three_palaces(month, day, hour)
    elif mode == 3:
        # 日时刻排盘
        day = get_valid_int_input("请输入日期（1-31）：", 1, 31)
        hour = get_valid_int_input("请输入时辰（1-12）：", 1, 12)
        ke = get_valid_int_input("请输入刻数（1-12，1刻=15分钟）：", 1, 12)
        palace = get_palace_by_day_hour_ke(day, hour, ke)
    elif mode == 4:
        # 时刻排盘
        hour = get_valid_int_input("请输入时辰（1-12）：", 1, 12)
        ke = get_valid_int_input("请输入刻数（1-12）：", 1, 12)
        palace = get_palace_by_hour_ke(hour, ke)
    elif mode == 5:
        # 三宫排盘
        month = get_valid_int_input("请输入月份（1-12）：", 1, 12)
        day = get_valid_int_input("请输入日期（1-31）：", 1, 31)
        hour = get_valid_int_input("请输入时辰（1-12，子=1，丑=2...亥=12）：", 1, 12)
        three_palaces = calculate_three_palaces(month, day, hour)
        palace = three_palaces[2]  # 时宫作为主宫位
    
    # 输入事因
    print("\n可选事因：求财、问病、寻人、求官、出行、寻物、婚姻、考试、求学、求职、谋事、合作、交易、官司、是非（输入其他事因将返回通用分析）")
    matter = input("请输入所问事因：").strip()
    
    # 智能分析
    analysis = analyze_palace(palace, matter)
    
    # 命盘分析
    life_analysis = analyze_life_palaces(palace)
    
    # 神煞分析
    shen_sha_analysis = analyze_shen_sha(hour)
    
    # 输出结果 - 按照用户提供的格式
    print("\n===== 基础核心信息 =====")
    print(f"最终落宫：{analysis['宫位']}")
    print(f"六神：{analysis['六神']}")
    print(f"六亲：{analysis['六亲']}")
    print(f"五星属性：{analysis['五星']}")
    print(f"五星基础解读：{analysis['五星断语']}")
    
    print("\n===== 落宫+应期+事因专属解读 =====")
    print(f"落宫具体分析：【宫位本象】{PALACE_DETAIL[palace]['宫位本象']}；【核心特质】{PALACE_DETAIL[palace]['核心特质']}；【吉凶倾向】{PALACE_DETAIL[palace]['吉凶倾向']}")
    print(f"应期推算：{analysis['应期']}")
    print(f"事因专属断语：{analysis['综合断语']}")
    
    # 输出三宫分析
    if three_palaces:
        print("\n===== 三宫单宫具体分析 =====")
        moon_palace, sun_palace, time_palace = three_palaces
        
        # 分析三宫
        three_analysis = analyze_three_palaces(moon_palace, sun_palace, time_palace)
        
        print(f"【月宫】{three_analysis['月宫定位']}；落宫：{moon_palace}（{PALACE_DETAIL[moon_palace]['宫位本象']}）；五星：{FIVE_STARS[moon_palace]}（{FIVE_STARS_BASE[FIVE_STARS[moon_palace]]}）")
        print(f"【日宫】{three_analysis['日宫定位']}；落宫：{sun_palace}（{PALACE_DETAIL[sun_palace]['宫位本象']}）；五星：{FIVE_STARS[sun_palace]}（{FIVE_STARS_BASE[FIVE_STARS[sun_palace]]}）")
        print(f"【时宫】{three_analysis['时宫定位']}；落宫：{time_palace}（{PALACE_DETAIL[time_palace]['宫位本象']}）；五星：{FIVE_STARS[time_palace]}（{FIVE_STARS_BASE[FIVE_STARS[time_palace]]}）")
        
        print("\n===== 三宫组合分析 =====")
        print(f"宫位组合：{three_analysis['宫位组合']}")
        print(f"组合分析：{three_analysis['组合分析']}")
        print(f"五行组合：{three_analysis['五行组合']}")
        print(f"五行分析：{three_analysis['五行分析']}")
    else:
        # 输出三宫组合规则提示
        print("\n===== 三宫组合提示 =====")
        print(THREE_PALACES_RULES["核心解读"])
        print("\n五行生克：")
        for key, value in THREE_PALACES_RULES["五行生克"].items():
            print(f"  {key}：{value}")
    
    # 输出命盘分析
    print("\n===== 命盘六宫分析 =====")
    for life_palace_info in life_analysis:
        print(f"【{life_palace_info['宫位']}】{life_palace_info['六神']}：{life_palace_info['分析']}")
    
    # 输出神煞分析
    if shen_sha_analysis:
        print("\n===== 神煞分析 =====")
        for sha_info in shen_sha_analysis:
            print(f"【{sha_info['神煞']}】{sha_info['吉凶']}：{sha_info['含义']}")

# ===================== Streamlit Web Interface =====================
def streamlit_app():
    """
    Streamlit web interface for 江氏小六壬
    """
    if not STREAMLIT_AVAILABLE:
        print("Streamlit is not installed. Please run 'pip install streamlit' first.")
        return
    
    # 2. 页面个性化（替换默认标题，适配小六壬工具）
    st.set_page_config(
        page_title="江氏小六壬排盘工具",
        page_icon="🔮",
        layout="wide"
    )
    
    # 3. 核心代码（你的小六壬排盘逻辑）
    st.title("江氏小六壬智能排盘工具")
    st.write("基于 Python + Streamlit 开发，支持多场景排盘分析")
    
    # 侧边栏：排盘方式选择
    st.sidebar.header("排盘设置")
    divination_method = st.sidebar.selectbox(
        "选择排盘方式",
        ["报数排盘", "月日时排盘", "日时刻排盘", "时刻排盘", "三宫排盘"]
    )
    
    # 根据排盘方式获取参数
    palace = ""
    three_palaces = None
    hour = 1  # 默认时辰
    
    if divination_method == "报数排盘":
        num = st.sidebar.number_input("请输入报数（任意正整数）", min_value=1, max_value=9999, value=1)
        palace = get_palace_by_number(num)
    
    elif divination_method == "月日时排盘":
        month = st.sidebar.number_input("请输入月份（1-12）", min_value=1, max_value=12, value=1)
        day = st.sidebar.number_input("请输入日期（1-31）", min_value=1, max_value=31, value=1)
        hour = st.sidebar.number_input("请输入时辰（1-12，子=1，丑=2...亥=12）", min_value=1, max_value=12, value=1)
        palace = get_palace_by_month_day_hour(month, day, hour)
        three_palaces = calculate_three_palaces(month, day, hour)
    
    elif divination_method == "日时刻排盘":
        day = st.sidebar.number_input("请输入日期（1-31）", min_value=1, max_value=31, value=1)
        hour = st.sidebar.number_input("请输入时辰（1-12）", min_value=1, max_value=12, value=1)
        ke = st.sidebar.number_input("请输入刻数（1-12，1刻=15分钟）", min_value=1, max_value=12, value=1)
        palace = get_palace_by_day_hour_ke(day, hour, ke)
    
    elif divination_method == "时刻排盘":
        hour = st.sidebar.number_input("请输入时辰（1-12）", min_value=1, max_value=12, value=1)
        ke = st.sidebar.number_input("请输入刻数（1-12）", min_value=1, max_value=12, value=1)
        palace = get_palace_by_hour_ke(hour, ke)
    
    elif divination_method == "三宫排盘":
        month = st.sidebar.number_input("请输入月份（1-12）", min_value=1, max_value=12, value=1)
        day = st.sidebar.number_input("请输入日期（1-31）", min_value=1, max_value=31, value=1)
        hour = st.sidebar.number_input("请输入时辰（1-12，子=1，丑=2...亥=12）", min_value=1, max_value=12, value=1)
        three_palaces = calculate_three_palaces(month, day, hour)
        palace = three_palaces[2]  # 时宫作为主宫位
    
    # 事因选择
    matter = st.sidebar.selectbox(
        "选择所问事因",
        ["求财", "问病", "寻人", "求官", "出行", "寻物", "婚姻", "考试", "求学", "求职", "谋事", "合作", "交易", "官司", "是非", "其他"]
    )
    
    if matter == "其他":
        matter = st.sidebar.text_input("请输入自定义事因").strip()
    
    # 分析按钮
    if st.sidebar.button("开始分析"):
        # 智能分析
        analysis = analyze_palace(palace, matter)
        
        # 命盘分析
        life_analysis = analyze_life_palaces(palace)
        
        # 神煞分析
        shen_sha_analysis = analyze_shen_sha(hour)
        
        # 主界面结果展示
        st.markdown("---")
        st.subheader("🎯 排盘结果")
        
        # 基础核心信息
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 基础核心信息")
            st.write(f"**最终落宫：** {analysis['宫位']}")
            st.write(f"**六神：** {analysis['六神']}")
            st.write(f"**六亲：** {analysis['六亲']}")
            st.write(f"**五星属性：** {analysis['五星']}")
            st.write(f"**五星基础解读：** {analysis['五星断语']}")
        
        with col2:
            st.markdown("### 落宫+应期+事因专属解读")
            st.write(f"**落宫具体分析：** 【宫位本象】{PALACE_DETAIL[palace]['宫位本象']}；【核心特质】{PALACE_DETAIL[palace]['核心特质']}；【吉凶倾向】{PALACE_DETAIL[palace]['吉凶倾向']}")
            st.write(f"**应期推算：** {analysis['应期']}")
            st.write(f"**事因专属断语：** {analysis['综合断语']}")
        
        # 三宫分析
        if three_palaces:
            st.markdown("---")
            st.subheader("🌟 三宫分析")
            
            moon_palace, sun_palace, time_palace = three_palaces
            three_analysis = analyze_three_palaces(moon_palace, sun_palace, time_palace)
            
            cols = st.columns(3)
            
            with cols[0]:
                st.markdown("### 月宫（天）")
                st.write(f"**宫位：** {moon_palace}")
                st.write(f"**定位：** {three_analysis['月宫定位']}")
                st.write(f"**角色：** {three_analysis['月宫角色']}")
            
            with cols[1]:
                st.markdown("### 日宫（地）")
                st.write(f"**宫位：** {sun_palace}")
                st.write(f"**定位：** {three_analysis['日宫定位']}")
                st.write(f"**角色：** {three_analysis['日宫角色']}")
            
            with cols[2]:
                st.markdown("### 时宫（人）")
                st.write(f"**宫位：** {time_palace}")
                st.write(f"**定位：** {three_analysis['时宫定位']}")
                st.write(f"**角色：** {three_analysis['时宫角色']}")
            
            st.markdown("### 三宫组合分析")
            st.write(f"**宫位组合：** {three_analysis['宫位组合']}")
            st.write(f"**组合分析：** {three_analysis['组合分析']}")
            st.write(f"**五行组合：** {three_analysis['五行组合']}")
            st.write(f"**五行分析：** {three_analysis['五行分析']}")
        
        # 命盘分析
        st.markdown("---")
        st.subheader("🔮 命盘六宫分析")
        
        life_cols = st.columns(3)
        for i, life_palace_info in enumerate(life_analysis):
            with life_cols[i % 3]:
                st.markdown(f"### {life_palace_info['宫位']}")
                st.write(f"**六神：** {life_palace_info['六神']}")
                st.write(f"**分析：** {life_palace_info['分析']}")
        
        # 神煞分析
        if shen_sha_analysis:
            st.markdown("---")
            st.subheader("⚡ 神煞分析")
            
            sha_cols = st.columns(2)
            for i, sha_info in enumerate(shen_sha_analysis):
                with sha_cols[i % 2]:
                    st.markdown(f"### {sha_info['神煞']}")
                    st.write(f"**吉凶：** {sha_info['吉凶']}")
                    st.write(f"**含义：** {sha_info['含义']}")

# ===================== 主程序入口 =====================
if __name__ == "__main__":
    # 检查是否在Streamlit环境中运行
    import sys
    if "streamlit" in sys.modules:
        # 在Streamlit环境中运行
        streamlit_app()
    else:
        # 在命令行环境中运行
        main()