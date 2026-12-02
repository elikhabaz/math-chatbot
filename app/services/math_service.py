from __future__ import annotations

import random
import re
from dataclasses import dataclass

TOPIC_CATALOG = [
    {
        "id": "arithmetic_add_sub",
        "title": "جمع و تفریق",
        "description": "جمع و کم کردن عددها با مثال‌های ساده روزمره.",
        "icon": "➕",
        "keywords": ("جمع", "تفریق", "کم کردن", "به علاوه", "منهای", "اضافه"),
    },
    {
        "id": "arithmetic_mul_div",
        "title": "ضرب و تقسیم",
        "description": "ضرب یعنی چند بار جمع کردن؛ تقسیم یعنی سهم مساوی.",
        "icon": "✖️",
        "keywords": ("ضرب", "تقسیم", "برابر", "سهم", "جدول ضرب"),
    },
    {
        "id": "fractions",
        "title": "کسرها",
        "description": "کسر یعنی یک کل را به قسمت‌های مساوی تقسیم کنیم.",
        "icon": "🍕",
        "keywords": ("کسر", "صورت", "مخرج", "ساده کردن", "یک دوم", "یک سوم"),
    },
    {
        "id": "decimals",
        "title": "اعداد اعشاری",
        "description": "اعدادی که قسمت صحیح و قسمت اعشار دارند.",
        "icon": "🔢",
        "keywords": ("اعشار", "اعشاری", "ممیز", "دهم", "صدم"),
    },
    {
        "id": "percentages",
        "title": "درصد",
        "description": "درصد یعنی از هر صد تا، چند تا.",
        "icon": "٪",
        "keywords": ("درصد", "تخفیف", "٪", "درصدی"),
    },
    {
        "id": "algebra",
        "title": "جبر مقدماتی",
        "description": "حرف‌هایی مثل x جای یک عدد ناشناخته را می‌گیرند.",
        "icon": "𝑥",
        "keywords": ("جبر", "معادله", "متغیر", "ایکس", "x", "مجهول"),
    },
    {
        "id": "geometry",
        "title": "هندسه پایه",
        "description": "شکل‌ها، محیط و مساحت با زبان خیلی ساده.",
        "icon": "📐",
        "keywords": ("هندسه", "مساحت", "محیط", "مربع", "مستطیل", "مثلث", "دایره"),
    },
]

