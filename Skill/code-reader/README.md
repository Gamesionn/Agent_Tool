# code-reader · 代码工程结构梳理

在目标工程里说「梳理这个工程的结构，生成可以跳到源码的调用图」。模型从入口追踪关键调用，把功能、实现文件和函数行号整理成可续读的结构模型。可以先打开 [示例结构图](preview.html) 看交互效果，示例中的源码路径为演示路径。

## 使用与续读

复制 skill 时保留 `SKILL.md`、`references/`、`script/` 和 `html/` 的相对位置。在目标工程中调用，或在请求中给出工程路径。产物默认放在目标工程根目录。

| 文件 | 用途 |
| --- | --- |
| `.codegraph/graph.html` | 浏览功能、搜索函数、沿连线定位调用点 |
| `.codegraph/report.md` | 阅读主要职责、调用链、覆盖范围和未确认关系 |
| `.codegraph/structure.json` | 保存可更新的结构模型 |
| `.codegraph/state.md` | 记录下一步、待读队列与上次核对的代码版本 |

同一会话可以连续处理多批文件。换会话时可说「请读 `.codegraph/state.md` 和已有模型，从下一步继续」。代码变动后可说「更新结构图」，已有 Git 基线时会核对提交和本地工作区的改动。

## 查看或重新生成结构图

在浏览器中打开 `graph.html`。单击节点查看职责、文件、函数及入边和出边。双击节点打开入口，双击连线打开调用位置，双击侧栏的函数或测试标签打开对应行。源码跳转使用 VS Code 的 `vscode://` 协议，节点面板也提供「复制路径」。

第一次看工程时，可以从工具栏的「阅读路线」选择一个业务问题。例如在示例中选择「登录时如何查到用户？」，按侧栏的两步从登录函数读到仓储查询。单击图中任一连线也可查看关系依据与两端的源码位置。已有模型可以按需补充路线，未填写路线时工具栏会隐藏该选项。

图数据内嵌在 HTML 中。默认页面从 CDN 加载 Cytoscape.js。需要离线浏览时，将模板顶部所引用版本的 `cytoscape.min.js` 放到输出 HTML 旁，把模板的脚本地址改为 `./cytoscape.min.js` 并重新生成。

已有模型时，可在目标工程根运行以下命令，只重新生成 HTML。

```sh
python "<skill目录>/script/build_graph.py"
```

完整工作流程见 [SKILL.md](SKILL.md)，字段和输入示例见 [结构模型](references/structure.md)。

阅读路线借鉴了 CodeTour 将阅读步骤绑定到源码位置的做法，关系详情借鉴了 Sourcegraph 的定义与引用导航。大型工程按当前问题筛选符号的阅读策略参考了 Aider 的仓库地图。[CodeTour](https://github.com/microsoft/codetour) · [Sourcegraph Code Navigation](https://sourcegraph.com/docs/code-navigation) · [Aider Repository map](https://aider.chat/docs/repomap.html)
