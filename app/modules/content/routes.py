"""
=============================================================================
模块：教学内容（content）- 路由定义
=============================================================================
负责人：角色3
涉及数据表：categories, contents, favorites, likes
=============================================================================
"""

import math
import os
import re
from datetime import date, datetime
from html import escape as html_escape
from urllib.parse import quote

from flask import current_app, request, render_template

from app.models.db import get_db
from app.modules.content import content_bp
from utils.auth import get_current_user
from utils.response import error, success


SYNONYMS = {
    "跑步": ["慢跑", "有氧", "耐力"],
    "慢跑": ["跑步", "有氧", "耐力"],
    "有氧": ["跑步", "慢跑", "燃脂"],
    "力量": ["抗阻", "增肌", "肌力"],
    "增肌": ["力量", "抗阻", "肌力"],
    "康复": ["恢复", "拉伸", "放松"],
    "拉伸": ["康复", "恢复", "柔韧"],
    "篮球": ["球类", "投篮", "运球"],
    "足球": ["球类", "传球", "射门"],
    "羽毛球": ["球类", "挥拍", "步法"],
    "瑜伽": ["柔韧", "拉伸", "放松"],
}

CORRECTIONS = {
    "蓝球": "篮球",
    "足求": "足球",
    "瑜加": "瑜伽",
    "羽毛求": "羽毛球",
}

CONTENT_TYPES = {
    "article": "文章",
    "video": "视频",
    "image": "图集",
    "audio": "音频",
}

DEFAULT_DEBUG_TEST_USER_ID = 4

COVER_KEYWORDS = [
    ("badminton", ["羽毛球", "杀球", "挥拍", "步法"]),
    ("basketball", ["篮球", "投篮", "运球"]),
    ("football", ["足球", "射门", "带球"]),
    ("running", ["跑步", "慢跑", "有氧", "耐力", "燃脂", "HIIT", "5公里"]),
    ("strength", ["力量", "增肌", "哑铃", "杠铃", "抗阻", "卧推", "引体向上", "深蹲"]),
    ("rehab", ["康复", "拉伸", "恢复", "放松", "柔韧", "跑步膝"]),
    ("yoga", ["瑜伽", "普拉提", "拜日式"]),
]

COVER_STYLES = {
    "badminton": {
        "label": "羽毛球",
        "bg": "#EAF7F1",
        "accent": "#2ECC71",
        "soft": "#C8EDDD",
        "icon": "badminton",
    },
    "basketball": {
        "label": "篮球",
        "bg": "#FFF3EC",
        "accent": "#FF6B35",
        "soft": "#FFD8C5",
        "icon": "ball",
    },
    "football": {
        "label": "足球",
        "bg": "#EEF7F0",
        "accent": "#27AE60",
        "soft": "#CDEDD6",
        "icon": "football",
    },
    "running": {
        "label": "有氧训练",
        "bg": "#EAF4FF",
        "accent": "#3498DB",
        "soft": "#CFE8FF",
        "icon": "running",
    },
    "strength": {
        "label": "力量训练",
        "bg": "#F3F1FF",
        "accent": "#6C5CE7",
        "soft": "#DDD8FF",
        "icon": "strength",
    },
    "rehab": {
        "label": "康复训练",
        "bg": "#F0FAF7",
        "accent": "#16A085",
        "soft": "#D4F1E9",
        "icon": "rehab",
    },
    "yoga": {
        "label": "瑜伽拉伸",
        "bg": "#FFF1F7",
        "accent": "#D65A8A",
        "soft": "#FFD4E5",
        "icon": "yoga",
    },
    "general": {
        "label": "健身指导",
        "bg": "#F5F6FA",
        "accent": "#FF6B35",
        "soft": "#E8E8E8",
        "icon": "general",
    },
}


def _json_ready(value):
    if isinstance(value, (datetime, date)):
        return value.strftime("%Y-%m-%d %H:%M:%S") if isinstance(value, datetime) else value.isoformat()
    return value


