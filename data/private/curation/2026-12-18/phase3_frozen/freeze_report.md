# QMLB4 Phase 3 — 400条真实题内容冻结报告
日期：2026-12-19（北京时间）；版本 real400-content-freeze-v1

## 冻结决定
Owner 已明确通过4条替换、提交两张完成版审核表，并确认独立盲标由本人在未看AI标签的情况下完成（本人声明，而非独立观察）。Owner 同意冻结当前400条内容，保留Evaluate无法进入真实留出集的限制，正式Split前再决定是否额外补充独立真实评估题。本次冻结仅限题目、背景、答案、最终题目Bloom候选裁定、来源和Group；不冻结正式Split，不将答题认知字段或200条独立评估参考标签选择视为完成。

## 核验及修改
- 两份COMPLETED文件各400行、ID与独立审查稿一致；非Owner字段完全一致，独立盲标三个字段均非空且Evidence为原Question或Context的确切片段。
- Owner Decision：231 Accept、169 Revise、0 Hold。169条修改全部实施，共212个字段更新：Bloom Label 30、Rationale 167、Evidence 3、Question Context 9、Reference Answer 2、Question 1。4项先前替换全部保持，未新增或删除题目。
- 原始盲标、AI独立候选、最终裁定及意见完整保存在owner_annotation_ledger.csv；附两份提交文件原始字节拷贝。Rationale中的历史暂定状态移入台账，不作为模型输入的认知理由。
- 11条具体内容修订中，10条涉及题干或Context。补充条件与原印刷文字的区别保存在source_clarification_log.csv；原始盲标针对修改前题目，不能称这10条已经独立盲标修订文本。
- Q408-2022-DSA-041b：参考代码补充成功/失败释放内存；Q408-2024-DSA-041：按非零邻接项统计入度，与逐边减一一致。两段C11代码各4个小样例通过（不是全面正确性证明或内存泄漏检测）；HDLC零位填充结果重新计算与选项A一致。
- 不将源解答补充模型或归一化后的文字称作逐字原题。其他题目继承历史来源审核，本次没有重新目视比对PDF，也没有重新计算原始PDF哈希。

## 统计与一致性
| Bloom | 最终400条 | Train-only | 其余未分配 |
|---|---:|---:|---:|
| Remember | 60 | 21 | 39 |
| Understand | 84 | 38 | 46 |
| Apply | 185 | 94 | 91 |
| Analyse | 53 | 27 | 26 |
| Evaluate | 3 | 3 | 0 |
| Create | 15 | 7 | 8 |
| 合计 | 400 | 190 | 210 |

DSA、COA、OS、CN各100条。318道选择题、82道综合题或独立子题；339个Group，400个唯一ID，规范化Question+Context完全重复0。14字段及顺序与项目接口一致；400条参考答案非空、Evidence均可在题目或Context中找到；Answer Bloom/Answer Evidence/Alignment/Split全部留空。

独立人工盲标与独立AI修订稿标签一致334/400（83.5%），Cohen's Kappa=0.760700（按400个原始盲标、对应修订稿标签计算；这是标注一致性，不是模型准确率）。与最终裁定一致364/400（91%，非独立比较）；最终裁定与原独立AI候选一致370/400（92.5%，非独立模型性能）。混淆矩阵保存于annotation_agreement_confusion.csv。

## 正式实验前限制
- Evaluate 3条全部Train-only，真实Dev/Test无Evaluate；Create未曝光池仅8条。不得报告真实测试集完整代表六类。负责人已接受此限制并决定在正式划分前另行决策是否补充独立真实评估题。
- Group级计数动态规划可实现真实Train200/Dev80/Test120；尚未生成实际Split，也未检查未来600条AI题与真实题的跨组语义重复，不宣称最终Group泄漏为0。当前的190条历史曝光题必须全部Train，其他210条未分配。
- 400条均具备来源定位与继承的文件哈希，但本次冻结没有新增PDF视觉复核。来源公开发布许可未确认，原题、答案及人工审查表保持私有研究用途。
- 200条参考标签评估集需要后续按最终Split和标签来源单独确定；不能用最终裁定与自身比较当成独立金标准确率。
- 未训练模型、未访问外部付费API、未修改Windows本地1000条数据、模型、Prompt及历史实验、未commit/push。

## 输出内容
real_questions_400_FINAL.csv（14字段主接口）；owner_annotation_ledger.csv（保留人工原始盲标与最终裁定）；final_revision_log.csv（所有字段修订）；final_provenance.csv（来源、历史审核、Group、权限与曝光）；source_clarification_log.csv；historical_exposure_register.csv；hold_and_replacement_log.csv；duplicate_and_group_review.csv；annotation_agreement_confusion.csv；freeze_manifest.json；SHA256SUMS.txt；audit（原始表与独立审查记录）；PROJECT_STATUS_PHASE3_FREEZE_APPEND.md；reproducibility（代码测试与构建脚本）。

下阶段：600条AI增强题候选仅用于Train，按认知分布补充高阶任务并审查与真实题的近似/模板泄漏；正式数据划分前选择并冻结独立评估方案。若需替换或新增真实题，必须建立新版本并重新审核，不静默覆盖当前冻结版。