LESSON_TEXT = {
    "arithmetic_add_sub": (
        "بیا از ساده‌ترین جا شروع کنیم: **جمع** و **تفریق**.\n\n"
        "جمع یعنی چیزها را روی هم بگذاریم.\n"
        "مثال: ۳ سیب داری و ۲ سیب دیگر می‌گیری. حالا چند سیب داری؟\n"
        "$3 + 2 = 5$\n\n"
        "تفریق یعنی کم کردن.\n"
        "مثال: ۵ تا بیسکویت داری و ۲ تا می‌خوری. چند تا می‌ماند؟\n"
        "$5 - 2 = 3$\n\n"
        "نکته کوچک: در تفریق، عدد بزرگ‌تر را اول می‌گذاریم تا نتیجه منفی نشود "
        "(فعلاً با عددهای مثبت کار می‌کنیم)."
    ),
    "arithmetic_mul_div": (
        "**ضرب** یعنی یک عدد را چند بار با خودش جمع کنیم.\n"
        "مثال: ۴ جعبه، در هر جعبه ۳ مداد.\n"
        "$4 \\times 3 = 12$\n"
        "یعنی ۳ + ۳ + ۳ + ۳.\n\n"
        "**تقسیم** یعنی یک چیز را به سهم‌های مساوی تقسیم کنیم.\n"
        "مثال: ۱۲ تا شکلات را بین ۴ دوست تقسیم می‌کنیم.\n"
        "$12 \\div 4 = 3$\n"
        "هر نفر ۳ شکلات می‌گیرد."
    ),
    "fractions": (
        "کسر یعنی یک کل را به قسمت‌های **مساوی** تقسیم کنیم.\n"
        "در کسر $\\frac{1}{4}$:\n"
        "- عدد پایین (مخرج) می‌گوید کل چند قسمت شده: ۴ قسمت\n"
        "- عدد بالا (صورت) می‌گوید چند قسمت را برداشته‌ایم: ۱ قسمت\n\n"
        "مثال: یک پیتزا را ۴ قسمت مساوی می‌کنیم و ۱ قسمت می‌خوریم؛ یعنی $\\frac{1}{4}$.\n\n"
        "ساده کردن کسر یعنی صورت و مخرج را به یک عدد مشترک تقسیم کنیم.\n"
        "$\\frac{2}{4} = \\frac{1}{2}$ چون هم ۲ و هم ۴ بر ۲ بخش‌پذیرند."
    ),
    "decimals": (
        "عدد اعشاری دو بخش دارد: قسمت صحیح و قسمت بعد از ممیز.\n"
        "در عدد $3.25$:\n"
        "- ۳ قسمت صحیح است\n"
        "- ۲ یعنی ۲ دهم\n"
        "- ۵ یعنی ۵ صدم\n\n"
        "مثال پولی: $2.50$ یعنی ۲ تومان و ۵۰ صدم.\n"
        "جمع اعشاری: ممیزها را زیر هم می‌گذاریم.\n"
        "$1.20 + 0.30 = 1.50$"
    ),
    "percentages": (
        "درصد یعنی «از هر ۱۰۰ تا، چند تا».\n"
        "$10\\%$ یعنی ۱۰ از ۱۰۰، یا $\\frac{10}{100} = 0.1$.\n\n"
        "برای حساب کردن درصد از یک عدد:\n"
        "عدد را در درصد ضرب می‌کنیم و بر ۱۰۰ تقسیم می‌کنیم.\n"
        "مثال: ۲۰ درصد از ۵۰؟\n"
        "$\\frac{20}{100} \\times 50 = 10$\n\n"
        "مثال روزمره: اگر کالایی ۱۰۰ هزار تومان باشد و ۱۰٪ تخفیف داشته باشد، "
        "۱۰ هزار تومان ارزان‌تر می‌شود."
    ),
    "algebra": (
        "در جبر، گاهی عدد را نمی‌دانیم؛ به‌جایش یک حرف می‌گذاریم، معمولاً $x$.\n"
        "این حرف را **متغیر** می‌گوییم؛ یعنی جای یک عدد را نگه می‌دارد.\n\n"
        "معادله یعنی دو طرف با هم برابرند.\n"
        "مثال: $x + 3 = 7$\n"
        "یعنی «یک عدد به‌علاوه ۳ می‌شود ۷».\n"
        "برای پیدا کردن $x$، از هر دو طرف ۳ را کم می‌کنیم:\n"
        "$x = 7 - 3 = 4$\n\n"
        "همیشه از خودت بپرس: چه کاری معادله را ساده‌تر می‌کند؟"
    ),
    "geometry": (
        "هندسه درباره شکل‌هاست.\n\n"
        "**مربع**: چهار ضلع برابر. اگر ضلع $a$ باشد:\n"
        "محیط $= 4a$ و مساحت $= a \\times a = a^2$\n\n"
        "**مستطیل**: طول $l$ و عرض $w$:\n"
        "محیط $= 2(l + w)$ و مساحت $= l \\times w$\n\n"
        "**مثلث**: مساحت $= \\frac{قاعده \\times ارتفاع}{2}$\n\n"
        "مثال: اتاقی به طول ۴ و عرض ۳. مساحت فرش چقدر باید باشد؟\n"
        "$4 \\times 3 = 12$"
    ),
}


@dataclass
class Exercise:
    prompt: str
    answer: str
    hint: str
    explanation: str


def list_lessons() -> list[dict]:
    return [
        {k: item[k] for k in ("id", "title", "description", "icon")}
        for item in TOPIC_CATALOG
    ]


def topic_title(topic_id: str | None) -> str:
    for item in TOPIC_CATALOG:
        if item["id"] == topic_id:
            return item["title"]
    return "ریاضی پایه"


