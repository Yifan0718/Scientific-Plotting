# P085 — Communicating Design Intent Using Drawing and Text

## 全文阅读与来源

McCarthy, Matejka, Willis, Fan, Pu，C&C 2024，DOI10.1145/3635636.3664261，会议pp512–519。作者PDF https://cogtoolslab.github.io/pdf/mccarthy_creativitycognition_2024.pdf ，8页，SHA256 `4b8d5c061b0ce345987295c6612485d13e8f82882dc02ff95207e97cafa7b02c`。全部正文、18条参考文献、内置Supplementary Materials两页（CAD DSL、system prompt、payload）已读；4图实际显示p2,4,5,6，另p3公式与p7–8代码布局已实际看。F3又以216dpi上下高清区域核对文本和真实输出。官方ACM/作者资料页交叉核查，未识别额外正式独立补充PDF；补充已在本PDF。

## 研究理解与复现边界的确定

12种CAD由line/arc/circle组成，6–55几何元素，一半可命名对象一半抽象。Designer单独看到target，Maker看不到；Designer可在current CAD上写字/画图但不能修改几何，Maker可改几何。18dyads招募，11完成6trials进入分析，共66trials；不是18dyads全部有效。45位Solo Makers每人回应6trials×4round，给每instruction3个额外响应。Designer30s、text≤200字符；Maker最多120s且30s后可提交。

GPT-4V为论文当时的gpt-4-vision-preview、high detail，输入current CAD+红色Designer批注、文字和控制点；每轮最多5次取首次可解析响应，三次采样。正文p2“Maker’s drawing”与实验定义冲突，按图1和Supplement明确这是Designer的红色instruction；不得把模型在后来版本的能力套入此历史实验。原系统prompt里的输出例3含5参数L，与四参L定义不符；prompt是实验原物，完整历史复现保留并记录，新的实用脚手架应独立修正语法，不能悄悄修原实验后仍称同一prompt。

重要指标源冲突已定位：p3直接打印exp(-element_dist/W)，却称distance、异类/未匹配distance=1并最小匹配。此函数在相同元素时=1、距离变大时下降，与F4越小越好的解释不相容。作者当前datasets页 https://evanthebouncy.github.io/datasets/ 明确区分该小样本与后续大规模mrCAD，不能拿后作数据偷换2024结果。未找到此固定2024小样本对应可验证metric实现，因此本文F4可做视觉结构研究，不能把自行猜的1-exp(-d/W)数值当原始结果再生；F1任务机制和F3原图身份可独立严谨复现。

## F1 — Designer/Maker双场景语义漫画（p2）

左initial round，右subsequent rounds。左Designer头上thought bubble内是完整目标house，ta在蓝色手持绘图界面画红色指令；Maker一手看小屏指令，一手在大白板构造CAD。中间浅蓝箭头把Maker的current CAD反馈给右侧Designer，右Designer在已有CAD上画红色局部修改，再发给右Maker编辑；最后箭头继续循环。真正的漫画结构由身体姿态、手的操作、屏幕的可见对象、target与current的分离、时间分镜共同完成；不能只把人物贴在input/model/output框旁。

Designer绿色名字、Maker蓝色名字并不意味着二者画的几何分别绿/蓝：红色是instruction，黑色是current CAD，浅蓝箭头是通信/反馈。角色眼睛朝向操作对象，手臂和笔尖接近屏幕；同一房子细节变化必须与修改行为一致，不能随机换形状。中间竖细线作为分镜而非系统边界，initial/subsequent两标题轴线一致。原图借左侧思想泡和右上current大板填满主体面积，地面无大面积装饰；两轮操作合成紧凑横向叙事。可重建SVG人物/物体/动作，字体独立TeX无衬线，完整任务描述留caption；图内四段短动作已经足够，无需塞时间/招募数。

原图sans斜体功能标签、sans粗斜体角色名与正文serif并存，风格来自线稿和动作而非“手写字体”。复现字体可以与论文统一数学/罗马符号，同时保持动作词易读，绝不以字形抖动替代手绘。

## F2 — 交流模态三面板（p4）