def _normalize_rows(rows):
    normalized = []
    for row in rows:
        item = {key: _json_ready(value) for key, value in row.items()}
        if "cover_image" in item:
            item["raw_cover_image"] = item.get("cover_image")
            item["fallback_cover_image"] = _get_category_fallback_image(
                item.get("category_name"),
                item.get("title"),
                item.get("content_type"),
            )
            item["cover_image"] = _get_content_cover_image(item)
        if "favorite_count" in item:
            item["favorite_count"] = item.get("favorite_count") or 0
        if "like_count" in item:
            item["like_count"] = item.get("like_count") or 0
        if "match_score" in item:
            item["match_score"] = int(item.get("match_score") or 0)
        if "favorited" in item:
            item["favorited"] = bool(item.get("favorited", False))
        if "liked" in item:
            item["liked"] = bool(item.get("liked", False))
        normalized.append(item)
    return normalized


def _static_url_exists(url):
    if not url or url.startswith("data:image/"):
        return bool(url)

    try:
        static_url_path = current_app.static_url_path or "/static"
        static_folder = current_app.static_folder
    except RuntimeError:
        return False

    if not static_folder or not url.startswith(static_url_path + "/"):
        return False

    relative_path = url[len(static_url_path):].lstrip("/").replace("/", os.sep)
    return os.path.isfile(os.path.join(static_folder, relative_path))


def _normalize_image_url(url):
    if url is None:
        return ""

    raw_url = str(url).strip().replace("\\", "/")
    if not raw_url or raw_url.lower() in {"none", "null", "undefined", "#"}:
        return ""

    if raw_url.startswith(("http://", "https://", "//", "data:image/")):
        return raw_url

    candidates = []
    if raw_url.startswith("/static/"):
        candidates.append(raw_url)
    elif raw_url.startswith("static/"):
        candidates.append("/" + raw_url)
    elif raw_url.startswith("/uploads/"):
        candidates.append("/static" + raw_url)
    elif raw_url.startswith("uploads/"):
        candidates.append("/static/" + raw_url)
    elif raw_url.startswith(("contents/", "defaults/", "images/", "img/")):
        candidates.append("/static/uploads/" + raw_url)
        candidates.append("/static/" + raw_url)
    elif raw_url.startswith("/"):
        candidates.append(raw_url)
    else:
        candidates.append("/static/uploads/" + raw_url)
        candidates.append("/static/" + raw_url)

    for candidate in candidates:
        if candidate.startswith("/static/") and _static_url_exists(candidate):
            return candidate

    return ""


def _detect_cover_kind(category_name, title, content_type):
    title_text = str(title or "")
    category_text = str(category_name or "")

    for kind, keywords in COVER_KEYWORDS:
        if any(keyword in title_text for keyword in keywords):
            return kind

    for kind, keywords in COVER_KEYWORDS:
        if any(keyword in category_text for keyword in keywords):
            return kind

    if content_type == "video":
        return "running"
    return "general"


