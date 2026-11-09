# OC-06 原生需求会话修复验证

业务键：oc06-native-fixes-20261108，attempt 1。基线：a8fb79dd73e0c4b4e379064cdf573538355a287e。

阶段：本地修复与验证完成，待协调器独立复核。范围为 #15、#16、#7、#8、#9、#10；#17/#18 只给设计建议。分支：`oc06/native-intake-fixes-20261108`。

## 结果与范围

| 问题 | 修改结果 | 新增测试（模块内方法名） |
|---|---|---|
| #15 | 常见非否定“不”词不再阻断肯定回答 | intake: `test_non_negative_bu_words_do_not_block_affirmative_answers` |
| #16 | 同向否定和“不+动词”可判 negative；正反混合与嵌套否定仍澄清 | intake: `test_same_direction_negations_and_negative_verbs_are_negative`；`test_mixed_and_nested_negations_still_need_clarification` |
| #7 | 有明确分期的回答记录首发和后续平台，推荐可 ready；无顺序仍澄清，变更首发需确认 | intake: `test_ordered_platform_answers_record_primary_and_later_platforms`、`test_unordered_platform_answers_still_need_scope_order`、`test_reordering_primary_platform_requires_confirmation`；decisions: `test_ordered_platform_recommendation_is_ready_and_records_later_scope` |
| #8 / #15 提示 | next_questions 和依赖 frontier 共享 reason_codes；确认项带 previous、answer、hint，CLI 显示 | intake: `test_next_questions_include_reason_codes_and_confirmation_context`；service: `test_frontier_explains_unresolved_answers_and_survives_confirmation_roundtrip`；cli: `test_cli_frontier_displays_reason_and_old_new_answers` |
| #9 | 拼接前去尾标点；统一 platform 未决原因前缀；网页理由使用中性业务表述 | documents: `test_memory_stack_sentences_strip_trailing_punctuation_before_joining`；decisions: `test_platform_unresolved_reason_has_one_canonical_prefix`、`test_web_client_reason_describes_browser_use_without_workbench_template` |
| #10 | 帮助说明先建业务空目录、直接启动原生需求会话、APG init 预览的适用入口 | cli: `test_help_explains_new_project_root_and_native_vs_apg_start` |

后续平台通过现有 `requirements.platform.platforms` 有序列表保留，`value` 为首发，推荐的 `primary` 和 `reason` 明确当前与后续范围；未增加持久化字段。

## 修复后证据

下方 RED 中同一条 14 项命令修复后全部通过：`Ran 14 tests in 0.537s / OK`，退出 0。

```powershell
python -X utf8 -m unittest -v tests.test_product_intake tests.test_product_decisions tests.test_product_documents tests.test_product_service tests.test_product_cli
```

输出：`Ran 71 tests in 42.221s / OK`，退出 0。

```powershell
python -B -X utf8 scripts/build_installation_manifest.py
python -B -X utf8 scripts/opencoding_preflight.py --runtime-root . --skill skills/opencoding/SKILL.md
```

清单更新成功；preflight 退出 0，native / skill 均 `integrity=matched`、`route=native-only`、`issues=[]`。实际 native origin 位于本 worktree。manifest SHA-256：`918f7a1eea4d7732c1e2e2ed8744f72f891083855ce936205a2389ea7fd05b4b`；`source_base_commit=a8fb79dd73e0c4b4e379064cdf573538355a287e` 是构建基线，当前内容由文件摘要绑定。首次漏传 `--runtime-root` 的独立诊断报告 `native_missing`，工具退出 1；查阅仓库安装说明后按上述完整命令新开诊断通过，未改安装或 Python 搜索配置。

```powershell
python -X utf8 -m unittest
```

输出：`Ran 829 tests in 738.780s / OK (skipped=4)`，退出 0，即 825 通过、4 跳过、0 失败。包括全量测试中的既有离线打包、模拟 Host 及 APG 夹具；不等于真实 Host、真实业务或独立审核验收。`git diff --check` 无输出且退出 0。

## 改动文件