A按round1–4的100%堆叠柱：红drawing-only、深蓝text-only、红蓝斜线both，第一轮100%含drawing且59.1%also text。斜纹同时表达两个模态，是有意义的纹理；不要把both另着第三色却失去模态关系。底部内置小图例压在第一柱，原图略遮挡，重绘可放A顶部紧凑横排，不扩出大空白。B红线stroke count从约6→3，C深蓝line characters约19→48，中途峰谷保留；不要为了论述“减少/增加”强行单调。B/C单位不同并排各轴，不能合成共享纵轴。图中有误差条但caption未指定SE/CI；精确统计重绘需作者数据和interval定义，不把常见默认CI写进图注。三面板等高、标题字母同基线、浅水平网格便于比较；A纵轴0–1，B/C各自零起只是原设计，是否改善要根据真实数据选择点区间尺度。

## F3 — 四个真实CAD、多round、多响应的密集网格（p5）

四组分别house、Christmas tree、lamp、抽象圆弧对称图；每组四行round，列是target CAD、Designer文字与红色drawing、Paired Maker、Solo Maker1–3、GPT Maker1–3。同一instruction三solo/三GPT不是三轮演化，各round从原paired current状态响应，不可把一列错误地连成独立GPT闭环。左target每行重复让读者就地对照，红画层叠在黑current上；图中空白响应必须保留，不生成漂亮替代品。

house行可见“equal either side of central line”与红中线、后续“still not equal”定位局部对称；tree先整体画、后用语言缩窄与加宽；lamp逐步加线/钻石并规定弧线；抽象对象的红局部曲线和“symmetrical”共同承担意义。不能给这些真实例子加凭空残差热图或把prompt改成更通顺后仍称原样本。视觉优势在共享列、同行相同目标、黑色真实线条与唯一红批注，而非美化每张结果。原多处小字低于最终阅读舒适度，改进可双页/分组主补图并保持整图审查记录；单图复现计数不把四例或某一行拆成四张整图。source有栅格化/控制点小方块，无法以AI补笔变锐当无损重建；有原几何时逐点重画，否则保留忠实源图并给足分辨率。

## F4 — 难度、累计改进和单步收益（p6）

A12target缩略图按元素数排序，柱高是最后round distance而非元素数，顺序不应按柱高重排；纵轴从0起，缩略图是横坐标身份。Bpaired4round均值蓝线叠每target灰线，灰线是不同stimuli而非每个人；全部对象趋势保留。Csolo浅蓝与GPT灰，y为改进量：正值better、负值worse，红虚线0为基准。原正文说change in distance但视觉明确正代表distance减少，若新图用Δd应显式定义d_before−d_after，不能套默认after−before导致方向相反。

F4很好的Visual Punch在C的直接better/worse方向和模型身份直标，收益一眼可读且没有添加夸张效果；定量图完全可以强有力地表达本研究优势。A比B/C宽体现12类别需要空间，不强制等宽三卡片。数值复现资格受上述原公式冲突和误差条定义制约，当前仅供结构学习；不编造数值/置信度填补。

## U1 — CAD DSL与编辑动作（p7，非编号listing）

Line两点，Arc起中末三点，Circle直径上两点，整数点在grid；添加/删除geometry、move control point与图1Maker动作直接对应。主文F1只需“edits CAD”，细节DSL应留TeX附录等宽verbatim，不能把大量语法塞进漫画白板。图注可引用Methods/appendix来完成证据链。

## U2 — 真实system prompt与API payload（p7–8，非编号listing）

41×41、左上(0,0)、control point squares非最终graphics、黑current红instructions、P/L/A/D/V/RL/RA语法完整；prompt末尾原有语法瑕疵需要源忠实记录。p8模型/高分辨率image payload与MAX_RESPONSE_TOKENS变量是当时实验参数，未报具体token值不能猜。正文、TeX appendix和图的分工清晰：图讲人/对象/动作，TeX给实验命令与复现设定。8页末页大面积白纸是附录分页结果，不是图表应主动追求空旷的依据。

## 可复用制作规则与字体/密度验收

从F1提取角色知情范围、动作主体、对象版本、返回路径、场景切分五项并逐项验收；以同一house跨场景的小变化检验语义，而非用随机示例流程。姿态、手笔接触、视线和实际绘制对象都要在最终栏宽仍可读。字体保持精准、文字用独立图层，不让生成器画乱码。F3来自真实任务而不是虚拟好看网格，布局以多方法同一列、同对象同一行、比较尺寸一致、红标注只在instruction列来保证公平。紧密不等于拥挤：允许科学内容占满图域，同时给各行的完整轮廓留间距；不加无意义大边框、图标徽章、3D阴影。后续可执行样例选择F1/F3并依源几何/原图复现。