def _cover_svg_icon(icon, accent):
    if icon == "badminton":
        return f"""
            <ellipse cx="520" cy="190" rx="52" ry="76" fill="none" stroke="{accent}" stroke-width="14" transform="rotate(-24 520 190)"/>
            <line x1="484" y1="245" x2="395" y2="335" stroke="{accent}" stroke-width="18" stroke-linecap="round"/>
            <path d="M555 272 L610 344 L500 330 Z" fill="none" stroke="{accent}" stroke-width="12" stroke-linejoin="round"/>
            <line x1="520" y1="300" x2="572" y2="338" stroke="{accent}" stroke-width="8"/>
        """
    if icon == "ball":
        return f"""
            <circle cx="535" cy="225" r="92" fill="none" stroke="{accent}" stroke-width="16"/>
            <path d="M443 225 H627 M535 133 C500 182 500 268 535 317 M535 133 C570 182 570 268 535 317" fill="none" stroke="{accent}" stroke-width="10" stroke-linecap="round"/>
        """
    if icon == "football":
        return f"""
            <circle cx="535" cy="225" r="92" fill="none" stroke="{accent}" stroke-width="16"/>
            <polygon points="535,168 589,207 568,270 502,270 481,207" fill="{accent}" opacity="0.18" stroke="{accent}" stroke-width="8"/>
            <line x1="535" y1="168" x2="535" y2="128" stroke="{accent}" stroke-width="8"/>
            <line x1="589" y1="207" x2="626" y2="196" stroke="{accent}" stroke-width="8"/>
            <line x1="568" y1="270" x2="592" y2="304" stroke="{accent}" stroke-width="8"/>
            <line x1="502" y1="270" x2="478" y2="304" stroke="{accent}" stroke-width="8"/>
            <line x1="481" y1="207" x2="444" y2="196" stroke="{accent}" stroke-width="8"/>
        """
    if icon == "running":
        return f"""
            <circle cx="500" cy="145" r="24" fill="{accent}"/>
            <path d="M488 180 L548 202 L508 238 L568 310" fill="none" stroke="{accent}" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M506 236 L448 302 M540 202 L594 176" fill="none" stroke="{accent}" stroke-width="16" stroke-linecap="round"/>
            <path d="M420 332 C480 352 560 352 640 330" fill="none" stroke="{accent}" stroke-width="10" stroke-linecap="round" opacity="0.6"/>
        """
    if icon == "strength":
        return f"""
            <line x1="430" y1="225" x2="640" y2="225" stroke="{accent}" stroke-width="24" stroke-linecap="round"/>
            <rect x="385" y="174" width="36" height="102" rx="8" fill="{accent}" opacity="0.9"/>
            <rect x="335" y="188" width="36" height="74" rx="8" fill="{accent}" opacity="0.55"/>
            <rect x="649" y="174" width="36" height="102" rx="8" fill="{accent}" opacity="0.9"/>
            <rect x="699" y="188" width="36" height="74" rx="8" fill="{accent}" opacity="0.55"/>
        """
    if icon == "rehab":
        return f"""
            <path d="M515 132 C468 170 456 230 500 270 C538 304 604 296 638 244" fill="none" stroke="{accent}" stroke-width="16" stroke-linecap="round"/>
            <path d="M628 178 V268 M583 223 H673" stroke="{accent}" stroke-width="18" stroke-linecap="round"/>
            <path d="M440 306 C492 268 552 266 604 306" fill="none" stroke="{accent}" stroke-width="12" stroke-linecap="round" opacity="0.55"/>
        """
    if icon == "yoga":
        return f"""
            <circle cx="535" cy="148" r="24" fill="{accent}"/>
            <path d="M535 185 C508 228 500 262 535 292 C570 262 562 228 535 185 Z" fill="{accent}" opacity="0.18" stroke="{accent}" stroke-width="12"/>
            <path d="M535 288 C486 252 440 250 400 300 M535 288 C584 252 630 250 670 300" fill="none" stroke="{accent}" stroke-width="16" stroke-linecap="round"/>
        """
    return f"""
        <circle cx="535" cy="225" r="88" fill="none" stroke="{accent}" stroke-width="16"/>
        <path d="M495 225 H575 M535 185 V265" stroke="{accent}" stroke-width="16" stroke-linecap="round"/>
    """


def _build_cover_svg(kind, label):
    style = COVER_STYLES.get(kind, COVER_STYLES["general"])
    safe_label = html_escape(label or style["label"])
    safe_subtitle = html_escape(style["label"])
    icon = _cover_svg_icon(style["icon"], style["accent"])
    svg = f"""
        <svg xmlns="http://www.w3.org/2000/svg" width="800" height="450" viewBox="0 0 800 450">
            <rect width="800" height="450" rx="0" fill="{style["bg"]}"/>
            <circle cx="120" cy="80" r="88" fill="{style["soft"]}" opacity="0.75"/>
            <circle cx="715" cy="382" r="120" fill="{style["soft"]}" opacity="0.65"/>
            <path d="M70 350 C210 285 330 322 455 260 C565 205 645 198 742 226" fill="none" stroke="{style["soft"]}" stroke-width="28" stroke-linecap="round"/>
            <text x="76" y="190" font-family="Microsoft YaHei, PingFang SC, Arial, sans-serif" font-size="52" font-weight="700" fill="#1A1A2E">{safe_label}</text>
            <text x="80" y="240" font-family="Microsoft YaHei, PingFang SC, Arial, sans-serif" font-size="24" fill="#666">{safe_subtitle}</text>
            {icon}
        </svg>
    """
    return "data:image/svg+xml;utf8," + quote(" ".join(svg.split()))


