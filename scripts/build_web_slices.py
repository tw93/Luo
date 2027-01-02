#!/usr/bin/env python3
"""Build dynamic ``unicode-range`` WOFF2 web slices for Luo (按需加载).

Partitions 100% of mapped codepoints in ``dist/Luo-Regular.ttf`` into disjoint,
content-hashed ``.woff2`` slices plus a drop-in ``luo-sliced.css`` stylesheet
and machine-readable ``manifest.json``:

  - ``luo-punct.<hash>.woff2`` (~3.4 KB): all non-Han punctuation & spacing
    codepoints in Luo, retaining the full GPOS ``kern`` table so adjacent CJK
    punctuation pairs (``」「``, ``）（``, ``！？``, ``，“``) kern identically
    to the full font.
  - 50 frequency-ordered GB2312 Level-1 Han slices (~20-40 KB each): ranked by
    modern Chinese essay/web prose frequency blended with Luo homepage/specimen
    priority and GB2312 Level-1 order, so ``index.html`` and typical 1,500-char
    blog posts download ~280-400 KB instead of 2.38 MB.
  - 14 GB2312 Level-2 & literary Han slices (~21-95 KB each): ``l2-01`` holds
    specimen & classical literary active L2 characters, ``l2-02..03`` hold
    modern colloquial & literary active L2 characters, and ``l2-04..14`` hold
    rare radical-ordered Level-2 blocks (~249 chars / ~80-95 KB each) that stay
    zero-cost until a page actually renders them.

Every slice preserves exact ``hhea`` / ``vhea`` / ``OS/2`` vertical metrics,
``gasp`` smoothing flags, ``hmtx`` advances, and TrueType glyph outlines
(``recalc_bounds=False``, ``no_subset_tables``) for 0.00px baseline or
line-height shift relative to ``dist/Luo-Regular.woff2``. Smaller diagnostic
subset builds (``seed``, ``starter``, ``gb2312-level1``) are also supported
cleanly by skipping any 0-char slice buckets.

Dependencies: Python 3.12+ stdlib + ``fontTools[woff]`` + ``brotli``.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import logging
import sys
from pathlib import Path
from typing import Iterable, Sequence

from fontTools import subset
from fontTools.ttLib import TTFont

logging.getLogger("fontTools").setLevel(logging.ERROR)

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_FONT = ROOT / "dist" / "MoonlightKai-Regular.ttf"
DEFAULT_FULL_WOFF2 = ROOT / "dist" / "MoonlightKai-Regular.woff2"
DEFAULT_OUT_DIR = ROOT / "dist" / "slices"

# CJK Unified Ideographs blocks (BMP + SIP/TIP + Compatibility Ideographs).
HAN_RANGES: tuple[tuple[int, int], ...] = (
    (0x3400, 0x4DBF),
    (0x4E00, 0x9FFF),
    (0xF900, 0xFAFF),
    (0x20000, 0x323AF),
)

# Default Level-1 (3,755 chars -> 50 slices) and Level-2 (3,009 chars -> 14 slices)
# target bucket capacities (+ 1 punct slice = 65 slices total on gb2312-full).
DEFAULT_L1_BUCKET_SIZES: tuple[int, ...] = (
    # Core high-frequency modern prose + homepage L1 (l1-01..05, 480 chars)
    90,
    90,
    89,
    106,
    105,
    # Common prose & specimen literary L1 (l1-06..11, 543 chars)
    96,
    96,
    105,
    105,
    96,
    45,
    # Active modern prose mid-frequency L1 (l1-12..41, 30 x 60 = 1,800 chars)
    *(60,) * 30,
    # Low-frequency GB2312 Level-1 tail (l1-42..50, 932 chars)
    104,
    104,
    104,
    104,
    104,
    103,
    103,
    103,
    103,
)

DEFAULT_L2_BUCKET_SIZES: tuple[int, ...] = (
    55,   # l2-01: homepage & A4 specimen classical literary L2 + '飏'
    78,   # l2-02: top modern colloquial L2 (e.g. 呗尴尬嗯撸怼嗨...)
    137,  # l2-03: extended modern & classical literary active L2
    # l2-04..14: 11 rare Level-2 radical blocks (~249 chars / ~80-95 KB each)
    *(249,) * 11,
)

MODERN_CHINESE_L1_FREQ_ORDER: str = (
    "的一到于后方流周此不可术更地接用得有以关觉是在来知开通上时面便和源取文前还下我实去图能人现多大如程感本对中代合也端动试小"
    "使自成会行出生化件写里然为点网就想者常给其内之体设样适入全少喜当从欢天何直思起性推手让题家国码定版子意间容外量及西候数情"
    "相美经路基度验专非展完法章问荐趣事整己篇东重打而心结读主部几与景道清配将或各览复长收字平无变言回标载交期第构安书正至所终"
    "明轻线客目口公带节页音深日甚色序命始界兴处告舒资集态乐话聊易三今风存保转免微因月两又友续门息观亮架它水已质干致见画阅确老"
    "牛任底物且空导久向南号每注应分器说单需持格简系加等统置显晰技气做力居测个新计高看选式挺解场查表由即发潮记了录布筛这很错好"
    "工具获你过随学比要最些封理年么种作同果习拍都快机效视近类提摄他真刊没支值那次玩特栏模品编服着什进产找太级伙业速们把频功户"
    "型师优别信电但制假放只该据务伴怎并较库照决案帮末调识享讲被活超认团助强台换步管辑员议互吃买键教论指项运传算影身精析括头再"
    "价供创令输边市备介哪研先才难义似践预控操儿科绍刚花啥区译款升组够环联听块位搜报朋境概符典紧拆承凑聚拔腔拢伏奠掠扩否极限初"
    "原建片站语示软像细费名考索反改装二屏世求张山车白官爱顺引十排列游框立远响况击利走州独形未切海藏灵飞属准窗腾消首乎检则歌笔"
    "万造盘云富迎默住幕黑述金势颜止稳净斯根虽核望落策短折连追尽往光沉波权共请志留密爽足刷余登盖阶笑径千破四静搭园诉松故审善遇"
    "退校岁印声百畅贵累右尝绝齐虚左黄疑杯春愿温透星均储籍酒青木露激鱼休苦寻须良纸航困怀职厉洗托律固圆举耳坐曾江夏室归途雨卷亲"
    "耐鸟冬吸授馈淡巨骤玉虾遗洞帖既卫壁庭驾临禁迷植昨涉吹征脱秋繁灰七武悲稀悟荣诗苏叶丽莫八欲桂衡德夫携饮宇舞胡衣润毫悦荒瞬农"
    "危刺楷潜魔瓶乌穷川妹滴宋欣墨劲劝违田抱促贯宙乡斜横呼泽旗骨副泛孤纵丧溯盈宿朗病兰斗忧狼遥郁慨帝贫冻恨扣御寄赋巾皆秩旷惠仙"
    "剑凌奔犹浩妥霞匀愧稚耀赢妇辞阵亦诸幼侣腹凝鹿氏苍琴叔飘乃陵怨蔽钩仲膝倦畴苟酌昆昌玄廓晨徐寒予扶姿乘羽郎晋傲陶幽洪锐赤彼辰"
    "寓冯丘亭彭暑霜宵吾竖壶蓄戚敛诵藉矣缕粟委雄泉疏舟乙慕逝衬曹吕役枕扁竭耕抚柯孟渔冈哀侯菊骏崎滞沧荆羡渊饥茫遂仆矫芜瞻曰惟靡"
    "泣啸眷杖卒焉倚慷钝戌邑盏哉撇鹊吏呜壬巳徊徘惮挟桓桨渺湍皋耘舷苇襟裳闰顷修按依压脚距寸混尺挤商参桌断际素缺拉描称肉健扫零负"
    "责糊墙饱阔汉堵眉兼签顾段守奏宽薄弯弧包哈硬眼融刻含琢雕碑锋筋魏低湖希石约释群林永毕曲九丑腻丝盛阴映岭咸叙崇茂锚竹贤弦暮磅"
    "咏峻稽癸增档叫司择队脑博条神逼替历奇规差链热漂翻达智半移钱般总受懂偏待念投除必维插角惯率证社象域状纯搞础菜杭早英苹例慢套"
    "跟晚络洁越掉广启层史弄演护究火饭隐播球城巧味马领份杂跑克许普元评跨卡充惊突词卖捷补练染遍店板拿楚戏答背址虑探继红吗股截满"
    "购仓监借协喝局箱香办宝讨课谷钟树熟迫执署防订逛妙靠付症营讯失访某五阳拟料挑触馆送闲围死逻咖啡剧判跳众蓝京擎私范缩踪赖减顶"
    "吧另划误票李油双离啦缓句佳战班福谈降册院略闻滑趋养谢丰浅账民迭旅滚艺训害梳睡麻房仅争避厂呢鼠担弹耗阿酷侧啊删卸积华异停碰"
    "女散倍圈夜宜却座六财政汇赚食闭省险销庆皮古货忘坑炒媒王忙坚乱镜倒聪烦附占餐贴康醒忆旧拖狂唯赞济额豆亚尔磨材北铁轮延察绿顿"
    "企刀邮益拼淘沙巴痛漏招午治逐束采派弃粉池季暗焦批亿怕幅扰递掘棒纳悉龙米障鲜猫抓筑肯掌谁猜疫浪幸竞孩赛恢夹榜申急溪彩楼稿估"
    "允阻暴循淀惜冰猪织辣迁缘鸡询母灯雅绘覆秀秒茶汽抽稍懒献疯彻唤哥碎磁银敲币剪育锁疆碍涨士貌陆冲竟瓣贡嵌毛添谱趟牌蛋冷罗拥尤"
    "挂塞逆挖摘炼漫严凉隆韩甜售唱施诞坏祝丢氛匹草握偶谓壳抖街败汤栈隔帅忽浸纪秘湾佩粹综河穿雷梅粗您芯迟港杀厅颗辅仪钮威泡旁袋"
    "震偷番串兄涵阐讶奶土瞧她爆刘岛劳伟军峰胜损爬梦牙怪男宣狗渐佛驱仿辨培野纠恐弟桶恰陷玻璃锅拦雪炸搬亏诚朝湿酸徒哲椒救犯父沟"
    "撼屋族骗雾伤挥塑函呈钻踩兜尾仍剩吉摇骑圣森跃革圾垃塔摸娃幻赏摆鲁雀抗租闪迅撑叠船呆烤绕裁闹坦陪埃瞎返欧浮辈椅蛮村糖抢坡残"
    "脸尼岗蒙脉医泳奖奥姆泄骚渠绪谋锻茄著夸滤眠蠢警厚泰桥旦冒忍悬粘浙肤烟拒俗谨缝跌噪铺驶椰礼填盒慧杆柠娱攻纹唐肥腐逗血洋虎柔"
    "轴针吐赶卓麦勿抄割薪崩厌剖恶烧届擅喷肌慎疼盐脆扭夕憾盯澡揭敢葱镇埋搓床杨仔俄轨汁糙聘迹遵械腿鼓虫胖朵狱堂宁若烈绑晓迪爷粒"
    "芒朴鹏暂励鉴殊邀燃庄堆废辆勾碗悔叹辩糟哨鞋蟹妈擦蒸鸿盲冠盾矛贝摩槽绩纷熬屎陈射诺诊仁肖躺胃拾寺窄扔檬洲澳丁尖婆锦晒辛颖垂"
    "泥涯箭邦橙趁渗溃拽毒钢嘴党乔腰壮萨奈忠乏窝逢愉碳陌浆渣债府县戴贷药赌硅黎衰帧姐恋荷卧拌疗宠津裤盗券寿梯郭垫饼扇醋蒜侵患舍"
    "宏裂瓜舰灭尘挡氧砂欠钥撕咬姨慌槛敏弱兵暖驻恩扎龄奋洛逃厦勤趴炉伯凭扮敌猛抛吓糕嫌拓肃瓦催披铃淋痕惹滩吻拳契吞抬羞屈烫锤巷"
    "壹滥秉哎梭烁耻税勺孙曼撞踏钉螺砸杠皇旺瘦矿脂撤遮膏仇厕薯驳童伦胶席嘉柜娘倾伸兽魂娜枪猎烂捕吊欺斤袖姑瓷锡奢疲铭歇勋侈妨咯"
    "阮沽咨努君珠宗遭紫梁宫沿羊宾扬旋甘敬睛污徽疾召涂牵柏鼻岸粮旨萝碧怖戒伪仰砖翼矢牢喂盆抹帆喊赫猴晴燥慰肚谣弥呵昂卜枚贪蚂蚁"
    "旬翠劣惧闷胁耶涩臣弘缅衔饿枯驴茅雇躁咒铅腥铲棵囚傍柿孵芹恳漱叁勇吴妖闸抵姜弊阀甲霸罩绳攀挪哩抠宰娥秃饰婚凡妻侠珍姓恒脏哭"
    "篮廉井灾董辉朱荡呀叉裸愈莎兑臂屁鸭杏匙砍钓挣杉塘乖稻酿隙茨舱碌垄赎瞅拭尚狐帐誉乳曝惑瑞尊诱菲凤袭伊郑督桃宅浴勒沪蜜亡艳泪"
    "毁赠悠蹈邻嫩撒燕滋莲醉匿蔡迈浦芬歉葡囊廊逸偿蜂狠桑邪晕弗罐恼虹苗蔬萄沃锈谜逊抑兆裹栋铝墅贼撰扯押翅溢恭菇丸毅苑泊艰渴毯笼"
    "昏踢芽枫跪爵裕歧缀桐蕉搅啪叛剥刃鸦咋佣婉琐坞贩棍酵鲸埔窍肆垒笨拱宛蹲嘿浇篷觅氟漓呐氢岂艘憋哮澈筷弛篓惫棱蜕撬沮惭癣蔼柑氖"
    "蘸烘澜涌醇芭啤姥尿柴纲祸洽谭劈醛驹液婴孔爸秦渡捐鼎痴捧勃匠悄灿缆贱絮焕卑匪蔓沾厢寡饺蔚蚊秤蜗绷咀淆蹬戎匡喳惶拙蛾株盟豪杰"
    "芝哦丹粤萌鬼灌贸胆膜胸孕赵措炎凯熊滨怒岩骂艾俊辽玛罪柳纽振祖斑罚湘援驰帽堡筹芳霍堪硕纤翔樱诈汗颈绵豫枝俩惨坊凰嫁蕾鸣宴鹅"
    "忌扑傻奉瑰酱帕殖慈蛇筒韵煮矩敦阁卢牧妮虐衫舌尸涛汪轩巡丈肿绒恤愤罕轰寂劫腊坠沫庞傅履颠胀漠葛蒋厘芦藤凸橡旭龟煎庙泼惕腕愚"
    "斩喻愁摊闯崔缴赁媚萍翘溶巢衍戳罢刮鹤姬蜡磊蓬彰吵焊帘谦枣佬谅瑟潭翁痒贞肢嘲牲碟削坎肪钙喉捡郊窥蘑寞脾禽哇巫栽拯棕喘膨刹汰"
    "菠敷巩谎栗卿庸佑甄勉挫掏牺坝柄弓诡悍葫捞硫屡沦壤僧塌蛙哑咽鸽俞皂彬哺笛缚畔韧隧懈侍赐叮睹堕焚俯肛磷菩狭崖灶垮汀糯陋譬厄郝"
    "勘扛氯棠蹄梧藻榨臻桩蹭雏堤舵氮耿咕旱桔镁钠霓暇虞驭眩淹辫嫉韭晾嗅崭惰绊炳哆陇坯捅肘啃寐烩岔庇捍拧斟眨萤蝇诅遏馏赡侥倘刨叼"
    "咆唬囱嘶堑婪屹幌悸恬懊抡挝札椿榔殃氦汐淌炊狈硼糜紊聋臃蓑酣钾锄馋昭坛厨央妆晶剂淫拜浓炮杜夺裙纱胎莱募祥蒂菌棉俱胞肠贺棋兔"
    "袜柱肩莉陕沈纺琳渝拨齿邓嘛玫凶姻鹰岳蝶奸娇玲赔铜伍刑臭幂韦犬斥摔豹辱蜀捉癌唇赴贾墓潘狮臀谐兹掩诀奴扒辟缠爹吨伞耍彦谊舆侦"
    "颁斌肝闺蝴秽靖坤梨煤闽漆蓉洒廷熙孝绣畜穴姚绎袁寨衷丛棚惩酬甩凹梗粥鲍泵脖缸戈骄怜卵烹屠歪挽吟膀倡殿躲鄂伐肺翰淮煌卉冀祭僵"
    "撩瘤谩霉泌颇乾琼娶珊肾仕艇媳峡腺宪萧靴莹逾铸佐澄窃盼昔鞍顽蛛拐沸讽禾亨晃捏嫂汕髓嚣仗爪椎氨搏甸谍辐浑拘隶亩穆袍坪侨俏饶蚀"
    "誓淑炭彤陀皖嘻辖掀薛焰瑶裔咱葬詹湛皱蒲斋绽捆揉蜘挨鞭敞辜魄遣绅邹丙绸橱耽痘镀赣庚脊碱轿咳葵揽狸菱溜榴仑牡殴祈钦邱儒韶邵饲"
    "颂酥舔潍纬畏犀锌丫冶夷沂尹荧哟吁冤蕴琅黔镶挚荔枢簧畸驼淳粪屿栅胺蚕幢匆摧哄贿溅魁剔妄匈喧睁锥棘矮焙彪颤疮凳缔阜褐哼柬茎狙"
    "锯娟喀喇廖霖昧瞄倪湃澎乒瀑栖熔讼瘫剃屯涡烯襄蝎泻屑邢熏雁殷肇疹烛淄贬屉攒溺庐躯拷扳簿甫卤碾嗓馅叭疤鄙铂埠蝉钞郸捣悼狄涤坟"
    "圭邯吼妓绞睫钧郡奎沥鳞禄瞒氓酶呕沛乞寝沁冉茹煞膳抒栓朔伺穗笋瞳萎绚堰茵榆漳诛瞩嘱籽刁剁嘎哗盔镑垢磕篱拇砌迄茸腮俺佰蚌苯蹦"
    "毙舶渤雌逮滇妒樊俘斧搁龚棺骸豁歼灸炬竣窟肋鲤琉娄搂骆馒聂孽涅乓凄酋妊呻嗜噬嗽隋檀酮捂侮戊硝霄衅朽窑颐荫寅雍禹乍帜灼浊囤褒"
    "谬辙冗惋瘴伎仟唾夯奄恃抉挎攫晦枷椭殆熄珐甭疵瘪眯笆箍筐篡腆袱诫贰铰镊镍鞘骇唉敖膊骋炽稠撮祷瞪洱汾釜羹菏瑚恍缉颊嚼芥玖舅鞠"
    "苛寇酪擂楞纶锣娩牟挠鸥霹莆脐祁掐钳蔷擒汝蕊娠曙恕耸苔痰褪枉巍渭墟嘘婿驯阎疡漾尧腋釉芋猿轧樟趾窒昼赘孜渍傀卯嫡孪楔橇蔫龋亥"
    "亢佃侗侩俐伶佯侄傣俭倔傈僚僻僳凋剐刽剿兢儡凛冕凿卞厩匣匝吠吩咐咎吭吝咙呸呛吮唆唁吱啮嗣啼嗡啄噶嚎圃嚷嚏噎垛埂坷垦坍垣墩壕"
    "墒婶宦寥孺孰峨岿峦峭尉峪峙帛帚庶彝忱怠惦恫忿悯怯怂忻恿怔憨戮懦慑戍惺憎捌掺掣捶掸掂掇扼拂拣拎掳挛抿拈捻抨扦捎拴挞掖掷拄摈"
    "搽搀搐揣揪撅揩撂摹撵搔擞搪揖揍敝攘斡晌晤曳梆柒梢桅柞椽槐榷歹檄毖汞汲沤毗沏氰毋汹殉汛毡涪涸涣涧浚涝涟泞泅涕洼涎沼滁淬溉淖"
    "滔淤滓濒潦潞滦烽烬炯炕烙炔煽烃烷炙犊犁燎猖猾狡狞獭猩狰琶琵瓢瓤瓮痹瘁疙痪疥痉疚疽痢疟痞畦痊甥痈痔皑盎瘩皿瘸瘟盂盅睬矗矾眶"
    "睦砰砒瞥砷眺矽砚砧碴磋碘碉磺硷礁砾磐祟硒稗窜秆稼窖秸窘窿秧箔筏竿箕笺箩簇篙粳粱粕篆糠纫纂翱绰翟缎羔缄绢羚羌缮绥绦翌缨肮耙"
    "脯胳胯脓耪胚胰肄膘腑臼芍舜膛舀臆苞茬荤荚茧苫茁蓖蓟莽蔑蔗藩蛊蛔虏藐藕蛆虱蚜蚤蛀蛤蝗螟蠕衙蜒蛹蛰袄褂裴褥袒誊谤诧豺谗讹诽讣"
    "貉豢讳诲讥谰讫谴豌诬谚诣诌谆跋踌跺踞赂赊赦踊赃贮躇蹿躬辊蹋迂辕辗迸郴逞遁迢酉郧酚醚酞酗酝钡钵钒铆钎钨铣铀铡锭镐铬镭镰镣锰"
    "锹锑锨铱锗隘雹陛陡阂阑阉隅陨靶靛靳颅颧颓饵饯馁骡驮鬃鳖鳃鹃麓黍鸵鸯鸳"
)

LITERARY_AND_MODERN_L2_PRIORITY: str = (
    "僮兮匏壑奚嫠岖岫怅怡惆愀憩捺旌昃曷棹槊樵樽欤涓渚炫熹眄稔窈窕笃箫缪翳耔肴臾舳舻蛟蜉蝣袅觞谏轼遐遑遨酾阙飏麋麟浏禊渲嗦橘鼹"
    "阪皓遛圳萃沐瘾泸懵鹜兀惬蛳弈薰坂崛氪烊冥狩瑜伽飙缙宕锂凇呦嫦叨馍囿梵赅咪鳝媲呗葩阱莓尬尴馨楠耦窦哔巅晖魅鑫栩媛撸诠薅鲨柚"
    "殡羁毓筚咔髦帷侃氩铍叽曦茉趿睿飓呓醺璞璀璨绌虔鲶卦铮裆饕笫咧嗤罂雯喵腌珲瑷缤咚榄橄拮琦贻铛摒殇噱吒豚靓霆筝恣槟蚝檐掰慵跆"
    "嬷亟嬉粝喃噼绉藓螃藜淇骥悖锢樾嘟稣鳄鱿嗯玺雳奕瀚竺螂蟑悚忏姊於後辄炖煲阈涮腱斓蹩怼嗨潇饪猥黏佟瑕聆骁钛癖罔仨仞侬诩谕谛坨"
    "芮苒荏蒿蓼喱嗷嘈幄彷徨闩咫楫昙曜肽胧腼朦煜熵祉瞌町稞馥鹈鹉鹕鹦蜈籁跬蹊鲫骼麂鼾倩黛梓丿亻亠冖讠酆莺"
)



def is_han_codepoint(cp: int) -> bool:
    """Return True if ``cp`` belongs to a CJK ideograph block."""
    return any(lo <= cp <= hi for lo, hi in HAN_RANGES)


def gb2312_han_levels() -> tuple[list[int], list[int]]:
    """Return ``(level1_cps, level2_cps)`` in canonical GB2312 row-cell order."""
    level1: list[int] = []
    level2: list[int] = []
    for high in range(0xB0, 0xD8):
        for low in range(0xA1, 0xFF):
            try:
                ch = bytes((high, low)).decode("gb2312")
            except UnicodeDecodeError:
                continue
            if len(ch) == 1 and is_han_codepoint(ord(ch)):
                level1.append(ord(ch))
    for high in range(0xD8, 0xF8):
        for low in range(0xA1, 0xFF):
            try:
                ch = bytes((high, low)).decode("gb2312")
            except UnicodeDecodeError:
                continue
            if len(ch) == 1 and is_han_codepoint(ord(ch)):
                level2.append(ord(ch))
    return level1, level2


def format_unicode_range(codepoints: Iterable[int]) -> str:
    """Format a set of integer codepoints into a minimized CSS ``unicode-range``."""
    ordered = sorted(set(codepoints))
    if not ordered:
        raise ValueError("Cannot format an empty unicode-range")
    parts: list[str] = []
    start = prev = ordered[0]
    for cp in ordered[1:]:
        if cp == prev + 1:
            prev = cp
        else:
            parts.append(
                f"U+{start:X}" if start == prev else f"U+{start:X}-{prev:X}"
            )
            start = prev = cp
    parts.append(f"U+{start:X}" if start == prev else f"U+{start:X}-{prev:X}")
    return ", ".join(parts)


def parse_unicode_range(spec: str) -> set[int]:
    """Parse a CSS ``unicode-range`` declaration back into integer codepoints."""
    result: set[int] = set()
    for raw_token in spec.split(","):
        token = raw_token.strip()
        if not token:
            continue
        if not (token.startswith("U+") or token.startswith("u+")):
            raise ValueError(f"Invalid unicode-range token: {raw_token!r}")
        body = token[2:]
        if "?" in body:
            lo = int(body.replace("?", "0"), 16)
            hi = int(body.replace("?", "F"), 16)
            if lo > hi or hi > 0x10FFFF:
                raise ValueError(f"Invalid wildcard range: {raw_token!r}")
            result.update(range(lo, hi + 1))
        elif "-" in body:
            lo_str, hi_str = body.split("-", 1)
            lo, hi = int(lo_str, 16), int(hi_str, 16)
            if lo > hi or hi > 0x10FFFF:
                raise ValueError(f"Invalid range bounds: {raw_token!r}")
            result.update(range(lo, hi + 1))
        else:
            cp = int(body, 16)
            if cp < 0 or cp > 0x10FFFF:
                raise ValueError(f"Codepoint out of range: {raw_token!r}")
            result.add(cp)
    return result


def _chunk_by_sizes(
    items: Sequence[int],
    bucket_sizes: Sequence[int],
    fallback_chunk_size: int = 100,
) -> list[list[int]]:
    """Split ``items`` according to ``bucket_sizes``, skipping 0-char buckets cleanly."""
    chunks: list[list[int]] = []
    cursor = 0
    total = len(items)
    for size in bucket_sizes:
        if cursor >= total:
            break
        if size <= 0:
            continue
        chunk = list(items[cursor : cursor + size])
        if chunk:
            chunks.append(chunk)
        cursor += size
    while cursor < total:
        remaining = total - cursor
        if chunks and remaining <= max(20, fallback_chunk_size // 4):
            chunks[-1].extend(items[cursor:])
            break
        step = min(fallback_chunk_size, remaining)
        chunks.append(list(items[cursor : cursor + step]))
        cursor += step
    return [c for c in chunks if c]


def plan_slices(
    cmap_codepoints: Iterable[int],
    l1_bucket_sizes: Sequence[int] = DEFAULT_L1_BUCKET_SIZES,
    l2_bucket_sizes: Sequence[int] = DEFAULT_L2_BUCKET_SIZES,
) -> list[dict[str, object]]:
    """Partition ``cmap_codepoints`` into 100% disjoint, frequency-tiered slice specs."""
    all_cps = set(int(cp) for cp in cmap_codepoints)
    if not all_cps:
        raise ValueError("Source font contains zero mapped Unicode codepoints")

    punct_cps = sorted(cp for cp in all_cps if not is_han_codepoint(cp))
    han_cps = all_cps - set(punct_cps)

    gb_l1, gb_l2 = gb2312_han_levels()
    gb_l1_set = set(gb_l1)

    # Order Level-1 characters present in the font by modern Chinese frequency
    # first, falling back to canonical GB2312 Level-1 row-cell order for any
    # Level-1 character not in the embedded string.
    seen_han: set[int] = set()
    ordered_l1: list[int] = []
    for ch in MODERN_CHINESE_L1_FREQ_ORDER:
        cp = ord(ch)
        if cp in han_cps and cp not in seen_han:
            ordered_l1.append(cp)
            seen_han.add(cp)
    for cp in gb_l1:
        if cp in han_cps and cp not in seen_han:
            ordered_l1.append(cp)
            seen_han.add(cp)

    # Order remaining Han characters (GB2312 Level-2 + non-GB2312 Han like '飏'):
    # literary & modern active L2 first, then canonical GB2312 Level-2 order,
    # then any extra CJK extensions sorted by codepoint.
    ordered_l2: list[int] = []
    for ch in LITERARY_AND_MODERN_L2_PRIORITY:
        cp = ord(ch)
        if cp in han_cps and cp not in seen_han:
            ordered_l2.append(cp)
            seen_han.add(cp)
    for cp in gb_l2:
        if cp in han_cps and cp not in seen_han:
            ordered_l2.append(cp)
            seen_han.add(cp)
    for cp in sorted(han_cps):
        if cp not in seen_han and cp not in gb_l1_set:
            ordered_l2.append(cp)
            seen_han.add(cp)
    # Catch any leftover codepoint defensively so coverage is strictly 100%.
    for cp in sorted(han_cps):
        if cp not in seen_han:
            ordered_l2.append(cp)
            seen_han.add(cp)

    specs: list[dict[str, object]] = []
    if punct_cps:
        specs.append(
            {
                "id": "punct",
                "tier": "punctuation",
                "label": "CJK punctuation & spacing (with GPOS kern)",
                "preserve_kern": True,
                "codepoints": punct_cps,
            }
        )

    l1_chunks = _chunk_by_sizes(ordered_l1, l1_bucket_sizes, fallback_chunk_size=100)
    rank_start = 1
    for idx, chunk in enumerate(l1_chunks, start=1):
        if not chunk:
            continue
        rank_end = rank_start + len(chunk) - 1
        if idx <= 5:
            tier_name = "han-core"
        elif idx <= 11:
            tier_name = "han-specimen"
        elif idx <= 41:
            tier_name = "han-common"
        else:
            tier_name = "han-l1"
        specs.append(
            {
                "id": f"l1-{idx:02d}",
                "tier": tier_name,
                "label": f"GB2312 Level-1 frequency rank {rank_start}-{rank_end}",
                "preserve_kern": False,
                "codepoints": sorted(chunk),
            }
        )
        rank_start = rank_end + 1

    l2_chunks = _chunk_by_sizes(ordered_l2, l2_bucket_sizes, fallback_chunk_size=249)
    for idx, chunk in enumerate(l2_chunks, start=1):
        if not chunk:
            continue
        if idx == 1:
            tier_name = "han-l2-specimen"
            label = "Specimen & classical literary active Level-2 / extended Han"
        elif idx <= 3:
            tier_name = "han-l2-active"
            label = f"Modern colloquial & literary active Level-2 block {idx - 1}"
        else:
            tier_name = "han-l2-rare"
            label = f"GB2312 Level-2 rare radical block {idx - 3}"
        specs.append(
            {
                "id": f"l2-{idx:02d}",
                "tier": tier_name,
                "label": label,
                "preserve_kern": False,
                "codepoints": sorted(chunk),
            }
        )

    # Hard invariant assertion: 100% disjoint and 100% complete partition.
    seen_partition: set[int] = set()
    for spec in specs:
        cps = set(spec["codepoints"])  # type: ignore[arg-type]
        overlap = seen_partition & cps
        if overlap:
            raise AssertionError(f"Overlapping codepoints in slice {spec['id']}: {overlap}")
        seen_partition |= cps
    if seen_partition != all_cps:
        missing = all_cps - seen_partition
        extra = seen_partition - all_cps
        raise AssertionError(f"Partition mismatch: missing={len(missing)}, extra={len(extra)}")

    return specs


def subset_font_bytes(
    source_font_bytes: bytes,
    codepoints: Sequence[int],
    *,
    preserve_kern: bool,
    flavor: str | None = "woff2",
) -> bytes:
    """Subset ``source_font_bytes`` to ``codepoints`` with exact metric & outline parity."""
    tt = TTFont(io.BytesIO(source_font_bytes))

    # Capture exact vertical & typographic metrics from the master font so
    # subsetting never alters baseline, line-height, or average width by 1 unit.
    orig_hhea = {
        attr: getattr(tt["hhea"], attr)
        for attr in ("ascent", "descent", "lineGap")
    }
    orig_vhea = (
        {
            attr: getattr(tt["vhea"], attr)
            for attr in ("ascent", "descent", "lineGap")
            if hasattr(tt["vhea"], attr)
        }
        if "vhea" in tt
        else {}
    )
    orig_os2 = {
        attr: getattr(tt["OS/2"], attr)
        for attr in (
            "sTypoAscender",
            "sTypoDescender",
            "sTypoLineGap",
            "usWinAscent",
            "usWinDescent",
            "sxHeight",
            "sCapHeight",
            "fsSelection",
            "xAvgCharWidth",
        )
        if hasattr(tt["OS/2"], attr)
    }
    orig_gasp = dict(tt["gasp"].gaspRange) if "gasp" in tt else None

    opts = subset.Options()
    opts.desubroutinize = True
    opts.hinting = True
    opts.recalc_bounds = False
    opts.recalc_timestamp = False
    opts.recalc_average_width = False
    opts.prune_unicode_ranges = False
    opts.prune_codepage_ranges = False
    opts.notdef_glyph = True
    opts.notdef_outline = True
    opts.name_IDs = [0, 1, 2, 3, 4, 5, 6]
    opts.name_legacy = True
    opts.name_languages = ["*"]
    for tbl in ("hhea", "OS/2", "vhea", "gasp"):
        if tbl in tt and tbl not in opts.no_subset_tables:
            opts.no_subset_tables.append(tbl)

    if preserve_kern:
        opts.layout_features = ["kern"]
        opts.layout_scripts = ["*"]
    else:
        opts.layout_features = []
        if "GPOS" not in opts.drop_tables:
            opts.drop_tables.append("GPOS")
        if "GSUB" not in opts.drop_tables:
            opts.drop_tables.append("GSUB")

    subsetter = subset.Subsetter(options=opts)
    subsetter.populate(unicodes=list(codepoints))
    subsetter.subset(tt)

    for attr, val in orig_hhea.items():
        setattr(tt["hhea"], attr, val)
    if "vhea" in tt:
        for attr, val in orig_vhea.items():
            setattr(tt["vhea"], attr, val)
    for attr, val in orig_os2.items():
        setattr(tt["OS/2"], attr, val)
    if orig_gasp is not None and "gasp" in tt:
        tt["gasp"].gaspRange = dict(orig_gasp)

    out = io.BytesIO()
    tt.flavor = flavor
    tt.save(out)
    tt.close()
    return out.getvalue()


def render_sliced_css(
    slices_meta: Sequence[dict[str, object]],
    *,
    font_family: str = "Moonlight Kai",
    url_prefix: str = "./",
    font_display: str = "swap",
) -> str:
    """Render drop-in ``@font-face`` rules for all slices."""
    prefix = url_prefix
    if prefix and not prefix.endswith("/"):
        prefix += "/"
    blocks: list[str] = [
        "/* Luo Web Font Slices (auto-generated by scripts/build_web_slices.py) */",
        f"/* Slices: {len(slices_meta)} | Total codepoints: "
        f"{sum(int(s['char_count']) for s in slices_meta)} */",
        "",
    ]
    # Emit @font-face rules in reverse priority or forward priority?
    # Since all unicode-ranges are 100% disjoint, rule order has zero conflict,
    # and forward order (punct -> core -> common -> l1 -> l2) is crystal clear
    # to read and debug in DevTools!
    for item in slices_meta:
        src_url = f"{prefix}{item['filename']}"
        blocks.append(
            "\n".join(
                (
                    f"/* [{item['id']}] {item['label']} "
                    f"({item['char_count']} chars, {item['woff2_kb']:.1f} KB) */",
                    "@font-face {",
                    f'  font-family: "{font_family}";',
                    f'  src: url("{src_url}") format("woff2");',
                    "  font-weight: 400;",
                    "  font-style: normal;",
                    f"  font-display: {font_display};",
                    f"  unicode-range: {item['unicode_range']};",
                    "}",
                    "",
                )
            )
        )
    return "\n".join(blocks)


def build_web_slices(
    font_path: Path = DEFAULT_FONT,
    out_dir: Path = DEFAULT_OUT_DIR,
    *,
    font_family: str = "Moonlight Kai",
    css_filename: str = "moonlight-kai-sliced.css",
    manifest_filename: str = "manifest.json",
    url_prefix: str = "./",
    font_display: str = "swap",
    clean_stale: bool = True,
) -> dict[str, object]:
    """Build all WOFF2 web slices, ``luo-sliced.css``, and ``manifest.json``."""
    if not font_path.exists():
        raise FileNotFoundError(f"Source font not found: {font_path}")

    source_bytes = font_path.read_bytes()
    source_sha256 = hashlib.sha256(source_bytes).hexdigest()

    with TTFont(io.BytesIO(source_bytes)) as tt:
        cmap = tt.getBestCmap() or {}
        version_name = tt["name"].getDebugName(5) or "unknown"
        upm = int(tt["head"].unitsPerEm)
        metrics_snapshot = {
            "unitsPerEm": upm,
            "hhea": {
                "ascent": int(tt["hhea"].ascent),
                "descent": int(tt["hhea"].descent),
                "lineGap": int(tt["hhea"].lineGap),
            },
            "OS/2": {
                "sTypoAscender": int(tt["OS/2"].sTypoAscender),
                "sTypoDescender": int(tt["OS/2"].sTypoDescender),
                "sTypoLineGap": int(tt["OS/2"].sTypoLineGap),
                "usWinAscent": int(tt["OS/2"].usWinAscent),
                "usWinDescent": int(tt["OS/2"].usWinDescent),
            },
        }

    specs = plan_slices(cmap.keys())
    out_dir.mkdir(parents=True, exist_ok=True)
    if clean_stale:
        for pattern in ("moonlight-kai-*.woff2", "luo-*.woff2"):
            for old_woff2 in out_dir.glob(pattern):
                old_woff2.unlink()
        stale_css = out_dir / "luo-sliced.css"
        if css_filename != "luo-sliced.css" and stale_css.exists():
            stale_css.unlink()

    slices_meta: list[dict[str, object]] = []
    total_woff2_bytes = 0

    for index, spec in enumerate(specs):
        slice_id = str(spec["id"])
        cps: list[int] = list(spec["codepoints"])  # type: ignore[arg-type]
        preserve_kern = bool(spec["preserve_kern"])

        woff2_bytes = subset_font_bytes(
            source_bytes,
            cps,
            preserve_kern=preserve_kern,
            flavor="woff2",
        )
        digest = hashlib.sha256(woff2_bytes).hexdigest()
        short_hash = digest[:8]
        filename = f"moonlight-kai-{slice_id}.{short_hash}.woff2"
        (out_dir / filename).write_bytes(woff2_bytes)

        urange = format_unicode_range(cps)
        size_bytes = len(woff2_bytes)
        total_woff2_bytes += size_bytes

        sample_chars = "".join(
            chr(c) for c in cps[:24] if not chr(c).isspace()
        )[:16]

        slices_meta.append(
            {
                "index": index,
                "id": slice_id,
                "tier": spec["tier"],
                "label": spec["label"],
                "filename": filename,
                "sha256": digest,
                "hash": short_hash,
                "woff2_bytes": size_bytes,
                "woff2_kb": round(size_bytes / 1024.0, 2),
                "char_count": len(cps),
                "preserve_kern": preserve_kern,
                "unicode_range": urange,
                "sample": sample_chars,
                "codepoints": [f"U+{c:04X}" for c in cps],
            }
        )

    css_text = render_sliced_css(
        slices_meta,
        font_family=font_family,
        url_prefix=url_prefix,
        font_display=font_display,
    )
    css_path = out_dir / css_filename
    css_path.write_text(css_text, encoding="utf-8")

    full_woff2_bytes = (
        DEFAULT_FULL_WOFF2.stat().st_size
        if DEFAULT_FULL_WOFF2.exists() and font_path.resolve() == DEFAULT_FONT.resolve()
        else None
    )

    manifest: dict[str, object] = {
        "schema_version": 1,
        "font_family": font_family,
        "font_version": version_name,
        "source_ttf": font_path.name,
        "source_ttf_bytes": len(source_bytes),
        "source_ttf_sha256": source_sha256,
        "full_woff2_bytes": full_woff2_bytes,
        "css_file": css_filename,
        "url_prefix": url_prefix,
        "total_codepoints": len(cmap),
        "slice_count": len(slices_meta),
        "total_sliced_woff2_bytes": total_woff2_bytes,
        "total_sliced_woff2_kb": round(total_woff2_bytes / 1024.0, 2),
        "metrics": metrics_snapshot,
        "slices": slices_meta,
    }
    manifest_path = out_dir / manifest_filename
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return manifest


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Slice Luo-Regular.ttf into frequency-tiered unicode-range WOFF2 chunks."
    )
    parser.add_argument(
        "--font",
        type=Path,
        default=DEFAULT_FONT,
        help=f"Input TrueType font path (default: {DEFAULT_FONT})",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help=f"Output directory for WOFF2 slices, CSS, and manifest (default: {DEFAULT_OUT_DIR})",
    )
    parser.add_argument(
        "--font-family",
        default="Moonlight Kai",
        help='CSS font-family name in @font-face rules (default: "Moonlight Kai")',
    )
    parser.add_argument(
        "--css-name",
        default="moonlight-kai-sliced.css",
        help="Generated CSS stylesheet filename (default: moonlight-kai-sliced.css)",
    )
    parser.add_argument(
        "--manifest-name",
        default="manifest.json",
        help="Generated JSON manifest filename (default: manifest.json)",
    )
    parser.add_argument(
        "--url-prefix",
        default="./",
        help='URL prefix prepended to slice filenames in CSS src: url(...) (default: "./")',
    )
    parser.add_argument(
        "--font-display",
        default="swap",
        help="CSS font-display descriptor (default: swap)",
    )
    parser.add_argument(
        "--no-clean",
        action="store_true",
        help="Keep existing luo-*.woff2 files in --out-dir before writing new slices.",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress human-readable summary output.",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    manifest = build_web_slices(
        font_path=args.font,
        out_dir=args.out_dir,
        font_family=args.font_family,
        css_filename=args.css_name,
        manifest_filename=args.manifest_name,
        url_prefix=args.url_prefix,
        font_display=args.font_display,
        clean_stale=not args.no_clean,
    )
    if not args.quiet:
        print(
            f"Built {manifest['slice_count']} WOFF2 slices covering "
            f"{manifest['total_codepoints']} codepoints -> {args.out_dir}"
        )
        print(
            f"  Total sliced WOFF2: {manifest['total_sliced_woff2_kb']:.1f} KB "
            f"| CSS: {args.out_dir / args.css_name}"
        )
        for s in manifest["slices"]:  # type: ignore[union-attr]
            kern_tag = " [+kern]" if s["preserve_kern"] else ""
            print(
                f"  - {s['filename']:28s} {s['char_count']:4d} chars  "
                f"{s['woff2_kb']:6.1f} KB  ({s['tier']}){kern_tag}"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
