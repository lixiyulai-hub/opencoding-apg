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