def detect_topic(text: str, fallback: str | None = None) -> str | None:
    lowered = text.lower()
    for item in TOPIC_CATALOG:
        if any(keyword.lower() in lowered for keyword in item["keywords"]):
            return item["id"]
    return fallback


def is_known_topic(topic_id: str | None) -> bool:
    return any(item["id"] == topic_id for item in TOPIC_CATALOG)


def lesson_for(topic_id: str) -> str:
    return LESSON_TEXT.get(topic_id, LESSON_TEXT["arithmetic_add_sub"])


def generate_exercise(topic_id: str | None) -> Exercise:
    topic = topic_id if is_known_topic(topic_id) else "arithmetic_add_sub"
    generators = {
        "arithmetic_add_sub": _ex_add_sub,
        "arithmetic_mul_div": _ex_mul_div,
        "fractions": _ex_fractions,
        "decimals": _ex_decimals,
        "percentages": _ex_percent,
        "algebra": _ex_algebra,
        "geometry": _ex_geometry,
    }
    return generators[topic]()


def generate_quiz(topic_id: str | None, count: int = 5) -> list[Exercise]:
    return [generate_exercise(topic_id) for _ in range(count)]


def normalize_answer(value: str) -> str:
    text = value.strip()
    persian_digits = "۰۱۲۳۴۵۶۷۸۹"
    arabic_digits = "٠١٢٣٤٥٦٧٨٩"
    for i, d in enumerate(persian_digits):
        text = text.replace(d, str(i))
    for i, d in enumerate(arabic_digits):
        text = text.replace(d, str(i))
    text = text.replace("٫", ".").replace("،", ".").replace("÷", "/").replace("×", "*")
    text = text.replace(" ", "")
    text = text.replace("٪", "").replace("%", "")
    return text


def answers_match(user_answer: str, expected: str) -> bool:
    user = normalize_answer(user_answer)
    expected_n = normalize_answer(expected)
    if user == expected_n:
        return True
    user_num = _to_number(user)
    expected_num = _to_number(expected_n)
    if user_num is not None and expected_num is not None:
        return abs(user_num - expected_num) < 1e-6
    return False


def extract_answer_candidate(text: str) -> str:
    text = text.strip()
    match = re.search(r"(-?\d+[./]\d+|-?\d+\.\d+|-?\d+)", normalize_answer(text))
    return match.group(1) if match else text


def looks_like_answer(text: str) -> bool:
    compact = normalize_answer(text)
    if re.fullmatch(r"-?\d+([./]\d+)?", compact):
        return True
    return bool(re.search(r"(جواب|پاسخ|مساوی|برابر)\s*:?\s*-?\d", text))


def _to_number(value: str) -> float | None:
    try:
        if "/" in value and value.count("/") == 1:
            a, b = value.split("/")
            denom = float(b)
            if denom == 0:
                return None
            return float(a) / denom
        return float(value)
    except ValueError:
        return None


def _ex_add_sub() -> Exercise:
    if random.random() < 0.5:
        a, b = random.randint(2, 20), random.randint(1, 15)
        return Exercise(
            prompt=f"چند می‌شود؟ ${a} + {b} =$ ?",
            answer=str(a + b),
            hint="عددها را روی هم بگذار. می‌توانی از انگشت‌ها یا خط اعداد کمک بگیری.",
            explanation=f"جمع یعنی روی هم گذاشتن: ${a} + {b} = {a + b}$.",
        )
    a = random.randint(8, 25)
    b = random.randint(1, a - 1)
    return Exercise(
        prompt=f"چند می‌شود؟ ${a} - {b} =$ ?",
        answer=str(a - b),
        hint="از عدد بزرگ‌تر، عدد کوچک‌تر را کم کن.",
        explanation=f"تفریق یعنی کم کردن: ${a} - {b} = {a - b}$.",
    )


