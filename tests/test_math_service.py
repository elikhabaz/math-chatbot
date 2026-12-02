from app.services.math_service import answers_match, detect_topic, generate_exercise


def test_detect_topic_persian():
    assert detect_topic("می‌خواهم کسرها را یاد بگیرم") == "fractions"
    assert detect_topic("مساحت مربع") == "geometry"


def test_answers_match_persian_digits_and_fractions():
    assert answers_match("۱۲", "12")
    assert answers_match("1/2", "2/4")
    assert answers_match("10٪", "10")


def test_generate_exercise_has_answer():
    exercise = generate_exercise("percentages")
    assert exercise.answer
    assert exercise.prompt
