# 验收人怎样用少量动作排除错误实现？

首轮采用定向文献检索。沿着 Agent 补丁、主动选试验、蜕变测试、变异测试、人的判读和器件规格查找原论文或厂商原文。优先选报告了方法、反例或对照的来源。未做系统综述，也未合并不同研究的比例。

## 一个已经发生过的假通过

Wang、Pradel 与 Liu 在 [Are “Solved Issues” in SWE-bench Really Solved Correctly?（第 2.2 节，图 1，第 4.1 节表 1）](https://arxiv.org/pdf/2503.15223#page=3) 中报告过一个坐标检查补丁。关闭自动求值时，原程序把合法实数坐标拒掉了。生成的补丁让实数通过，却一并跳过了对虚数的检查。

|固定关闭自动求值|预期修复|直接略过检查|能用来放行吗|
|---|---|---|---|
|重试合法实数|接受|接受|仍分不开|
|再给一组带虚部的坐标|拒绝|接受|若仍接受即可否决|

这是**论文报告的实例**。这里按论文重写了验收预测，没有在本地运行该补丁。该研究对三种工具原先通过基准的补丁运行更完整的开发者测试，又发现先前获放行的补丁中，CodeStory 有 26/311、LearnByInteract 有 23/301、OpenHands 有 19/265 未通过。分母是各工具已获通过的补丁。这个结果说明既有绿灯会漏错，不能拿它估计本仓库的漏检率。两个实现出现差异后，仍须按需求判断谁对。

## 证据怎样改变方法

|原始来源|原作者做了什么|本项目采用的做法与边界|
|---|---|---|
|Golovin、Krause、Ray，[Near-Optimal Bayesian Active Learning with Noisy Observations，第 3–4 节](https://arxiv.org/pdf/1010.3091#page=4)|把假设按最终决策分组，构造了平均切分候选假设却在决策上很低效的反例。|先区分能放行和不能放行。已经有可信违规证据时，定位根因可另行安排。这里没有已知先验或成本模型，不能声称选择最优。|
|Chen、Cheung、Yiu，[Metamorphic Testing，HKUST-CS98-01，1998](https://arxiv.org/abs/2002.12543)|从已有成功输入派生后续用例，利用相关输入输出间的关系继续找错。|反向后次序应反转，但固定错位也能反转。需要独立位置基准。单个锚点只能检查涉及它的错误。|
|Just 等，[Are Mutants a Valid Substitute for Real Faults in Software Testing? (FSE 2014)](https://homes.cs.washington.edu/~mernst/pubs/mutation-effectiveness-fse2014-abstract.html)|在 5 个应用的 357 个真实故障中，发现变异检出与真实故障检出在考虑覆盖率后仍有统计关联。|用注入错误比较方案，再查真实案例。这里的手写故障策略与论文中的语法变异不同，不能推算实际项目的准确率。|
|Liu 等，[EvalPlus，NeurIPS 2023](https://proceedings.neurips.cc/paper_files/paper/2023/hash/43e9d647ccd3e4b7b5baab53f0368686-Abstract.html)|在 26 个模型上扩展 HumanEval 测试，发现先前通过的错误代码，模型排序也会变。|用同批实现比较弱判据和改进判据。增加测试量本身未回答哪一次人工操作最划算。|
|Fraser 等，[Does Automated Unit Test Generation Really Help Software Testers? (2015)](https://philmcminn.com/publications/Fraser2015.pdf)|两次受控实验共 97 人。生成测试提高了覆盖率，没测到参与者发现更多错误。|单列人的实际检出、误拒、待定和时间。研究对象是单元测试工具，不能代替本 Skill 的试验。|
|Rensink、O’Regan、Clark，[To See or Not to See，1997](https://www2.psych.ubc.ca/~rensink/flicker/abs.97.3a.html)|在交替场景间插入短暂空白会让变化难以察觉，文字提示能加快发现。|给人明确观察位置，记录回看与漏看。场景图片实验没有测过本项目的流水灯。|

[Infineon 数据手册第 9 节](https://www.infineon.com/assets/row/public/documents/30/49/infineon-cyusb301x-cyusb201x-ez-usb-fx3-superspeed-usb-controller-datasheet-en.pdf#page=18)是器件行为的直接来源。它区分硬复位、CPU 复位和整器件复位。特定板上命令实际走了哪条路径、主机是否捕捉到断连，要看[该次事件的证据](cases.md)。

## 本轮能回答多少

**机制推断。** 流水灯让每路获得可区分的时间序列。人若能跟上，就可用“下一步该亮哪里”核对物理结果。固定动画也能看起来很顺，临时改方向有助于排查回放，独立起点有助于排查错位。观测只能排除会导致不同可见结果的解释，无法单凭一次成功恢复整条内部因果链。

**直接产出的证据。** [脚本和推导](../experiments/README.md)分别控制了输入帧数、快照输入、判据和观察器。[逐项结果](../experiments/results.md)显示两种两帧方案均检出 864 对，但其中只有一种命中 3↔7。ZIP 对照全部正常时也能假通过。前一个发现让 Skill 先列优先故障，后一个让它检查目标本身以及读者的共同盲点。数据来自固定模型。没有对原硬件、真实生产系统、Agent 使用 Skill 后的表现或人因效率做实测。

**下一轮优先证伪。** 同一时间预算下，短而密的图案是否让人更易漏看，以至于抵消了输入次数的优势？先按[盲测方案](blind-test.md)测验收单的净效果，再随机指定图案区分选择和判读。不要把待定增加误报成检出提升。

[返回项目](../README.md)