def _get_category_fallback_image(category_name, title, content_type):
    kind = _detect_cover_kind(category_name, title, content_type)
    label = COVER_STYLES.get(kind, COVER_STYLES["general"])["label"]

    title_text = str(title or "")
    for sport in ["羽毛球", "篮球", "足球", "跑步", "慢跑", "HIIT", "哑铃", "杠铃", "康复", "拉伸", "瑜伽"]:
        if sport in title_text:
            label = sport
            break

    return _build_cover_svg(kind, label)


def _get_content_cover_image(row):
    normalized = _normalize_image_url(row.get("raw_cover_image") or row.get("cover_image"))
    if normalized:
        return normalized
    return row.get("fallback_cover_image") or _get_category_fallback_image(
        row.get("category_name"),
        row.get("title"),
        row.get("content_type"),
    )


def _get_pagination():
    try:
        page = int(request.args.get("page", 1))
    except (TypeError, ValueError):
        page = 1
    try:
        page_size = int(request.args.get("page_size", 10))
    except (TypeError, ValueError):
        page_size = 10

    page = max(page, 1)
    page_size = min(max(page_size, 1), 100)
    return page, page_size, (page - 1) * page_size


def _keyword_tokens(keyword):
    return [token for token in re.split(r"\s+", keyword.strip()) if token]


def _min_token_hits(token_count):
    if token_count <= 1:
        return 1
    if token_count == 2:
        return 1
    if token_count == 3:
        return 2
    return int(math.ceil(token_count * 0.6))


def _unique_terms(terms):
    result = []
    for term in terms:
        term = (term or "").strip()
        if term and term not in result:
            result.append(term)
    return result


def _expand_keyword(keyword, tokens):
    synonym_terms = []
    correction_terms = []

    for term in [keyword] + tokens:
        synonym_terms.extend(SYNONYMS.get(term, []))
        if term in CORRECTIONS:
            correction_terms.append(CORRECTIONS[term])

    return _unique_terms(synonym_terms), _unique_terms(correction_terms)


def _to_positive_int(value, field_name="test_user_id"):
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        return None, error(msg=f"{field_name} 参数不合法", code=400)

    if parsed <= 0:
        return None, error(msg=f"{field_name} 参数不合法", code=400)
    return parsed, None


def _get_json_body():
    if not request.is_json:
        return {}
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def _get_request_test_user_id(default_when_missing=False):
    raw_user_id = request.args.get("test_user_id")
    if raw_user_id in (None, ""):
        raw_user_id = _get_json_body().get("test_user_id")
    if raw_user_id in (None, "") and default_when_missing:
        raw_user_id = DEFAULT_DEBUG_TEST_USER_ID
    if raw_user_id in (None, ""):
        return 0, None
    return _to_positive_int(raw_user_id)


def _current_user_id_optional():
    user = get_current_user()
    if user and user.get("id"):
        user_id, parse_error = _to_positive_int(user.get("id"), "user_id")
        return 0 if parse_error else user_id

    if current_app.config.get("DEBUG"):
        user_id, parse_error = _get_request_test_user_id(default_when_missing=False)
        return 0 if parse_error else user_id
    return 0


def _get_content_action_user_id():
    user = get_current_user()
    if user and user.get("id"):
        return _to_positive_int(user.get("id"), "user_id")

    if not current_app.config.get("DEBUG"):
        return None, error(msg="请先登录", code=401)

    return _get_request_test_user_id(default_when_missing=True)


def _page_response(total, page, page_size, rows):
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "list": _normalize_rows(rows),
    }


def _base_content_select(user_id=0, include_text=False):
    text_field = "c.content_text," if include_text else ""
    return f"""
        SELECT
            c.id,
            c.title,
            c.category_id,
            cat.name AS category_name,
            c.content_type,
            {text_field}
            c.cover_image,
            c.author,
            c.favorite_count,
            c.like_count,
            c.published_at,
            c.created_at,
            IF(f.id IS NULL, 0, 1) AS favorited,
            IF(lk.id IS NULL, 0, 1) AS liked
    """


def _base_content_from(user_id=0):
    return """
        FROM contents c
        LEFT JOIN categories cat ON c.category_id = cat.id
        LEFT JOIN favorites f ON f.content_id = c.id AND f.user_id = %s
        LEFT JOIN likes lk ON lk.content_id = c.id AND lk.user_id = %s
    """, [user_id, user_id]


