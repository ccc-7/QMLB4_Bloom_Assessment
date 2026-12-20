# OCR能力实际验证
- 执行环境：Linux，Python 3.12.16，PyMuPDF 1.26.6，Tesseract 5.5.0；非用户Windows的bloom环境。
- PyMuPDF 18份PDF均成功打开，172页全部渲染。全卷get_text()去空白字符数为0。
- Tesseract --list-langs仅eng、osd；中文chi_sim实测退出码1，缺语言数据，见chi_sim_failure.txt。eng模式虽然返回码0，但中文被转成无意义拉丁字符，见实际原始输出；不能用于中文真题可靠转录。
- 最小替代流程已实际完成12条：PDF逐页渲染 → AI直接视觉阅读 → 逐题中文转录（保留选项）→ 将图/表结构化为无答案泄漏Context → 对照年度答案表和解答页 → 英文忠实翻译 → AI候选标注 → 独立人工复核。
- 未安装依赖、未调用付费外部API。批量阶段推荐先确认已有Windows中文OCR（chi_sim/PaddleOCR等）能力和安装授权；没有时继续分批人工/AI视觉转录，优先选文字、清晰公式、可无损文字化的图表。不可辨识时Hold，严禁补猜。