- `opencoding/intake.py`、`service.py`、`decisions.py`、`documents.py`、`cli.py`、`installation_manifest.json`。
- `tests/test_product_intake.py`、`test_product_decisions.py`、`test_product_documents.py`、`test_product_service.py`、`test_product_cli.py`。
- 本报告；另按派发要求更新外部进度文件 `E:/OCRA智能体编排/orchestration/state/progress/oc06-native-fixes-20261108.md`。

本地提交 SHA 在最终 worker_done 和进度文件中记录，报告随同一提交保存；未 push、未合并、未修改主工作树或全局配置。

## 已知边界与后续设计建议

旧版持久化会话未做迁移：使用基线源码在内存创建 `cross_device=需要，在不同设备之间同步` 的旧会话，再用当前校验器重放，确认报 `session answers or requirements do not match answer history`。原因是旧记录保留 ambiguous，新解释变为 affirmative；原有防篡改重放校验未放宽。因此 OC-06 复测需保留旧会话证据并新开会话，不能把本次验证宣称为旧会话升级后可直接恢复；历史会话迁移需独立设计与授权范围。分期平台规则覆盖明确分句的先/后顺序，不宣称任意自然语言理解。

- #17 建议：将用户已确认架构作为有来源、可失效的约束输入；按并发、地域、实时性、数据与运维要求评估技术栈；信息不足时返回待确认项，并用多人在线游戏场景验证推荐。本次只移除客户端理由中的模板文字，没有更换技术推荐体系。
- #18 建议：文档按已确认能力与实际交付任务生成；未确认场景保持空并提示；计划期约束带生命周期范围；预览解释每份文档用途，继续保留自有块合并与精确回滚。本次没有改变文档生成范围或 APG。

知识库前置查询命中 OpenCoding 上游修复记录（`pending-user`），仅作边界参考；Hindsight 返回不可用（WinError 10013），未取得召回内容。

## 修复前证据

新增 14 个测试方法，12 个方法预期失败，2 个边界保持测试已通过；失败总数 31 包含 subTest 断言，没有测试导入或运行错误。命令退出 1。

```powershell
python -X utf8 -m unittest -v tests.test_product_intake.IntakeTests.test_non_negative_bu_words_do_not_block_affirmative_answers tests.test_product_intake.IntakeTests.test_same_direction_negations_and_negative_verbs_are_negative tests.test_product_intake.IntakeTests.test_mixed_and_nested_negations_still_need_clarification tests.test_product_intake.IntakeTests.test_ordered_platform_answers_record_primary_and_later_platforms tests.test_product_intake.IntakeTests.test_unordered_platform_answers_still_need_scope_order tests.test_product_intake.IntakeTests.test_reordering_primary_platform_requires_confirmation tests.test_product_intake.IntakeTests.test_next_questions_include_reason_codes_and_confirmation_context tests.test_product_decisions.DecisionTests.test_ordered_platform_recommendation_is_ready_and_records_later_scope tests.test_product_decisions.DecisionTests.test_platform_unresolved_reason_has_one_canonical_prefix tests.test_product_decisions.DecisionTests.test_web_client_reason_describes_browser_use_without_workbench_template tests.test_product_documents.ProductDocumentsTests.test_memory_stack_sentences_strip_trailing_punctuation_before_joining tests.test_product_service.ProductServiceTests.test_frontier_explains_unresolved_answers_and_survives_confirmation_roundtrip tests.test_product_cli.ProductCliSubprocessTests.test_help_explains_new_project_root_and_native_vs_apg_start tests.test_product_cli.ProductCliSubprocessTests.test_cli_frontier_displays_reason_and_old_new_answers
```

