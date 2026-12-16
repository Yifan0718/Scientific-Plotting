# P034 — DreamFusion: Text-to-3D using 2D Diffusion

## 阅读来源、覆盖与科学结构

固定来源 arXiv:2209.14988v1，18 页，SHA256 `4473f1693549e74ae651447936a959ce010ee988a943165a8df907c2e2d9fdcb`。逐页读完主文第1–9页、全部references第10–14页及A.1–A.5第15–18页；实际显示图表页2、4、5、7、8、9、15、18。共9个figure、1个table；F7/F8是伪代码内容，按原文figure编号各计一次，不重复算listing。内部子图、视图与小窗不扩充整图计数。

作者项目 https://dreamfusion3d.github.io/ 与 arXiv https://arxiv.org/abs/2209.14988v1 交叉核对；项目paper指向同一18页版本。正式附录A.1–A.5在固定论文内，`formal_materials_status=IN_MAIN_DOCUMENT`。OpenReview页面/API本次返回验证/403，未把未取得的附件写成已读，项目视频和交互画廊未计入实际阅读证据。

本文把冻结的Imagen 64×64基础扩散模型变成可微生成器的优化信号，每条文本提示从随机初值单独训练一个NeRF。更新θ而冻结φ；SDS为 `w(t)(ε̂φ−ε)∂x/∂θ`，省去U-Net Jacobian，减去所注入噪声发挥control-variate作用。每步独立采样t，不是DDPM的单调降噪轨迹。原模型是Imagen，不是Stable Diffusion；不使用超分辨率级联。

NeRF产生density与albedo，normal为负的归一化density梯度，加入随机点光与ambient分量后渲染。textureless把albedo设白，仍保留法线和光照。默认实现是分布式Shampoo，4个TPUv4 chip每芯片每步一视图，15,000步约1.5小时；示意SGD公式不等于实际optimizer。附录的协方差 `λΣ²I` 按人为尺度退火，不能沿用mip-NeRF相机像素足迹解释。前1,000步ambient-only；之后75%采用diffuse，其中50%textureless，即总体37.5%。每步噪声t取0.02–0.98，CFG采用 `(1+ω)conditional−ω unconditional`，ω=100。不同库的guidance scale定义必须换算。

153个object-centric COCO prompt的CLIP R-Precision衡量文本检索一致性，多数条件每提示2seed；不是3D Chamfer、PSNR或真实几何误差。几何优势由textureless renders与其检索结果共同呈现。T1的L/14 Color上baseline 82.9高于本文79.7，而Geo本文58.5对1.4优势明确。图注直接说明比较优势和实验定义。

## 字体、TeX与密度

实际正文NimbusRomNo9L约9.96bp，数学Computer Modern，代码Inconsolatazi4；F2/3含Times New Roman/CM，F5方法名CMU Serif，F6定量部分DejaVuSans。原文并非统一字体系统：F1 prompt约6.97bp，F3数学约6.50bp/下标4.55bp，F5长prompt约4.32bp，F6刻度8.48bp/legend6.49bp。保留serif/sans/mono切换能力，但成稿以论文class的正文和数学字体确定主方案，按最终物理尺寸验收，不能因优秀原图也小就接受不可读标签。

长推导、完整prompt、训练超参数与完整协议写入TeX正文/图注，图内保留方法名称、可追踪变量、条件和局部动作。数学与文字独立可选文本层，图像像素层不生成文字。阵列依照原文把同一例子的视图收紧、不同例子稳定分隔；空白承担组别功能，不扩大外边界。

## F1 结果能力画廊（PDF p2）

**原图事实。** 3列×7行共21个资产，每个有两个彩色视角、一个textureless、一个normal视图，合计84个可见视图。短prompt置于单元下，`* / † / ‡` 在caption解释摄影前缀。动物、食物、建筑、交通工具和组合行为覆盖不同概念，体现生成范围。这是结果画廊，不是方法架构，也不是手绘图。

**优点与问题。** 大彩色图形成视觉焦点，右侧几何小图提供结构证据；重复结构让21例保持紧密、有序。鲜绿/青紫背景是实际生成结果，不属于可任意中性化的排版配色。6.97bp prompt和小前缀符号缩入单栏后容易失效。

**复现及验收。** 以 `(prompt_id,view_id,render_mode)` manifest绑定原资产，逐项检查21×4及几何与对象的对应。不重新生成或修饰结果像素。标签需要变大时扩大版面或用短编号对应TeX完整prompt附表，不能静默删例子。caption主句直接陈述文本产生多样3D对象及跨视图外观/几何，随后解释四视图。新增imagegen资产不得充当原论文结果。

## F2 DDPM与SDS的参数化比较（PDF p4）

**原图事实。** 两个并列浅蓝面板，左侧像素空间ancestral sampling沿zT→zt→zt−1→z0；右侧半幅青蛙参数θ经 `x=(flip(θ),θ)` 形成对称图像，并由loss回传θ。对称生成器只是二维教学示例，DreamFusion三维场景没有这个对称约束。

