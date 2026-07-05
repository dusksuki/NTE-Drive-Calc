# 扩展指南

本文给出新增算法、页面、配置字段和识别规则时的落点。扩展时优先复用现有契约，避免让 UI、OCR 和分配算法互相直接依赖。

## 新增分配策略

新增策略时先看 `src/optimizer/contracts.py`。策略入口应接收候选池、角色优先级、自定义套装和偏好配置，并返回统一的配装结果结构。

推荐步骤：

1. 在 `src/optimizer/strategies.py` 中实现策略类，复用 `BaseDispatchStrategy` 的套装解析、词条优先级、卡带预分配和矩阵构建工具。
2. 在 `src/optimizer/dispatcher.py` 注册新的策略模式。
3. 在 `src/optimizer/contracts.py` 扩展允许的策略模式。
4. 为候选池筛选、失败结果和配装结果补测试。

不要让策略直接读取截图、窗口状态或 PySide 控件。策略只处理模型对象和普通字典。

## 新增主窗口页面

主窗口导航由 `src/ui/navigation.py` 管理。新增页面时使用稳定 key，不要依赖当前索引位置作为业务标识。

推荐步骤：

1. 在 `src/features/<feature>/page.py` 中实现页面构建函数。
2. 在 `src/ui/app.py` 导入或安装页面方法。
3. 在 `src/ui/navigation.py` 的 `NAV_ITEMS` 中追加导航项。
4. 如果页面有运行时刷新需求，提供刷新方法并写入导航项。
5. 添加测试确认 key、索引和刷新入口稳定。

## 新增词条或 OCR 别名

词条标准化入口是 `src/domain/stat_catalog.py`，数据来源是 `config/stats.json`。解析器、评分器、角色权重选择和边际收益面板都依赖这里的标准名。

新增词条时建议同时检查：

- `config/stats.json` 是否包含基础数值、别名、主词条池或副词条池。
- OCR 文本清洗是否能把常见误识别归一到标准名。
- 评分权重 UI 是否能展示该词条。
- 边际收益是否需要纳入新的伤害或属性公式。

## 新增配置字段

内置配置更新后，要通过迁移逻辑补齐用户配置。优先使用 `src/storage/config_migration.py` 的递归合并规则：已有用户值优先，新字段从内置配置补齐。

涉及账号数据时，还需要检查 `src/app/constants.py` 中的用户文件清单，确保导入导出和账号初始化包含新文件。

## 新增扫描或鉴定流程

扫描扩展应把硬件控制、图片解析和 UI 状态分开：

- 硬件或窗口捕获逻辑放在 `src/scanner`。
- 图片解析、重复过滤、识别合成放在 `src/features/inventory_import` 或 `src/features/identification`。
- 后台线程和 UI 信号放在 `src/app/workers.py` 或对应 feature controller。

流水线扫描已经支持边扫边解析，扩展时要避免阻塞 UI 线程，并保留取消、失败统计和截图归档行为。