```text
test_non_negative_bu_words_do_not_block_affirmative_answers (tests.test_product_intake.IntakeTests.test_non_negative_bu_words_do_not_block_affirmative_answers) ...
  test_non_negative_bu_words_do_not_block_affirmative_answers (tests.test_product_intake.IntakeTests.test_non_negative_bu_words_do_not_block_affirmative_answers) (word='不同') ... FAIL
  test_non_negative_bu_words_do_not_block_affirmative_answers (tests.test_product_intake.IntakeTests.test_non_negative_bu_words_do_not_block_affirmative_answers) (word='不断') ... FAIL
  test_non_negative_bu_words_do_not_block_affirmative_answers (tests.test_product_intake.IntakeTests.test_non_negative_bu_words_do_not_block_affirmative_answers) (word='不错') ... FAIL
  test_non_negative_bu_words_do_not_block_affirmative_answers (tests.test_product_intake.IntakeTests.test_non_negative_bu_words_do_not_block_affirmative_answers) (word='不少') ... FAIL
  test_non_negative_bu_words_do_not_block_affirmative_answers (tests.test_product_intake.IntakeTests.test_non_negative_bu_words_do_not_block_affirmative_answers) (word='不久') ... FAIL
  test_non_negative_bu_words_do_not_block_affirmative_answers (tests.test_product_intake.IntakeTests.test_non_negative_bu_words_do_not_block_affirmative_answers) (word='不仅') ... FAIL
  test_non_negative_bu_words_do_not_block_affirmative_answers (tests.test_product_intake.IntakeTests.test_non_negative_bu_words_do_not_block_affirmative_answers) (word='不管') ... FAIL
  test_non_negative_bu_words_do_not_block_affirmative_answers (tests.test_product_intake.IntakeTests.test_non_negative_bu_words_do_not_block_affirmative_answers) (word='不但') ... FAIL
  test_non_negative_bu_words_do_not_block_affirmative_answers (tests.test_product_intake.IntakeTests.test_non_negative_bu_words_do_not_block_affirmative_answers) (word='不过') ... FAIL
  test_non_negative_bu_words_do_not_block_affirmative_answers (tests.test_product_intake.IntakeTests.test_non_negative_bu_words_do_not_block_affirmative_answers) (word='不论') ... FAIL
  test_non_negative_bu_words_do_not_block_affirmative_answers (tests.test_product_intake.IntakeTests.test_non_negative_bu_words_do_not_block_affirmative_answers) (word='不如') ... FAIL
  test_non_negative_bu_words_do_not_block_affirmative_answers (tests.test_product_intake.IntakeTests.test_non_negative_bu_words_do_not_block_affirmative_answers) (word='不止') ... FAIL
test_same_direction_negations_and_negative_verbs_are_negative (tests.test_product_intake.IntakeTests.test_same_direction_negations_and_negative_verbs_are_negative) ...
  test_same_direction_negations_and_negative_verbs_are_negative (tests.test_product_intake.IntakeTests.test_same_direction_negations_and_negative_verbs_are_negative) (answer='否，不需要上传附件') ... FAIL
  test_same_direction_negations_and_negative_verbs_are_negative (tests.test_product_intake.IntakeTests.test_same_direction_negations_and_negative_verbs_are_negative) (answer='不需要，也不用发通知') ... FAIL
  test_same_direction_negations_and_negative_verbs_are_negative (tests.test_product_intake.IntakeTests.test_same_direction_negations_and_negative_verbs_are_negative) (answer='首阶段不收费') ... FAIL
  test_same_direction_negations_and_negative_verbs_are_negative (tests.test_product_intake.IntakeTests.test_same_direction_negations_and_negative_verbs_are_negative) (answer='不发送通知') ... FAIL
test_mixed_and_nested_negations_still_need_clarification (tests.test_product_intake.IntakeTests.test_mixed_and_nested_negations_still_need_clarification) ... ok
test_ordered_platform_answers_record_primary_and_later_platforms (tests.test_product_intake.IntakeTests.test_ordered_platform_answers_record_primary_and_later_platforms) ...
  test_ordered_platform_answers_record_primary_and_later_platforms (tests.test_product_intake.IntakeTests.test_ordered_platform_answers_record_primary_and_later_platforms) (answer='先网页，小程序以后再说') ... FAIL
  test_ordered_platform_answers_record_primary_and_later_platforms (tests.test_product_intake.IntakeTests.test_ordered_platform_answers_record_primary_and_later_platforms) (answer='网页，后续可能做小程序') ... FAIL
  test_ordered_platform_answers_record_primary_and_later_platforms (tests.test_product_intake.IntakeTests.test_ordered_platform_answers_record_primary_and_later_platforms) (answer='先网页，后小程序') ... FAIL
  test_ordered_platform_answers_record_primary_and_later_platforms (tests.test_product_intake.IntakeTests.test_ordered_platform_answers_record_primary_and_later_platforms) (answer='小程序以后再说，先网页') ... FAIL
  test_ordered_platform_answers_record_primary_and_later_platforms (tests.test_product_intake.IntakeTests.test_ordered_platform_answers_record_primary_and_later_platforms) (answer='先小程序，网页以后再说') ... FAIL
test_unordered_platform_answers_still_need_scope_order (tests.test_product_intake.IntakeTests.test_unordered_platform_answers_still_need_scope_order) ... ok
test_reordering_primary_platform_requires_confirmation (tests.test_product_intake.IntakeTests.test_reordering_primary_platform_requires_confirmation) ... FAIL
test_next_questions_include_reason_codes_and_confirmation_context (tests.test_product_intake.IntakeTests.test_next_questions_include_reason_codes_and_confirmation_context) ... FAIL
test_ordered_platform_recommendation_is_ready_and_records_later_scope (tests.test_product_decisions.DecisionTests.test_ordered_platform_recommendation_is_ready_and_records_later_scope) ...
  test_ordered_platform_recommendation_is_ready_and_records_later_scope (tests.test_product_decisions.DecisionTests.test_ordered_platform_recommendation_is_ready_and_records_later_scope) (answer='先网页，小程序以后再说') ... FAIL
  test_ordered_platform_recommendation_is_ready_and_records_later_scope (tests.test_product_decisions.DecisionTests.test_ordered_platform_recommendation_is_ready_and_records_later_scope) (answer='先小程序，网页以后再说') ... FAIL
test_platform_unresolved_reason_has_one_canonical_prefix (tests.test_product_decisions.DecisionTests.test_platform_unresolved_reason_has_one_canonical_prefix) ... FAIL
test_web_client_reason_describes_browser_use_without_workbench_template (tests.test_product_decisions.DecisionTests.test_web_client_reason_describes_browser_use_without_workbench_template) ... FAIL
test_memory_stack_sentences_strip_trailing_punctuation_before_joining (tests.test_product_documents.ProductDocumentsTests.test_memory_stack_sentences_strip_trailing_punctuation_before_joining) ... FAIL
test_frontier_explains_unresolved_answers_and_survives_confirmation_roundtrip (tests.test_product_service.ProductServiceTests.test_frontier_explains_unresolved_answers_and_survives_confirmation_roundtrip) ... FAIL
test_help_explains_new_project_root_and_native_vs_apg_start (tests.test_product_cli.ProductCliSubprocessTests.test_help_explains_new_project_root_and_native_vs_apg_start) ... FAIL
test_cli_frontier_displays_reason_and_old_new_answers (tests.test_product_cli.ProductCliSubprocessTests.test_cli_frontier_displays_reason_and_old_new_answers) ... FAIL
Ran 14 tests in 0.104s
FAILED (failures=31)
```

