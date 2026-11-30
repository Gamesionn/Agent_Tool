# structure.json 字段与示例

新增或更新节点、边时沿用下列格式。模板内的电商示例展示了多条调用、测试和外部依赖。

| 位置 | 填写约定 |
| --- | --- |
| `meta` | `project` 为显示名，`root` 为目标工程绝对路径。记录技术栈、入口、ISO 8601 生成时间和阅读状态。Git 工程用 `base_commit` 保存已核对的提交，非 Git 工程可留空。 |
| `nodes[]` | ID 跨更新保持稳定，`kind` 取 `feature`、`object`、`service`、`module`、`external`。填写名称和职责，可保留 `tags`。 |
| `entry`、`files[]` | 项目内路径相对 `meta.root`。入口供双击跳转。每个文件写一句职责，关键函数写名称、行号和行为。`lines` 从 1 开始，可写单行或范围。可选的 `tested` 格式为 `文件:行号`，表示已定位到相关测试。 |
| `edges[]` | `source` 与 `target` 引用节点 ID。每条新边给独立 ID，包含并行边。所有图元素共享一个 ID 空间，`__isolated_region__` 为模板保留。 |
| `kind`、`label`、`confidence` | 关系类型取 `call`、`import`、`extend`、`data_flow`、`depend`。标签写明参与的符号。已验证填 `confirmed`（旧模型缺省值），推断填 `inferred` 并在标签中加 `?`。 |
| `via.from`、`via.to` | 各含 `path`、`symbol`、`lines`。调用关系的起点记实际调用行，终点记被调定义行。外部依赖没有本地定义时保留符号名，路径和行号留空，其节点可用空文件列表。 |
| `edges[].evidence` | 可选字符串。写下实际支持关系的代码事实。对于推断，说明还缺哪段证据。源码位置复用 `via`。 |
| `tours[]` | 可选数组。每条路线有 `title` 和有序的 `steps`。每一步用 `edge` 引用图中的边，用 `note` 解释这一站看什么。步骤可回到分支起点，阅读顺序由作者指定。 |

下面的模型可直接作为生成脚本的输入。路径和行号为示例值。

```json
{
  "meta": {
    "project": "订单服务",
    "root": "/work/shop",
    "tech_stack": ["Python"],
    "entry_points": ["app.py"],
    "generated_at": "2026-01-01T00:00:00Z",
    "read_complete": true,
    "base_commit": ""
  },
  "nodes": [
    {
      "id": "checkout", "name": "结算", "kind": "feature",
      "summary": "接收订单并请求保存。",
      "entry": {"path": "app.py", "lines": "8-11"},
      "files": [{
        "path": "app.py", "summary": "提供下单入口。",
        "functions": [{"name": "checkout()", "lines": "8-11", "summary": "校验订单后调用仓储保存。", "tested": "tests/test_checkout.py:14"}]
      }]
    },
    {
      "id": "orders", "name": "订单仓储", "kind": "object",
      "summary": "将订单写入存储。",
      "entry": {"path": "repo.py", "lines": "3-6"},
      "files": [{
        "path": "repo.py", "summary": "实现订单持久化。",
        "functions": [{"name": "save()", "lines": "3-6", "summary": "写入订单记录。"}]
      }]
    }
  ],
  "edges": [{
    "id": "checkout-save", "source": "checkout", "target": "orders",
    "kind": "call", "label": "checkout() → save()", "confidence": "confirmed",
    "evidence": "checkout() 校验订单后将其传给从 repo 导入的 save()。",
    "via": {
      "from": {"path": "app.py", "symbol": "checkout()", "lines": "10"},
      "to": {"path": "repo.py", "symbol": "save()", "lines": "3"}
    }
  }],
  "tours": [{
    "title": "订单从哪里写入存储？",
    "steps": [{"edge": "checkout-save", "note": "从入口的调用行进入仓储，核对存储操作接收的订单。"}]
  }]
}
```
