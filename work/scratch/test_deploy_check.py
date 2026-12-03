from deploy_check import check

GOOD = {"tasks": [{"tools_config": {
    "llm_agent": {"temperature": 0.2, "max_tokens": 300},
    "transcriber": {"language": "hi", "endpointing": 600}},
    "task_config": {"use_fillers": False, "backchanneling": False, "call_terminate": 900,
                    "hangup_after_LLMCall": True, "hangup_after_silence": 25, "discard_pre_welcome_utterance": True,
                    "number_of_words_for_interruption": 2}}]}


def test_good_passes():
    fails, warns = check(GOOD, "AGT-HI-F")
    assert fails == [] and warns == []


def test_platform_defaults_fail():
    bad = {"llm_agent": {"temperature": 0.1, "max_tokens": 100}, "task_config": {"call_terminate": 90}}
    fails, warns = check(bad, "AGT-EN-F")
    assert any("max_tokens" in f for f in fails)
    assert any("call_terminate" in f for f in fails)
    assert any("temperature" in f for f in fails)
    assert warns  # unexposed keys reported, not silently passed


def test_wrong_language():
    fails, _ = check(GOOD, "AGT-EN-F")
    assert any("language" in f for f in fails)