## 返修：#7 平台顺序误判（fix1，2026-11-08）

业务键：`oc06-native-fixes-20261108-fix1`，attempt 1。基线：`f42f6f93ab520327e1abea8236921780f281ba04`；分支：`oc06/native-intake-fixes-20261108`。审核进度文件记录全量 829 项 OK（skip 4），但 #7 审核结论为 FAIL；本节保留该失败边界，记录第一次返修。

当前状态：定向及全量验证通过；独立复核由协调器后续发起，尚未通过。

### 修复行为

`_ordered_platforms` 保留无 first 时必须有 later 的既有检查，并要求除首发以外的所有请求平台都在明确的 later 集合中。首发标记不再自动替其余平台补出“后续”含义。`_platforms_in` 的排除词增加“不做/暂不做”，平台前后共用该规则；排除项不会进入请求列表，后续推荐直接消费正确列表。本次无需修改 `decisions.py`。

| 回答 | 返修后的验证结果 |
|---|---|
| 现在要网页，也要小程序 | ambiguous；推荐 draft / low，保留顺序澄清 |
| 目前网页，小程序也同时上 | ambiguous；推荐 draft / low，保留顺序澄清 |
| 先网页，小程序也要 | ambiguous；推荐 draft / low，保留顺序澄清 |
| 先网页，小程序以后再说，命令行也要 | ambiguous；每个非首发平台都必须有 later 标记 |
| 不做小程序，先网页 | known web；platforms=[web]；推荐不含小程序或“后续平台” |
| 不要小程序，先网页 / 暂不做小程序，先网页 | known web；platforms=[web] |
| 小程序不做，先网页 / 小程序暂不做，先网页 | known web；platforms=[web] |
| 不做小程序，先网页，之后做命令行 | known web；platforms=[web, cli]；后续只有 cli |
| 不做小程序 / 暂不做小程序 | ambiguous；platforms=[]；platform_all_excluded |
| 先网页，小程序以后再说 / 网页，后续可能做小程序 | known web；platforms=[web, mini_program] |
| 网页和小程序 / 网页，小程序 | ambiguous；需要澄清 |
| 先网页、再做小程序 / 先做网页再做小程序 | ambiguous；采用规格允许的保守边界，未新增分句规则 |