**优点与问题。** 青蛙的对象状态本身解释参数化，反馈箭头解释方法差异；不靠无关图标装饰。图像资产与精确矢量算子构成标准示意，并非手绘线条。底部更新公式较小，容易把示意SGD误当默认训练器。

**复现及验收。** 两面板同高、对应动作对齐，前向与回传用线型和箭头区分，明确DDPM递减t与SDS每步随机t。对称性只标在局部示例。图内保留一条更新关系，推导和实际Shampoo放正文。可转成同一对象的状态叙事，但需要语义关系、对象姿态及整体笔触共同成立，不能仅把方框边缘改粗糙就宣称手绘。

## F3 DreamFusion方法总览（PDF p5）

**原图事实。** 粉色NeRF区含density τ和albedo ρ；density负梯度产生normal n，随机light与法线得到shading，再与albedo形成color c，由随机camera渲染。青色冻结Imagen区含text encoder与U-Net；噪声加到rendering，预测ε̂减注入ε，更新方向返回NeRF。孔雀同一对象贯穿density、normal、albedo、shading、color、rendering，全是语义状态而不是贴纸。

**优点与问题。** 两种柔和区域色区分训练范围，锁图标与返回箭头协同；对象连续性降低跨模块理解成本。P(camera)/P(light)端点靠近立方体细框，数学下标小，浅灰箭头缩小后偏弱。图片本身不是漫画角色，线条仍为精确矢量。

**复现及验收。** SVG端口/连接层、透明raster资产层、独立TeX公式/标签层分开；先登记完整有向依赖再布局。逐项检查negative density gradient、冻结U-Net、`ε̂−ε`、stopgrad和θ更新终点。简化成NeRF→Diffusion→output会丢掉随机渲染与几何机制，不能算完整复现。两色加锁和线型即可表达训练状态；长caption不烘焙进图内。原图良好密度来自对象状态紧邻、两个功能区域和底部短返回路，不能擅自把各状态放到大空画布上。

## F4 提示词组合与多视角（PDF p7）

**原图事实。** 九个prompt节点各四视角，共36个图像视图。上排五节点从squirrel经摄影、夹克、摩托车、冰面逐步扩展；下方四个分支改变材质、服装动作、乐器或场景。箭头表示prompt编辑关系，每条prompt对应独立随机初始化训练的NeRF，不证明同一模型被连续增量编辑。

**优点与问题。** 大图下紧贴三个小视角，少量面积呈现3D一致性；分支的空间邻近真实表达编辑关系。旋转箭头文字偏小，后续节点仅有变更短语，完整prompt必须由路径恢复。

**复现及验收。** manifest存完整prompt、parent、变更短语、场景seed和视角序列；图上短动作标签、TeX caption说明各节点独立生成。箭头不可误画成参数回写。四视角位置比例一致，边不压像素，分支间距依据标签实际长度分配。若采用语义漫画，对象属性变化是主干而非框图外装饰，仍保留独立生成的科学含义。

## F5 跨方法定性比较（PDF p8）

**原图事实。** 四方法行×三prompt列，共12张：Dream Fields、reimplementation、CLIP-Mesh、DreamFusion，三类对象为城堡、粉花瓶、汉堡。背景和风格属于各方法原结果，不能为了统一视觉涂白。

**优点与问题。** 紧密网格和固定本文最后一行使结构改善直接可读。方法标签多次换行，最长prompt缩到约4.32bp，已不宜沿袭；方法名字CMU Serif与正文Nimbus也可统一。

**复现及验收。** 同prompt严格配对，方法间采用相同显示尺寸和处理，不对本文单独锐化/去背景/增强颜色。完整prompt移TeX列示，图内短主题及ID，统一字体。可对城堡尖顶、花茎或汉堡层次添加同步ROI，保持语义区域、比例和变换一致；没有逐像素GT的生成任务不能凭空做残差heatmap。保留全部12个结果，公共caption直接强调结构和条件匹配优势，方法协议另用一句清楚定义。

## F6 消融定量与定性的证据闭环（PDF p9）

**原图事实。** 左侧三种render type×五个累积配置，共15根零起点R-Precision柱，白到深蓝；右侧三行render mode×四列(i)–(iv)，共12张bulldog。图例依次Base、+ViewAug(i)、+ViewDep(ii)、+Lighting(iii)、+Textureless(iv)。右侧(i)对应+ViewAug，caption的“base method (i)”是右面板局部基准，不能与左面板白色Base合并。颜色分数随组件增加下降、几何分数上升，需完整呈现。

**优点与问题。** 累积顺序色与几何结果逐列改善对应；零基线正确保留量值。DejaVuSans刻度与serif正文有差异，legend更小；右侧行名依赖长caption，容易错配。