def _filters_from_request():
    keyword = (request.args.get("keyword") or "").strip()
    category_id = (request.args.get("category_id") or "").strip()
    content_type = (request.args.get("content_type") or "").strip()
    return keyword, category_id, content_type


def _build_content_query(count_only=False, user_id=0):
    keyword, category_id, content_type = _filters_from_request()
    conditions = ["c.status = %s"]
    where_params = ["published"]

    if category_id:
        conditions.append("c.category_id = %s")
        where_params.append(category_id)

    if content_type:
        conditions.append("c.content_type = %s")
        where_params.append(content_type)

    score_parts = ["0"]
    score_params = []
    title_level_checks = []
    title_level_params = []

    if keyword:
        tokens = _keyword_tokens(keyword)
        synonyms, corrections = _expand_keyword(keyword, tokens)
        keyword_like = f"%{keyword}%"
        keyword_prefix = f"{keyword}%"
        search_checks = []
        search_params = []
        token_hit_parts = []
        token_hit_params = []

        search_checks.append("c.title = %s")
        search_params.append(keyword)
        score_parts.append("CASE WHEN c.title = %s THEN 1000 ELSE 0 END")
        score_params.append(keyword)

        search_checks.extend(["c.title LIKE %s", "c.title LIKE %s"])
        search_params.extend([keyword_prefix, keyword_like])
        title_level_checks.extend(["c.title LIKE %s", "c.title LIKE %s"])
        title_level_params.extend([keyword_prefix, keyword_like])
        score_parts.append("CASE WHEN c.title LIKE %s THEN 700 ELSE 0 END")
        score_parts.append("CASE WHEN c.title LIKE %s THEN 500 ELSE 0 END")
        score_params.extend([keyword_prefix, keyword_like])

        search_checks.extend([
            "c.content_text LIKE %s",
            "c.description LIKE %s",
            "cat.name LIKE %s",
        ])
        search_params.extend([keyword_like, keyword_like, keyword_like])
        score_parts.append("CASE WHEN c.content_text LIKE %s OR c.description LIKE %s THEN 120 ELSE 0 END")
        score_parts.append("CASE WHEN cat.name LIKE %s THEN 80 ELSE 0 END")
        score_params.extend([keyword_like, keyword_like, keyword_like])

        for token in tokens:
            token_like = f"%{token}%"
            search_checks.extend([
                "c.title LIKE %s",
                "c.content_text LIKE %s",
                "c.description LIKE %s",
                "cat.name LIKE %s",
            ])
            search_params.extend([token_like, token_like, token_like, token_like])
            title_level_checks.append("c.title LIKE %s")
            title_level_params.append(token_like)
            score_parts.append("CASE WHEN c.title LIKE %s THEN 120 ELSE 0 END")
            score_parts.append("CASE WHEN c.content_text LIKE %s OR c.description LIKE %s THEN 40 ELSE 0 END")
            score_params.extend([token_like, token_like, token_like])
            token_hit_parts.append(
                "CASE WHEN c.title LIKE %s OR c.content_text LIKE %s OR c.description LIKE %s OR cat.name LIKE %s "
                "THEN 1 ELSE 0 END"
            )
            token_hit_params.extend([token_like, token_like, token_like, token_like])

        if token_hit_parts:
            search_checks.append(f"(({'+'.join(token_hit_parts)}) >= %s)")
            search_params.extend(token_hit_params)
            search_params.append(_min_token_hits(len(tokens)))

        for term in synonyms:
            term_like = f"%{term}%"
            search_checks.append("(c.title LIKE %s OR c.content_text LIKE %s OR c.description LIKE %s OR cat.name LIKE %s)")
            search_params.extend([term_like, term_like, term_like, term_like])
            score_parts.append(
                "CASE WHEN c.title LIKE %s OR c.content_text LIKE %s OR c.description LIKE %s OR cat.name LIKE %s "
                "THEN 30 ELSE 0 END"
            )
            score_params.extend([term_like, term_like, term_like, term_like])

        for term in corrections:
            term_like = f"%{term}%"
            search_checks.append("(c.title LIKE %s OR c.content_text LIKE %s OR c.description LIKE %s OR cat.name LIKE %s)")
            search_params.extend([term_like, term_like, term_like, term_like])
            score_parts.append(
                "CASE WHEN c.title LIKE %s THEN 90 "
                "WHEN c.content_text LIKE %s OR c.description LIKE %s OR cat.name LIKE %s THEN 30 ELSE 0 END"
            )
            score_params.extend([term_like, term_like, term_like, term_like])

        conditions.append("(" + " OR ".join(search_checks) + ")")
        where_params.extend(search_params)

    where_sql = " WHERE " + " AND ".join(conditions)

    if count_only:
        sql = "SELECT COUNT(*) AS total FROM contents c LEFT JOIN categories cat ON c.category_id = cat.id" + where_sql
        return sql, where_params

    user_from_sql, user_params = _base_content_from(user_id)
    score_sql = " + ".join(score_parts)
    title_level_sql = " OR ".join(title_level_checks) if title_level_checks else "0"
    match_level_sql = f"""
        CASE
            WHEN c.title = %s THEN 'best'
            WHEN {title_level_sql} THEN 'title'
            WHEN ({score_sql}) > 0 THEN 'similar'
            ELSE 'normal'
        END AS match_level
    """
    match_label_sql = f"""
        CASE
            WHEN c.title = %s THEN '最佳匹配'
            WHEN {title_level_sql} THEN '标题相关'
            WHEN ({score_sql}) > 0 THEN '相似结果'
            ELSE ''
        END AS match_label
    """

    select_sql = _base_content_select(user_id)
    if keyword:
        query_params = (
            score_params
            + [keyword] + title_level_params + score_params
            + [keyword] + title_level_params + score_params
            + user_params
            + where_params
        )
        sql = f"""
            {select_sql},
            ({score_sql}) AS match_score,
            {match_level_sql},
            {match_label_sql}
            {user_from_sql}
            {where_sql}
            ORDER BY match_score DESC, COALESCE(c.published_at, c.created_at) DESC, c.id DESC
        """
        return sql, query_params

    sql = f"""
        {select_sql},
        0 AS match_score,
        'normal' AS match_level,
        '' AS match_label
        {user_from_sql}
        {where_sql}
        ORDER BY COALESCE(c.published_at, c.created_at) DESC, c.id DESC
    """
    return sql, user_params + where_params


