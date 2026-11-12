import json
import sys
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parents[2] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

from import_questions import load_questions  # noqa: E402
import pytest


def write_json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")


def bilingual_question(language="Chinese", **overrides):
    return {
        "question_id": "CSCA-MATH-0001", "exam_type": "CSCA", "language": language,
        "subject": "数学", "knowledge_point": "集合", "difficulty": "easy", "question_type": "single",
        "stem_text": "选择答案" if language == "Chinese" else "Choose an answer",
        "options": [{"key": "A", "text": "1"}, {"key": "B", "text": "2"}],
        "answer": "A", "analysis": "中文解析" if language == "Chinese" else "English explanation",
        "review_status": "content_checked", **overrides,
    }


def test_bilingual_sources_merge_before_import_regardless_of_order(tmp_path):
    write_json(tmp_path / "CSCA" / "数学" / "questions.json", [bilingual_question("English"), bilingual_question()])
    questions, report = load_questions(tmp_path)
    assert not report.invalid
    assert len(questions) == report.parsed == 1
    assert report.duplicate_in_source == 0
    assert questions[0].bank_id == "CSCA-MATH-0001"
    assert questions[0].stem_text == "选择答案"
    assert questions[0].translations["English"]["analysis"] == "English explanation"


def test_english_content_keeps_normalized_option_keys_and_complete_raw_metadata(tmp_path):
    from dataclasses import asdict
    from src.modules.question.models import Question
    from src.modules.question.service import serialize_question

    english = bilingual_question("English", options=["A. one", "B. two"], answer=" A ", stimulus_note="English note")
    write_json(tmp_path / "CSCA/数学/questions.json", [bilingual_question(), english])
    questions, report = load_questions(tmp_path)
    assert not report.invalid
    variant = questions[0].translations["English"]
    assert variant["options"] == [{"key": "A", "text": "one"}, {"key": "B", "text": "two"}]
    assert variant["answer"] == "A"
    assert variant["source_data"] == english
    question = Question(id=42, **asdict(questions[0]))
    public = serialize_question(question, include_solution=False)["translations"]["English"]
    assert public["options"][0]["key"] == "A"
    assert public["stimulus_note"] == "English note"
    assert "answer" not in public and "source_data" not in public
    solution = serialize_question(question)["translations"]["English"]
    assert solution["answer"] == "A"
    assert solution["analysis"] == "English explanation"


@pytest.mark.parametrize("records,error", [
    ([bilingual_question("english")], "invalid_question_language"),
    ([bilingual_question("English")], "missing_chinese_question"),
    ([bilingual_question(), bilingual_question("English", answer="B")], "inconsistent_question_languages"),
    ([bilingual_question(), bilingual_question("English", options=[{"key": "B", "text": "2"}, {"key": "A", "text": "1"}])], "inconsistent_question_languages"),
    ([bilingual_question(), bilingual_question(stem_text="同语言题号冲突")], "conflicting_question_id"),
])
def test_invalid_language_pairs_block_import(tmp_path, records, error):
    write_json(tmp_path / "CSCA" / "数学" / "questions.json", records)
    _, report = load_questions(tmp_path)
    assert report.invalid[error] == 1


def test_load_questions_maps_hsk_folder_to_hks(tmp_path):
    source = tmp_path / "original_question_bank"
    write_json(
        source / "HSK" / "1级" / "听力" / "questions.json",
        [
            {
                "exam_type": "HKS",
                "subject": "听力",
                "knowledge_point": "词汇识别",
                "difficulty": "easy",
                "question_type": "single",
                "stem_text": "你听到了什么？",
                "options": [
                    {"key": "A", "text": "学生"},
                    {"key": "B", "text": "老师"},
                ],
                "answer": "B",
            }
        ],
    )

    questions, report = load_questions(source)

    assert report.invalid == {}
    assert len(questions) == 1
    assert questions[0].exam_type == "HKS"
    assert questions[0].subject == "听力"


def test_load_questions_normalizes_raw_hsk4_quiz_and_skips_resources(tmp_path):
    source = tmp_path / "original_question_bank"
    write_json(
        source / "HSK" / "4级" / "raw_test_01.json",
        {
            "title": "HSK 4 SAMPLE QUIZ",
            "questions": [
                {
                    "number": 1,
                    "type": "listening_choice",
                    "audio": "https://example.test/audio.wav",
                    "options": ["A 学校", "B 医院"],
                    "correct_answer_index": 1,
                },
                {
                    "number": 2,
                    "type": "writing_construction",
                    "text": "完成句子：音乐 喜欢 流行 他 听",
                    "options": ["他喜欢听流行音乐。"],
                    "correct_answer_index": 0,
                },
            ],
        },
    )
    write_json(source / "HSK" / "4级" / "vocabulary.json", [{"word": "爱"}])

    questions, report = load_questions(source)

    assert report.invalid == {}
    assert report.skipped_resources == {"HSK/4级/vocabulary.json": 1}
    assert [question.question_type for question in questions] == ["single", "fill"]
    assert questions[0].options[0]["text"] == "学校"
    assert questions[0].answer == "B"
    assert questions[1].options == []
    assert questions[1].answer == "他喜欢听流行音乐。"