**复现及验收。** 用配置ID绑定两面板，明确第一视觉列+ViewAug；保留15柱与12图，加短行标签。完整配置用稳定深色和简明几何收益标注。正文“+12.5%”指shaded项，精确绘图应从原始数据验证百分比/百分点定义；不得把估读像素变成假精确小数或补造误差棒。公共caption主句直接陈述view-aware、illuminated、textureless训练增强几何，完整训练解释留正文。

## F7 Ancestral sampling伪代码（PDF p15）

**原图事实。** t按linspace降低，预测ε̂；t>tmin时采噪声并DDPM update，最后Tweedie估计x。蓝keyword、绿comment、黑代码与灰竖线，等宽Inconsolata约8.97bp。

**优点与已闭合问题。** 少量语法色便于扫读，比IDE截图紧凑。最后调用`t_min`与先前`tmin`不一致，属于原图拼写错误；长comment折成末尾单词行。

**复现及验收。** 用TeX代码环境保留可选文本、缩进和少量语法色，与F8同宽同字号。统一tmin并在溯源记更正，不能称官方程序已执行。行宽与续行缩进预先设定，额外解释和参数含义留正文，灰度下keyword层级仍清楚。

## F8 SDS伪代码（PDF p15）

**原图事实。** 初始化generator/optimizer，加载冻结diffusion，每步独立随机t，构造noisy rendering；以`stopgradient[epshat_t−eps]`与x内积对θ求梯度。generic `uniform(0,1)`是概念伪代码，实际NeRF取0.02–0.98。

**已证据闭合错误。** caption的显式VJP写成`weight(t)*(-epshat_t-eps)`，与同图代码`epshat_t-eps`、Eq.3以及附录Eq.16冲突。复绘采用一致定义 `g=J_g(θ)^T[w(t)(ε̂φ−ε)]`，按VJP维度明确转置，不照抄错误负号。回传经过renderer/generator，不进入冻结U-Net。

**视觉及验收。** 与F7共享代码字体、色与左对齐，comment保持短句，不把推导塞进代码图。变量θ/φ/ε/x与正文一致；正式算法、超参数表留TeX。这一公式核验不等于运行了Imagen或完成训练验证。

## F9 Guidance×seed扫描（PDF p18）

**原图事实。** 五列guidance25/50/75/100/250，两prompt各两seed（上组4/5，下组3/4），20张彩色主图，逐张右下角textureless小窗，共40个可见单元。seed不是全图相同两值；CFG约定需保留本文定义。

**优点与问题。** 列对齐能沿行判断guidance影响，固定小窗把几何证据紧贴外观；两prompt用很窄组缝分开仍可辨识。小窗不重复长标签、完整prompt移caption有益密度。250不在每张图上都最佳，不能固定最右列“best”。

**复现及验收。** `(prompt_id,seed,guidance_definition,ω,view,render_mode)` manifest核对20×2完整性，每行相机/显示比例一致，小窗大小位置固定。保留真实seed编号，不补虚构格子；一次legend说明小窗。caption直接写所示较强guidance改善对象结构和条件匹配，seed多样性细论放正文，不重复方法限制作尾巴。

## T1 CLIP R-Precision比较（PDF p8）

**原图事实。** 五行包括GT Images、Dream Fields、其reimplementation、CLIP-Mesh、本文；三CLIP backbone各Color/Geo。GT是二维COCO检索参照，缺Geo用dash，不能填零。CLIP-Mesh L/14 Color的dagger表示仅1seed；reimplementation B/16括号(99.9)/(0.8)表示训练评估同CLIP条件。括号和dagger是协议数据，不是可删装饰。

**优点与问题。** 分层表头、少量横线无竖线、bold列内最优，结构清楚。本文L/14 Geo 58.5对1.4为+57.1个百分点，可作为精确收益锚点；同列Color baseline82.9仍保留粗体，不假称本文所有指标胜出。GT参照不应与学习方法混排成同一竞争排名。

**复现及验收。** TeX booktabs/siunitx重排分组表头、数字对齐、dash、括号和脚注，绝不截图表格。转图只比较同backbone/render mode，缺值保留缺失，原表数值可直接录入并独立回核。caption用简短事实解释实验协议，主句聚焦明确几何提升，不加入无关防御措辞。

## 绘图建议

对象贯穿多个物理量/状态，能构成有效语义图；是否手绘还须对象形态、线条、叙事与排版共同成立。论文中图像资产、标准框图、代码图和结果阵列属于不同视觉类别，不以卡通对象外观混淆分类。密度借鉴原文的“例子内部紧、组间稳定间隔”，缩小后过小标签需重排而非沿袭。梯度方向、冻结范围、prompt关系与seed条件必须由全文和代码/公式交叉核验。图注突出真实优势，推导、完整prompt与实现细节留TeX，图中只放承担读图功能的文字。
