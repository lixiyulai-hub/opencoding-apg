import unittest

from opencoding.intake import answer_question, interpret_answer, new_session, next_questions


ALL_ANSWERS = {
    "audience": "家长和孩子",
    "outcome": "家长能安排任务，孩子能完成并看到结果",
    "platform": "Mac 桌面",
    "data_persistence": "需要",
    "cross_device": "不需要",
    "file_storage": "不需要",
    "external_data": "不需要",
    "admin_access": "不需要",
    "account_access": "不需要",
    "notifications": "不需要",
    "payments": "不需要",
    "multi_user": "不需要",
}


def complete_session(overrides=None):
    session = new_session("做一个帮助家庭安排学习任务的工具")
    answers = dict(ALL_ANSWERS)
    answers.update(overrides or {})
    for question_id, answer in answers.items():
        session = answer_question(session, question_id, answer)
    return session


class IntakeTests(unittest.TestCase):
    def test_non_negative_bu_words_do_not_block_affirmative_answers(self):
        for word in ("不同", "不断", "不错", "不少", "不久", "不仅", "不管", "不但", "不过", "不论", "不如", "不止"):
            with self.subTest(word=word):
                parsed = interpret_answer("cross_device", f"需要，{word}设备之间同步")
                self.assertEqual(parsed["kind"], "affirmative")
                self.assertIs(parsed["value"], True)
                self.assertEqual(parsed["reason_codes"], [])

    def test_same_direction_negations_and_negative_verbs_are_negative(self):
        for question, answer in (("file_storage", "否，不需要上传附件"),
                                 ("notifications", "不需要，也不用发通知"),
                                 ("payments", "首阶段不收费"),
                                 ("notifications", "不发送通知")):
            with self.subTest(answer=answer):
                parsed = interpret_answer(question, answer)
                self.assertEqual(parsed["kind"], "negative")
                self.assertIs(parsed["value"], False)

    def test_mixed_and_nested_negations_still_need_clarification(self):
        for answer in ("需要，但不需要实时", "不收费，但需要订单", "不是不需要通知", "需要，不同设备不发送通知"):
            with self.subTest(answer=answer):
                parsed = interpret_answer("notifications", answer)
                self.assertEqual(parsed["kind"], "ambiguous")
                self.assertIsNone(parsed["value"])

    def test_ordered_platform_answers_record_primary_and_later_platforms(self):
        for answer, primary, later in (
            ("先网页，小程序以后再说", "web", "mini_program"),
            ("先网页，小程序以后再做", "web", "mini_program"),
            ("先网页，小程序之后再做", "web", "mini_program"),
            ("网页，后续可能做小程序", "web", "mini_program"),
            ("先网页，后小程序", "web", "mini_program"),
            ("小程序以后再说，先网页", "web", "mini_program"),
            ("先小程序，网页以后再说", "mini_program", "web"),
        ):
            with self.subTest(answer=answer):
                session = answer_question(new_session("分期产品"), "platform", answer)
                parsed = session["requirements"]["platform"]
                self.assertEqual(parsed["kind"], "known")
                self.assertEqual(parsed["value"], primary)
                self.assertEqual(parsed["platforms"], [primary, later])
                self.assertNotIn("platform", [row["id"] for row in next_questions(session)])
                self.assertEqual(session["answers"]["platform"], answer)

    def test_unordered_platform_answers_still_need_scope_order(self):
        for answer in ("网页和小程序", "网页，小程序", "先网页和小程序", "以后做网页和小程序",
                       "先网页、再做小程序", "先做网页再做小程序"):
            with self.subTest(answer=answer):
                parsed = interpret_answer("platform", answer)
                self.assertEqual(parsed["kind"], "ambiguous")
                self.assertIn("platform_multiple_targets_need_scope_order", parsed["reason_codes"])

    def test_every_secondary_platform_needs_an_explicit_later_marker(self):
        for answer in ("现在要网页，也要小程序", "目前网页，小程序也同时上", "先网页，小程序也要",
                       "先小程序，网页也要", "先网页，小程序以后再说，命令行也要"):
            with self.subTest(answer=answer):
                session = answer_question(new_session("分期产品"), "platform", answer)
                parsed = session["requirements"]["platform"]
                self.assertEqual(parsed["kind"], "ambiguous")
                self.assertIsNone(parsed["value"])
                self.assertIn("platform_multiple_targets_need_scope_order", parsed["reason_codes"])
                question = next(row for row in next_questions(session) if row["id"] == "platform")
                self.assertEqual(question["status"], "needs_clarification")

    def test_excluded_platforms_do_not_enter_requested_scope(self):
        for answer, primary in (
            ("不做小程序，先网页", "web"),
            ("不要小程序，先网页", "web"),
            ("暂不做小程序，先网页", "web"),
            ("先网页，不做小程序", "web"),
            ("先网页，不要小程序", "web"),
            ("先网页，暂不做小程序", "web"),
            ("小程序不做，先网页", "web"),
            ("小程序暂不做，先网页", "web"),
            ("不做微信小程序，先网页", "web"),
            ("不做网页，先小程序", "mini_program"),
        ):
            with self.subTest(answer=answer):
                session = answer_question(new_session("工具"), "platform", answer)
                parsed = session["requirements"]["platform"]
                self.assertEqual(parsed["kind"], "known")
                self.assertEqual(parsed["value"], primary)
                self.assertEqual(parsed["platforms"], [primary])
                self.assertNotIn("platform", [row["id"] for row in next_questions(session)])

    def test_postponed_excluded_platforms_do_not_enter_requested_scope(self):
        for answer, primary in (
            ("先网页，小程序以后也不做", "web"),
            ("先网页，小程序之后不做", "web"),
            ("先网页，小程序暂时不考虑", "web"),
            ("先网页，小程序后续不要", "web"),
            ("先网页，小程序也不做", "web"),
            ("先网页，小程序都不要", "web"),
            ("先网页，小程序先不做", "web"),
            ("先网页，小程序之后暂不做", "web"),
            ("先网页，小程序以后也暂时都先不考虑", "web"),
            ("先网页，小程序 以后 也 暂时 都 先 不考虑", "web"),
            ("先网页，微信小程序以后也不做", "web"),
            ("先小程序，网页以后也不做", "mini_program"),
        ):
            with self.subTest(answer=answer):
                session = answer_question(new_session("工具"), "platform", answer)
                parsed = session["requirements"]["platform"]
                self.assertEqual(parsed["kind"], "known")
                self.assertEqual(parsed["value"], primary)
                self.assertEqual(parsed["platforms"], [primary])
                self.assertNotIn("platform", [row["id"] for row in next_questions(session)])

    def test_postponed_exclusion_stays_with_its_platform_and_clause(self):
        for separator in ("，", ",", "。", "；", ";", "、"):
            with self.subTest(separator=separator):
                parsed = interpret_answer("platform", f"网页以后{separator}不做小程序")
                self.assertEqual(parsed["kind"], "known")
                self.assertEqual(parsed["platforms"], ["web"])
        for answer in ("网页以后小程序不做", "先网页，小程序以后再做，命令行之后不做"):
            with self.subTest(answer=answer):
                parsed = interpret_answer("platform", answer)
                self.assertEqual(parsed["kind"], "known")
                self.assertEqual(parsed["value"], "web")
                expected = ["web", "mini_program"] if "先网页" in answer else ["web"]
                self.assertEqual(parsed["platforms"], expected)

    def test_only_excluded_platforms_still_need_clarification(self):
        for answer in ("不做小程序", "不要小程序", "暂不做小程序", "小程序不做", "小程序暂不做",
                       "小程序以后也不做", "小程序之后不做", "小程序暂时不考虑"):
            with self.subTest(answer=answer):
                parsed = interpret_answer("platform", answer)
                self.assertEqual(parsed["kind"], "ambiguous")
                self.assertIsNone(parsed["value"])
                self.assertEqual(parsed["platforms"], [])
                self.assertEqual(parsed["reason_codes"], ["platform_all_excluded"])

    def test_reordering_primary_platform_requires_confirmation(self):
        session = answer_question(new_session("分期产品"), "platform", "先网页，小程序以后再说")
        changed = answer_question(session, "platform", "先小程序，网页以后再说")
        self.assertEqual(changed["requirements"]["platform"]["kind"], "conflict")
        confirmed = answer_question(changed, "platform", "先小程序，网页以后再说")
        self.assertEqual(confirmed["requirements"]["platform"]["value"], "mini_program")
        self.assertNotIn("platform", [row["id"] for row in next_questions(confirmed)])

    def test_next_questions_include_reason_codes_and_confirmation_context(self):
        session = answer_question(new_session("工具"), "platform", "网页和小程序")
        items = {row["id"]: row for row in next_questions(session)}
        self.assertEqual(items["platform"].get("reason_codes"), ["platform_multiple_targets_need_scope_order"])
        self.assertEqual(items["audience"].get("reason_codes"), [])
        session = answer_question(session, "notifications", "需要")
        session = answer_question(session, "notifications", "不需要")
        session = answer_question(session, "audience", "居民")
        item = next(row for row in next_questions(session) if row["id"] == "notifications")
        self.assertEqual(item["status"], "needs_confirmation")
        self.assertEqual(item.get("previous"), "需要")
        self.assertEqual(item.get("answer"), "不需要")
        self.assertIn("再次回答以确认", item.get("hint", ""))
        self.assertIn("answer_conflict", item["reason_codes"])

    def test_revision_zero_and_new_business_questions_are_in_schema(self):
        session = new_session("帮我做一个学习工具")

        self.assertEqual(session["schema_version"], "1.1")
        self.assertEqual(session["revision"], 0)
        self.assertEqual(session["state"], "clarifying")
        self.assertEqual(len(next_questions(session)), 12)
        self.assertEqual({item["id"] for item in session["questions"]}, set(ALL_ANSWERS))

    def test_answers_increment_revision_and_keep_history(self):
        session = new_session("做一个家庭任务工具")
        first = answer_question(session, "platform", "Mac 桌面")
        second = answer_question(first, "platform", "苹果手机")

        self.assertEqual(first["revision"], 1)
        self.assertEqual(second["revision"], 2)
        self.assertEqual(second["answers"]["platform"], "苹果手机")
        self.assertEqual(len(second["answer_history"]), 2)
        self.assertTrue(second["answer_history"][1]["changed"])

    def test_unknown_conflict_and_explicit_recovery_stay_distinct(self):
        session = new_session("做一个家庭任务工具")
        unknown = answer_question(session, "payments", "不确定")
        affirmative = answer_question(unknown, "payments", "需要")
        conflict = answer_question(affirmative, "payments", "不需要")

        self.assertIsNone(unknown["requirements"]["payments"]["value"])
        self.assertEqual(unknown["requirements"]["payments"]["kind"], "unknown")
        self.assertTrue(conflict["requirements"]["payments"]["conflict"])
        self.assertIsNone(conflict["requirements"]["payments"]["value"])
        self.assertTrue(any(item["id"] == "payments" and item["status"] == "needs_confirmation" for item in next_questions(conflict)))

        recovered = answer_question(conflict, "payments", "不需要")
        self.assertFalse(recovered["requirements"]["payments"]["conflict"])
        self.assertEqual(recovered["requirements"]["payments"]["kind"], "negative")
        self.assertIn("answer_conflict_resolved", recovered["requirements"]["payments"]["reason_codes"])

    def test_long_negation_does_not_select_excluded_platform(self):
        for answer in ("不要 Windows，只要 Mac", "不要 Windows 只要 Mac"):
            session = answer_question(new_session("工具"), "platform", answer)
            requirement = session["requirements"]["platform"]

            self.assertEqual(requirement["platforms"], ["macos"])
            self.assertEqual(requirement["value"], "macos")
            self.assertNotIn("windows", requirement["platforms"])

    def test_multi_platform_and_complex_negative_answers_remain_self_consistent(self):
        multi = answer_question(new_session("工具"), "platform", "Windows 和 Mac")
        requirement = multi["requirements"]["platform"]
        self.assertEqual(requirement["kind"], "ambiguous")
        self.assertIsNone(requirement["value"])
        self.assertEqual(requirement["platforms"], ["windows", "macos"])
        next_questions(multi)

        for question_id, answer in (("payments", "不支持支付"), ("notifications", "不是")):
            parsed = answer_question(new_session("工具"), question_id, answer)["requirements"][question_id]
            self.assertEqual(parsed["kind"], "negative")
            self.assertFalse(parsed["value"])

        for answer in ("不可以发通知", "不能发通知", "不希望发通知", "可以不发通知"):
            parsed = answer_question(new_session("工具"), "notifications", answer)["requirements"]["notifications"]
            self.assertNotEqual(parsed["value"], True)

        double_negative = answer_question(new_session("工具"), "notifications", "不是不需要通知")["requirements"]["notifications"]
        self.assertEqual(double_negative["kind"], "ambiguous")

        explicit_need = answer_question(new_session("工具"), "notifications", "需要发通知")["requirements"]["notifications"]
        self.assertEqual(explicit_need["kind"], "affirmative")
        self.assertTrue(explicit_need["value"])

        excluded = answer_question(new_session("工具"), "platform", "不用 Windows 和 Android，只用 Mac")
        self.assertEqual(excluded["requirements"]["platform"]["platforms"], ["macos"])

    def test_all_business_questions_are_required_for_ready(self):
        partial = complete_session({"external_data": "不知道"})
        self.assertEqual(partial["state"], "clarifying")
        self.assertTrue(any(item["id"] == "external_data" and item["status"] == "needs_clarification" for item in next_questions(partial)))

        complete = complete_session()
        self.assertEqual(complete["state"], "recommendation_ready")
        self.assertEqual(next_questions(complete), [])

    def test_secret_like_goal_answers_and_multiline_key_are_redacted(self):
        session = new_session("做一个工具 token=sk-test-1234567890")
        session = answer_question(session, "outcome", "完成 token=sk-test-1234567890")
        session = answer_question(session, "audience", "-----BEGIN PRIVATE KEY-----\nsecret-material\n-----END PRIVATE KEY-----")

        self.assertNotIn("sk-test-1234567890", session["goal"])
        self.assertNotIn("sk-test-1234567890", session["answers"]["outcome"])
        self.assertNotIn("secret-material", session["answers"]["audience"])
        self.assertIn("[REDACTED]", session["answers"]["audience"])

    def test_nested_session_unknown_field_is_rejected(self):
        session = answer_question(new_session("做一个工具"), "platform", "网页")
        session["requirements"]["platform"]["unexpected"] = True
        with self.assertRaises(ValueError):
            next_questions(session)


if __name__ == "__main__":
    unittest.main()
