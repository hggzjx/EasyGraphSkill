# EasyGraph Skill

[English](README.md) · **简体中文**

在 Codex 中输入 `$easygraph`，用中文或英文描述你想研究的网络问题。这个 Skill 会指导 AI 选择图模型和算法，编写 Python 代码并核对结果。你也可以用它排查 EasyGraph 报错、迁移已有分析代码，或估算换用其他计算后端的开销。

**Skill v0.3.1** · **Python-EasyGraph 1.6.3** · [主入口](SKILL.md) · [验证结果](VALIDATION.md)

## 在 Codex 中安装

首次安装时，将仓库克隆到 [Codex 的用户级技能目录](https://learn.chatgpt.com/docs/build-skills)中。请保留 `easygraph` 文件夹名称及内部目录结构，方便 AI 从 `SKILL.md` 找到相关文档和脚本。

```bash
git clone https://github.com/hggzjx/EasyGraphSkill.git "$HOME/.agents/skills/easygraph"
```

先激活项目的 Python 环境。如果已经装好本项目验证过的库版本，可以跳过第一条命令。第二条命令用来检查当前解释器实际加载了哪个包。

```bash
python -m pip install "Python-EasyGraph==1.6.3"
python -B "$HOME/.agents/skills/easygraph/scripts/check_environment.py"
```

Python 代码中使用 `import easygraph`。运行前请先查看代码。随附的[诊断脚本](scripts/)在本地运行，无需凭据或模型服务，也不会自动安装软件包。部分示例需要额外依赖，详见对应的专题文档。

## 用四个节点试一试

把下面这段话发给 Codex 即可，无需准备数据文件。

```text
$easygraph 创建一个包含 A、B、C、D 四个节点的有向图。
通行成本为 A → B = 2、B → C = 3、A → C = 9。
计算从 A 到每个节点的最低成本。用 JSON 返回结果，不可达的节点用 null 表示。
请给出 Python 代码并核对计算结果。
```

结果应保留全部四个节点。

```json
{"A": 0, "B": 2, "C": 5, "D": null}
```

从 A 经 B 到 C 的成本是 5，低于直达的 9。D 没有任何连边，从 A 无法到达，因此它的值为 `null`。具体调用方式见[最短路径示例](references/graph-analysis.md#construct-without-losing-graph-meaning)。

## 技能说明卡

| 项目 | 说明 |
| --- | --- |
| 输入 | 可以提供研究问题或现有代码、数据及其说明。请说明节点、边和权重的含义，以及对工具、数据使用、计算后端和输出格式的要求。 |
| 输出 | AI 会解释选择图模型和指标的理由，提供可运行的代码或诊断建议，并将计算结果对应到原始节点 ID。它还会说明主要假设、验证结果和未能执行的步骤。 |
| 结果解读 | 从网络结构可以看出谁连接了不同群体。要判断这些人是否影响了他人的行为，还需要额外证据。 |
| 项目来源 | [hggzjx/EasyGraphSkill](https://github.com/hggzjx/EasyGraphSkill) 是社区项目。引用 EasyGraph、NVIDIA 等项目的资料，不代表本项目获得了这些项目的官方审核、签名或背书。 |

AI 根据问题按需查阅 [13 份专题文档](references/)。你也可以按任务直接查看。

- 确定分析目标和指标时，查看[图建模](references/modeling-guide.md)和[算法选择](references/algorithm-selection.md)。
- 识别连接不同团队的成员或划分群体时，查看[社会网络](references/social-network-analysis.md)、[结构洞](references/structural-holes.md)和[社区发现](references/community-detection.md)。
- 需要保留群组成员关系、原始 ID 和属性时，查看[超图](references/hypergraphs.md)和[数据转换](references/data-interop.md)。
- 检查计算后端、估算内存或排查异常结果时，查看[运行与加速](references/execution.md)和[故障排查](references/troubleshooting.md)。

## 验证与维护

[验证记录](VALIDATION.md)覆盖 Linux x86-64 平台上适用于 CPython 3.11 的安装包。v0.3.0 验证时有 32 项检查通过，另复现了 EasyGraph 1.6.3 的 7 项已知偏差。v0.3.1 更新了 Skill 描述，沿用了这批验证结果。你可以在自己的环境中重新运行检查。

```bash
python -B "$HOME/.agents/skills/easygraph/scripts/smoke_check.py" --all
```

HIF 示例跳过了格式规范文件的下载，无法据此判断数据是否符合 HIF 规范。其他平台、大规模图计算、生产环境训练和 GPU 加速需要单独测试。即使语言模型运行在 GPU 上，也需要另行确认 EasyGraph 是否调用了 EGGPU。

更改支持的库版本时，请更新[来源与版本记录](references/sources-and-versions.md)并重新运行文档中的检查。[任务用例](evals/evals.json)和[双语触发用例](evals/trigger-evals.json)包含预期答案，仅用于评测，请勿放入日常分析的提示词。