另覆盖反向平台顺序、微信小程序别名及原有“不要”排除；会话 next_questions 仍可重放并提供澄清项。

### RED → GREEN

先在两个授权测试文件新增 5 个方法并扩展既有边界测试，再修改源码。以下同一条命令修复前退出 1：`Ran 8 tests in 0.042s / FAILED (failures=30)`；修复后退出 0：`Ran 8 tests in 0.034s / OK`。

```powershell
python -B -X utf8 -m unittest -v tests.test_product_intake.IntakeTests.test_every_secondary_platform_needs_an_explicit_later_marker tests.test_product_intake.IntakeTests.test_excluded_platforms_do_not_enter_requested_scope tests.test_product_intake.IntakeTests.test_only_excluded_platforms_still_need_clarification tests.test_product_intake.IntakeTests.test_ordered_platform_answers_record_primary_and_later_platforms tests.test_product_intake.IntakeTests.test_unordered_platform_answers_still_need_scope_order tests.test_product_decisions.DecisionTests.test_unordered_platform_recommendations_do_not_claim_launch_order tests.test_product_decisions.DecisionTests.test_excluded_platforms_are_not_recommended_as_later_scope tests.test_product_decisions.DecisionTests.test_ordered_platform_recommendation_is_ready_and_records_later_scope
```

| 新增测试方法 | 修复前失败断言数 |
|---|---:|
| intake: test_every_secondary_platform_needs_an_explicit_later_marker | 5 |
| intake: test_excluded_platforms_do_not_enter_requested_scope | 8 |
| intake: test_only_excluded_platforms_still_need_clarification | 4 |
| decisions: test_unordered_platform_recommendations_do_not_claim_launch_order | 4 |
| decisions: test_excluded_platforms_are_not_recommended_as_later_scope | 9 |

30 个失败均为预期业务断言：known 应为 ambiguous、ready 应为 draft、平台列表多出被排除项；没有测试导入或运行错误。原有有序正例、无序边界、已支持的“不要”及可选分句的保守行为在 RED 时已绿，未把既有正确行为虚报成失败。

### 验证命令与输出

```powershell
python -B -X utf8 -m unittest -v tests.test_product_intake tests.test_product_decisions
```

输出：`Ran 33 tests in 0.074s / OK`，退出 0。

```powershell
python -B -X utf8 scripts/build_installation_manifest.py
python -B -X utf8 scripts/opencoding_preflight.py --runtime-root . --skill skills/opencoding/SKILL.md
```