def _query_content_page():
    page, page_size, offset = _get_pagination()
    user_id = _current_user_id_optional()
    count_sql, count_params = _build_content_query(count_only=True)
    data_sql, data_params = _build_content_query(user_id=user_id)
    data_sql = f"{data_sql} LIMIT %s OFFSET %s"
    data_params.extend([page_size, offset])

    db = get_db()
    total_row = db.query_one(count_sql, count_params)
    rows = db.query(data_sql, data_params)
    return _page_response(total_row["total"] if total_row else 0, page, page_size, rows)


def _wants_json_response():
    if request.args.get("format", "").lower() == "json":
        return True
    if request.args.get("ajax") == "1":
        return True
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return True

    accepts = request.accept_mimetypes
    return accepts["application/json"] > accepts["text/html"]


def _content_list_json_response():
    return success(data=_query_content_page())


def _get_published_content(content_id):
    db = get_db()
    return db.query_one(
        """
        SELECT
            c.id, c.title, c.category_id, cat.name AS category_name,
            c.content_type, c.content_text, c.cover_image, c.author,
            c.favorite_count, c.like_count, c.published_at, c.created_at
        FROM contents c
        LEFT JOIN categories cat ON c.category_id = cat.id
        WHERE c.id = %s AND c.status = %s
        """,
        (content_id, "published"),
    )


def _relation_exists(table_name, user_id, content_id):
    db = get_db()
    row = db.query_one(
        f"SELECT id FROM {table_name} WHERE user_id = %s AND content_id = %s",
        (user_id, content_id),
    )
    return bool(row)


