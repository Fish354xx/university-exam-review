# 断点恢复

每个课程项目独立保存恢复状态于 `.review-work/.review-progress/state.json`，中间产物放在 `.review-work/` 下，沿用已有有效文件。调用 `scripts/checkpoint.py`（相对于 Skill 根目录），该脚本仅依赖 Python 标准库。

旧布局项目若仅存在 `result/.review-progress/state.json`，脚本仍能读取旧状态。迁移时先校验原有检查点，将本次最终 PDF 以外的已确认生成产物移至 `.review-work/`，按相对路径更新检查点的输入及输出映射，并重新计算受路径变更影响的依赖摘要；不得把原本失效的单元标记为有效。迁移后再次检查状态，保留原始检查点备份。

## 工作单元与依赖

根据实际资料和章节建立稳定的工作单元 ID，例如 `extract:lecture-02:p1-10`、`map:chapter-02`、`write:chapter-02`、`assemble:pdf`、`verify:pdf`。每个单元可有多个输入、产物和前置单元。

- 识别资料：按实际文件及合理页码批次保存文字、图像、公式和题目识别结果，以及原始页码。
- 知识体系与习题匹配：保存资料清单、知识点清单、习题清单以及章节映射，记录其依赖的提取单元。
- 讲义编写：每完成一章即保存可独立读取的排版源文件（例如 Typst 章节文件）、配图及相关习题裁图，然后记录该章检查点。
- 合并与排版：记录完整 PDF、排版源文件及模板依赖。
- 验证：保存实际验证报告（可打开性、目录链接、全部页面渲染、引用、知识点和习题覆盖情况及尚存问题），通过后记录最终验证单元。

## 使用脚本

以下命令在课程项目的根目录执行，`SKILL_ROOT` 表示 Skill 的实际路径。各文件参数均采用项目根目录下的相对路径，支持重复使用。

```text
python SKILL_ROOT/scripts/checkpoint.py status
python SKILL_ROOT/scripts/checkpoint.py record "extract:lecture-02" --input "课程PPT/lecture-02.pdf" --output ".review-work/extracted/lecture-02.txt"
python SKILL_ROOT/scripts/checkpoint.py record "write:chapter-02" --dep "extract:lecture-02" --output ".review-work/chapters/chapter-02.typ"
python SKILL_ROOT/scripts/checkpoint.py check "write:chapter-02"
```

按需重复 `--input`、`--output`、`--dep`，涉及模板、编写规则、考试范围等变化时，可把对应项目内配置或模板文件作为直接输入。记录使用原子写入，文件以 SHA-256 校验；校验时递归检查前置单元，因此修改课件、删除中间文件或更改已记录产物会使相关下游单元失效。

## 恢复顺序

1. 读取 `status` 与现有 `.review-work/`、`result/`，确认已存在的产物及待处理范围。检查点不存在时，核对旧产物与当前输入、规则及范围，确认可靠后补记检查点；现有产物不可验证时只重做相应单元。
2. 完成每个批次或章节后实际检查产物可读性、范围与质量，再调用 `record`。仅在真正完成后记录，正在处理或失败的单元保持待处理状态。
3. 重新进入时检查所需单元，逐个复用有效单元。新增、删除或修改源文件时重新生成资料清单，增量刷新相关单元与受影响下游内容。用户明确修改要求时，按受影响范围重做相应单元，利用未受影响的识别结果。
4. 处理异常时保留已验证的结果和未完成单元的信息，尝试可行的恢复方法。若某单元遇到权限或工具阻碍，先处理可独立完成的单元。长流程应将进度写入项目文件，避免只保存于对话。
5. 完成合并和验收，重新校验最终 PDF 及验证报告后才交付。若已记录的 `verify:pdf` 有效，同时用户要求和资料未变，可直接返回已验证的最终 PDF。

每次重新启动工作均重新扫描四个规定输入目录的文件清单，确认新增和删除的文件、考试范围及当前 Skill 规则。检查点的有效性意味着记录的文件与依赖未变，内容是否完整仍由资料清单和质量检查判断。已有中间资料、验证报告和旧版 PDF 应保留在 `.review-work/`，用户明确要求清空测试项目时例外。