def _ex_mul_div() -> Exercise:
    if random.random() < 0.5:
        a, b = random.randint(2, 9), random.randint(2, 9)
        return Exercise(
            prompt=f"چند می‌شود؟ ${a} \\times {b} =$ ?",
            answer=str(a * b),
            hint=f"یعنی {b} را {a} بار با خودش جمع کن.",
            explanation=f"${a} \\times {b} = {a * b}$.",
        )
    b = random.randint(2, 8)
    q = random.randint(2, 9)
    a = b * q
    return Exercise(
        prompt=f"چند می‌شود؟ ${a} \\div {b} =$ ?",
        answer=str(q),
        hint="بپرس: چند بار عدد کوچک‌تر در عدد بزرگ‌تر جا می‌شود؟",
        explanation=f"${a} \\div {b} = {q}$ چون ${b} \\times {q} = {a}$.",
    )


def _ex_fractions() -> Exercise:
    if random.random() < 0.5:
        n = random.choice([2, 3, 4, 5])
        return Exercise(
            prompt=f"کسر $\\frac{{{n}}}{{{n * 2}}}$ را ساده کن.",
            answer=f"1/{n}",
            hint="صورت و مخرج را به بزرگ‌ترین عدد مشترکی که هر دو بر آن بخش‌پذیرند تقسیم کن.",
            explanation=f"$\\frac{{{n}}}{{{2 * n}}} = \\frac{{1}}{{{n}}}$ چون هر دو بر {n} بخش‌پذیرند.",
        )
    a, b = random.randint(1, 4), random.randint(1, 4)
    return Exercise(
        prompt=f"$\\frac{{{a}}}{{8}} + \\frac{{{b}}}{{8}}$ چند می‌شود؟",
        answer=f"{a + b}/8",
        hint="وقتی مخرج‌ها یکی است، فقط صورت‌ها را جمع کن.",
        explanation=f"مخرج‌ها یکی است؛ پس $\\frac{{{a + b}}}{{8}}$.",
    )


def _ex_decimals() -> Exercise:
    a = random.choice([1.2, 1.5, 2.25, 0.5, 3.1])
    b = random.choice([0.3, 0.5, 1.25, 0.2])
    result = round(a + b, 2)
    return Exercise(
        prompt=f"${a} + {b}$ چند می‌شود؟",
        answer=str(result),
        hint="ممیزها را زیر هم بگذار و مثل عدد معمولی جمع کن.",
        explanation=f"${a} + {b} = {result}$.",
    )


def _ex_percent() -> Exercise:
    percent = random.choice([10, 20, 25, 50])
    number = random.choice([40, 50, 80, 100, 200])
    result = int(percent / 100 * number)
    return Exercise(
        prompt=f"{percent} درصد از {number} چند می‌شود؟",
        answer=str(result),
        hint=f"یعنی $\\frac{{{percent}}}{{100}} \\times {number}$.",
        explanation=f"$\\frac{{{percent}}}{{100}} \\times {number} = {result}$.",
    )


def _ex_algebra() -> Exercise:
    x = random.randint(2, 12)
    a = random.randint(1, 9)
    return Exercise(
        prompt=f"اگر $x + {a} = {x + a}$ باشد، $x$ چند است؟",
        answer=str(x),
        hint=f"از هر دو طرف معادله {a} را کم کن.",
        explanation=f"$x = {x + a} - {a} = {x}$.",
    )


def _ex_geometry() -> Exercise:
    if random.random() < 0.5:
        side = random.randint(2, 10)
        return Exercise(
            prompt=f"مساحت مربعی با ضلع {side} چند است؟",
            answer=str(side * side),
            hint="مساحت مربع = ضلع × ضلع.",
            explanation=f"$ {side} \\times {side} = {side * side}$.",
        )
    length, width = random.randint(4, 12), random.randint(2, 8)
    return Exercise(
        prompt=f"مساحت مستطیلی به طول {length} و عرض {width} چند است؟",
        answer=str(length * width),
        hint="مساحت مستطیل = طول × عرض.",
        explanation=f"$ {length} \\times {width} = {length * width}$.",
    )
