# FEAT-104：装配组件按 label 移除

类型：功能

优先级：P2

分类：**已有修复但待验收**。0.54.0 交付装配组件按 `label` 移除；WorkBuddy 黑盒待验。

状态：已有修复但待验收

目标版本：0.54.0（已交付）；WorkBuddy 黑盒待验

来源：0.52.0 反馈 §5，见 [反馈修复计划](BUG-205.md)。

将 `assemble_component` 时使用的业务标签以 `label` 传给 `creo_remove_component` 或同名计划操作。保留现有 `component` 标签/特征 ID 入口，两者必须且只能给一个。验证两种入口生成同一原生操作，空输入、重复输入及不合法标签提交前拒绝。实机用新建装配验证剩余组件、源文件及保存重载。

按日期追加的验收/证据记录与历史登记已归档，原文见 `git show c7cb797a:docs/work-items/FEAT-104.md`。