def _toggle_relation(content_id, table_name, state_name, count_field):
    user_id, user_error = _get_content_action_user_id()
    if user_error:
        return user_error

    content = _get_published_content(content_id)
    if not content:
        return error(msg="内容不存在或未发布", code=404)

    db = get_db()
    existed = _relation_exists(table_name, user_id, content_id)

    try:
        if existed:
            db.execute(
                f"DELETE FROM {table_name} WHERE user_id = %s AND content_id = %s",
                (user_id, content_id),
            )
            active = False
        else:
            db.execute(
                f"INSERT INTO {table_name} (user_id, content_id) VALUES (%s, %s)",
                (user_id, content_id),
            )
            active = True
        db.commit()
    except Exception:
        db.rollback()
        return error(msg="操作失败，请稍后重试", code=500)

    count_row = db.query_one(f"SELECT {count_field} FROM contents WHERE id = %s", (content_id,))
    return success(data={
        state_name: active,
        count_field: count_row[count_field] if count_row else 0,
    })


@content_bp.route("/status", methods=["GET"])
def status():
    return success(data={
        "module": "教学内容",
        "status": "已开发",
        "developer": "角色3",
        "tables": ["categories", "contents", "favorites", "likes"],
    })


@content_bp.route("/", methods=["GET"])
@content_bp.route("/page", methods=["GET"])
def list_page():
    return render_template("content_list.html", content_types=CONTENT_TYPES)


@content_bp.route("/view/<int:content_id>", methods=["GET"])
def detail_page(content_id):
    return render_template("content_detail.html", content_id=content_id)


@content_bp.route("/categories", methods=["GET"])
def categories():
    db = get_db()
    rows = db.query(
        """
        SELECT id, name, description, sort_order, status, created_at
        FROM categories
        WHERE status = %s
        ORDER BY sort_order DESC, id ASC
        """,
        ("active",),
    )
    return success(data=_normalize_rows(rows))


@content_bp.route("/list", methods=["GET"])
def content_list():
    if _wants_json_response():
        return _content_list_json_response()
    return render_template("content_list.html", content_types=CONTENT_TYPES)


@content_bp.route("/search", methods=["GET"])
def content_search():
    return success(data=_query_content_page())


@content_bp.route("/detail/<int:id>", methods=["GET"])
def content_detail(id):
    row = _get_published_content(id)
    if not row:
        return error(msg="内容不存在或未发布", code=404)

    user_id = _current_user_id_optional()
    row["favorited"] = _relation_exists("favorites", user_id, id) if user_id else False
    row["liked"] = _relation_exists("likes", user_id, id) if user_id else False
    return success(data=_normalize_rows([row])[0])


@content_bp.route("/<int:id>/favorite", methods=["POST"])
def toggle_favorite(id):
    return _toggle_relation(id, "favorites", "favorited", "favorite_count")


@content_bp.route("/<int:id>/like", methods=["POST"])
def toggle_like(id):
    return _toggle_relation(id, "likes", "liked", "like_count")


@content_bp.route("/my-favorites", methods=["GET"])
def my_favorites():
    page, page_size, offset = _get_pagination()
    user_id, user_error = _get_content_action_user_id()
    if user_error:
        return user_error

    db = get_db()

    total_row = db.query_one(
        """
        SELECT COUNT(*) AS total
        FROM favorites f
        JOIN contents c ON f.content_id = c.id
        WHERE f.user_id = %s AND c.status = %s
        """,
        (user_id, "published"),
    )
    rows = db.query(
        """
        SELECT
            c.id,
            c.title,
            c.category_id,
            cat.name AS category_name,
            c.content_type,
            c.cover_image,
            c.author,
            c.favorite_count,
            c.like_count,
            c.published_at,
            c.created_at,
            1 AS favorited,
            IF(lk.id IS NULL, 0, 1) AS liked,
            0 AS match_score,
            'normal' AS match_level,
            '' AS match_label
        FROM favorites f
        JOIN contents c ON f.content_id = c.id
        LEFT JOIN categories cat ON c.category_id = cat.id
        LEFT JOIN likes lk ON lk.content_id = c.id AND lk.user_id = %s
        WHERE f.user_id = %s AND c.status = %s
        ORDER BY f.created_at DESC, c.id DESC
        LIMIT %s OFFSET %s
        """,
        (user_id, user_id, "published", page_size, offset),
    )
    total = total_row["total"] if total_row else 0
    return success(data=_page_response(total, page, page_size, rows))