两条命令均退出 0；preflight：native / skill 均 `integrity=matched`，`route=native-only`，`issues=[]`。实际 native origin 为当前 worktree。manifest SHA-256：`127788c7b81b2d9daeaf5e6f7b05b60d61d1bb281d1ba08749ef9239547884bd`；`source_base_commit=f42f6f93ab520327e1abea8236921780f281ba04`。

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
python -X utf8 -m unittest
```

输出：`Ran 834 tests in 749.564s / OK (skipped=4)`，退出 0，即 830 通过、4 跳过、0 失败。`grant_revoked`、账本未绑定/损坏拒绝提示来自既有安全测试；测试还按既有规则保留临时打包目录。

进度文件保留了完整输出，其中空 stderr 行经 PowerShell `2>&1` 收集后 `.ToString()` 显示为 `System.Management.Automation.RemoteException`。以仅写入换行的 Python 命令独立复现：对象类型 `ErrorRecord`、异常消息为空、退出 0，确认该行来自输出转换；未把它作为 Python 测试异常或重跑全量的理由。该空 stderr 显示问题的知识库无相关记录，结论来自本次最小复现。

### 改动与交付边界

`git diff --check` 退出 0，无空白错误；文档只有既有 Git 行尾配置导致的 LF → CRLF 提示。

改动：`opencoding/intake.py`、`opencoding/installation_manifest.json`、`tests/test_product_intake.py`、`tests/test_product_decisions.py`、本报告；外部进度文件：`E:/OCRA智能体编排/orchestration/state/progress/oc06-native-fixes-20261108-fix1.md`。本地提交 SHA 将写入进度文件及 worker_done。

知识库查询命中 OpenCoding 上游修复记录（`pending-user`），仅作边界参考；Hindsight 返回 `available=false`、WinError 10013，未取得召回。未安装、未 push、未合并、未发布、未修改 APG 控制器或全局配置；未使用子智能体。已有未跟踪缓存和 domain target 目录不纳入提交。既有持久会话未迁移；自动回归不能代替协调器独立复核或真实项目验收。


## 返修 fix2：#7 平台后置排除（2026-11-09）

业务键：`oc06-native-fixes-20261108-fix2`，attempt 1。基线：`48abe08832543502bb9294e49b22d3ab362f6f65`；分支：`oc06/native-intake-fixes-20261108`。二审 FAIL 的阻断为“小程序以后也不做 / 之后不做”仍进入后续平台。本节只记录本轮修复，不改写二审结果。

当前状态：RED → GREEN、指定 5 模块、全量、manifest 与 preflight 已通过；本轮本地修复完成，最后一轮独立复核待协调器发起。

### 最小修复与边界

- `_platforms_in` 的后置匹配允许平台名与否定词之间出现“以后 / 之后 / 后续 / 暂时 / 也 / 都 / 先”的组合及空白，增加“不考虑”否定词；后缀截取到当前分句结束，替换原有 10 字符截断。
- 匹配只跳过上述时间词和副词，不搜索任意后缀，因此其他平台名、分句分隔符和“再说 / 再做”不会被跨过。前置排除及明确首发/后续顺序逻辑继续沿用。
- 单平台推荐理由改为“根据用户明确提到的单个平台生成建议。”；有序多平台和待澄清多平台仍使用各自理由。

| 场景 | 本轮定向验证结果 |
|---|---|
| 先网页，小程序以后也不做 / 之后不做 / 暂时不考虑 | known web，platforms=[web]；推荐 ready，无后续平台 |
| 小程序后续不要 / 也不做 / 都不要 / 先不做 / 之后暂不做（前有先网页） | 仅保留 web |
| 小程序以后也暂时都先不考虑（含空白变体） | 超过原 10 字符范围仍正确排除 |
| 先网页，微信小程序以后也不做；先小程序，网页以后也不做 | 别名及反向平台均正确排除 |
| 小程序以后也不做 / 之后不做 / 暂时不考虑（没有其他平台） | ambiguous，platforms=[]，platform_all_excluded |
| 先网页，小程序以后再说 / 以后再做 / 之后再做；网页，后续可能做小程序 | known web，小程序仍为后续平台 |
| 不做小程序，先网页 | known web，单平台推荐理由不再声称“多个平台” |
| 现在要网页，也要小程序；网页和小程序 | 仍需澄清 |
| 网页以后 + 分隔符 + 不做小程序；网页以后小程序不做 | 不把另一分句或另一个平台的否定归给网页 |
| 先网页，小程序以后再做，命令行之后不做 | platforms=[web, mini_program]，排除 cli |

分句保护覆盖现有中英文逗号、句号、分号及顿号。未声称支持任意自然语言、历史会话迁移或真实项目验收。

### RED → GREEN

先在两个授权测试文件新增 4 个方法并扩展原有回归，再修改生产源码。以下同一条命令 RED 退出 1：`Ran 10 tests in 0.061s / FAILED (failures=34)`；GREEN 退出 0：`Ran 10 tests in 0.061s / OK`。

```powershell
python -B -X utf8 -m unittest -v tests.test_product_intake.IntakeTests.test_postponed_excluded_platforms_do_not_enter_requested_scope tests.test_product_intake.IntakeTests.test_postponed_exclusion_stays_with_its_platform_and_clause tests.test_product_intake.IntakeTests.test_only_excluded_platforms_still_need_clarification tests.test_product_intake.IntakeTests.test_ordered_platform_answers_record_primary_and_later_platforms tests.test_product_intake.IntakeTests.test_unordered_platform_answers_still_need_scope_order tests.test_product_intake.IntakeTests.test_excluded_platforms_do_not_enter_requested_scope tests.test_product_decisions.DecisionTests.test_postponed_excluded_platforms_are_not_recommended tests.test_product_decisions.DecisionTests.test_single_platform_reason_does_not_request_multi_platform_order tests.test_product_decisions.DecisionTests.test_ordered_platform_recommendation_is_ready_and_records_later_scope tests.test_product_decisions.DecisionTests.test_unordered_platform_recommendations_do_not_claim_launch_order
```

| 含失败断言的方法 | RED 失败数 |
|---|---:|
| intake: test_postponed_excluded_platforms_do_not_enter_requested_scope | 12 |
| intake: test_postponed_exclusion_stays_with_its_platform_and_clause | 1 |
| intake: test_only_excluded_platforms_still_need_clarification（扩展） | 3 |
| decisions: test_postponed_excluded_platforms_are_not_recommended | 10 |
| decisions: test_single_platform_reason_does_not_request_multi_platform_order | 8 |

34 个失败均为预期业务断言，没有导入或运行错误。其余 5 个方法以及新增方法中的既有正确边界在 RED 时已通过。完整原始 RED 输出保存在指定进度文件。

### 指定验证

```powershell
python -B -X utf8 scripts/build_installation_manifest.py
python -B -X utf8 scripts/opencoding_preflight.py --runtime-root . --skill skills/opencoding/SKILL.md
```

均退出 0；native / skill 均 `integrity=matched`，`route=native-only`，`issues=[]`，native origin 指向本 worktree。manifest SHA-256：`b1c124c7d05d9930a6b1848efccac9c46a5773d99e0bd16c046e2076bbadfe3d`；`source_base_commit=48abe08832543502bb9294e49b22d3ab362f6f65`。

```powershell
python -B -X utf8 -m unittest tests.test_product_intake tests.test_product_decisions tests.test_product_documents tests.test_product_service tests.test_product_cli
python -B -X utf8 -m unittest
```

指定 5 模块：`Ran 80 tests in 49.418s / OK`，退出 0。

精确全量命令 `python -B -X utf8 -m unittest`：`Ran 838 tests in 841.882s / OK (skipped=4)`，退出 0，即 834 通过、4 跳过、0 失败。完整原始输出已存入进度文件。授权撤销、账本未绑定和损坏提示来自既有 `test_product_autorun_security.py` 的拒绝行为测试；打包测试按原规则保留临时工作目录。此处记录本轮实际终态，不借用此前 834 项结果。

`git diff --check` 退出 0，无空白错误；文档的 LF → CRLF 提示来自既有 Git 行尾配置。

### 交付范围

只修改 `opencoding/intake.py`、`opencoding/decisions.py`、`opencoding/installation_manifest.json`、`tests/test_product_intake.py`、`tests/test_product_decisions.py`、本报告，以及外部进度文件 `E:/OCRA智能体编排/orchestration/state/progress/oc06-native-fixes-20261108-fix2.md`。本节随修复提交保存，提交 SHA 见进度文件及 worker_done；已有未跟踪缓存和 domain target 保留且不纳入提交。

知识库 OpenCoding 上游修复记录为 `pending-user`，仅作参考；Hindsight `available=false`（WinError 10013），未取得召回。没有安装依赖、push、合并、发布、修改 APG / 全局配置或使用其他智能体。最后一轮独立复核由协调器发起；自动回归与 preflight 不能替代该审核和用户验收。
