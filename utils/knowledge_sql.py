import re
import sqlite3
import unicodedata
from pathlib import Path


def _database_dir() -> Path:
    return Path("database")


def _db_path() -> Path:
    return _database_dir() / "knowledge_index.db"


def _safe_read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8").strip()
    except Exception:
        return ""


def _normalize_vi(text: str) -> str:
    s = (text or "").lower().strip()
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    s = re.sub(r"[^a-z0-9\s._-]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def _synonyms_path() -> Path:
    return _database_dir() / "danh_sach_tu_khoa_tim_kiem_dong_nghia.txt"


def _load_synonym_map() -> dict[str, list[str]]:
    mapping: dict[str, list[str]] = {}
    raw = _safe_read(_synonyms_path())
    if not raw:
        return mapping

    for line in raw.splitlines():
        row = line.strip()
        if not row or row.startswith("#"):
            continue
        if ":" not in row:
            continue
        left, right = row.split(":", 1)
        key = _normalize_vi(left)
        values = [_normalize_vi(v) for v in right.split(",")]
        values = [v for v in values if v]
        if key:
            mapping[key] = values
    return mapping


def _expand_terms(base_terms: list[str], synonym_map: dict[str, list[str]]) -> list[str]:
    expanded = list(base_terms)
    seen = set(expanded)
    for term in base_terms:
        extra = synonym_map.get(term, [])
        for e in extra:
            if e not in seen:
                expanded.append(e)
                seen.add(e)
    return expanded


# Luôn tối đa 3 ứng viên hiển thị / chờ chọn; nội dung file chỉ đọc 1 file / 1 lần gọi LLM.
MAX_DOC_CANDIDATES = 3


def _run_scored_search(
    terms: list[str],
    limit: int,
) -> list[dict]:
    if not terms:
        return []
    db_path = _db_path()
    if not db_path.exists():
        return []
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
    except Exception:
        return []
    try:
        score_parts = []
        params = []
        for term in terms:
            like = f"%{term}%"
            score_parts.append(
                "("
                "CASE WHEN file_name_norm LIKE ? THEN 3 ELSE 0 END + "
                "CASE WHEN title_norm LIKE ? THEN 2 ELSE 0 END + "
                "CASE WHEN description_norm LIKE ? THEN 1 ELSE 0 END"
                ")"
            )
            params.extend([like, like, like])

        score_expr = " + ".join(score_parts)
        sql = f"""
        SELECT
            file_name,
            title,
            description,
            preview,
            ({score_expr}) AS match_score
        FROM knowledge_docs
        WHERE ({score_expr}) > 0
        ORDER BY match_score DESC, file_name ASC
        LIMIT ?
        """
        query_params = params + params + [limit]
        rows = conn.execute(sql, query_params).fetchall()
        return [dict(r) for r in rows]
    except Exception:
        return []
    finally:
        try:
            conn.close()
        except Exception:
            pass


def _first_docs_in_db(limit: int) -> list[dict]:
    db_path = _db_path()
    if not db_path.exists():
        return []
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT file_name, title, description, preview, 0 AS match_score
            FROM knowledge_docs
            ORDER BY file_name ASC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]
    except Exception:
        return []
    finally:
        try:
            conn.close()
        except Exception:
            pass


def _filename_to_description(file_name: str) -> str:
    stem = Path(file_name).stem
    text = stem.replace("_", " ").replace("-", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _preview_from_content(content: str, max_len: int = 220) -> str:
    one_line = " ".join(content.split())
    return one_line[:max_len]


def build_knowledge_index() -> None:
    database_dir = _database_dir()
    try:
        database_dir.mkdir(parents=True, exist_ok=True)
    except Exception:
        return
    if not database_dir.exists():
        return

    db_path = _db_path()
    try:
        conn = sqlite3.connect(db_path)
    except Exception:
        return
    try:
        conn.execute("DROP TABLE IF EXISTS knowledge_docs")
        conn.execute(
            """
            CREATE TABLE knowledge_docs (
                file_name TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                preview TEXT NOT NULL,
                file_name_norm TEXT NOT NULL,
                title_norm TEXT NOT NULL,
                description_norm TEXT NOT NULL
            )
            """
        )

        txt_files = sorted(database_dir.glob("*.txt"))
        for txt_file in txt_files:
            if txt_file.name.lower() in {"huong_dan.txt", "danh_sach_tu_khoa_tim_kiem_dong_nghia.txt", "cach_thiet_lap_file_txt.txt"}:
                continue

            content = _safe_read(txt_file)
            if not content:
                continue

            first_line = content.splitlines()[0].strip() if content.splitlines() else ""
            title = first_line if first_line else _filename_to_description(txt_file.name)
            description = _filename_to_description(txt_file.name)
            preview = _preview_from_content(content)
            file_name_norm = _normalize_vi(txt_file.name)
            title_norm = _normalize_vi(title)
            description_norm = _normalize_vi(description)

            conn.execute(
                """
                INSERT INTO knowledge_docs (
                    file_name, title, description, preview,
                    file_name_norm, title_norm, description_norm
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    txt_file.name,
                    title,
                    description,
                    preview,
                    file_name_norm,
                    title_norm,
                    description_norm,
                ),
            )

        conn.execute("CREATE INDEX IF NOT EXISTS idx_docs_title_norm ON knowledge_docs(title_norm)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_docs_desc_norm ON knowledge_docs(description_norm)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_docs_file_norm ON knowledge_docs(file_name_norm)")

        conn.commit()
    except Exception:
        try:
            conn.rollback()
        except Exception:
            pass
    finally:
        try:
            conn.close()
        except Exception:
            pass


def search_knowledge_docs(query: str, limit: int | None = None) -> list[dict]:
    """
    Tra cứu SQL (chuẩn): từ khóa tối thiểu 2 ký tự sau normalize.
    Trả về tối đa MAX_DOC_CANDIDATES (mặc định 3) — chỉ metadata, không đọc nội dung file.
    """
    cap = limit if limit is not None else MAX_DOC_CANDIDATES
    cap = min(cap, MAX_DOC_CANDIDATES)

    query_norm = _normalize_vi(query)
    terms = [t.strip() for t in re.split(r"[,\s]+", query_norm) if len(t.strip()) >= 2]
    if not terms:
        return []
    try:
        synonym_map = _load_synonym_map()
        terms = _expand_terms(terms[:8], synonym_map)[:20]
    except Exception:
        terms = terms[:20]

    return _run_scored_search(terms, cap)


def search_knowledge_docs_relaxed(query: str, limit: int | None = None) -> list[dict]:
    """
    Fallback gọn: từ khóa tối thiểu 1 ký tự (sau normalize), có synonym.
    Dùng khi search_knowledge_docs không trả về dòng nào.
    """
    cap = limit if limit is not None else MAX_DOC_CANDIDATES
    cap = min(cap, MAX_DOC_CANDIDATES)

    query_norm = _normalize_vi(query)
    terms = [t.strip() for t in re.split(r"[,\s]+", query_norm) if len(t.strip()) >= 1]
    terms = [t for t in terms if re.match(r"^[a-z0-9._-]+$", t)]
    if not terms:
        return []
    try:
        synonym_map = _load_synonym_map()
        terms = _expand_terms(terms[:12], synonym_map)[:25]
    except Exception:
        terms = terms[:25]

    return _run_scored_search(terms, cap)


def suggest_docs_fallback_titles(query: str, limit: int | None = None) -> tuple[list[dict], str]:
    """
    Khi strict + relaxed đều không khớp: trả về tối đa 3 bản ghi đầu trong DB (gợi ý chọn).
    Trả về (danh_sach, nguon): nguon = 'guess' | 'relaxed' | 'strict' (dùng ở app để giải thích).
    """
    cap = limit if limit is not None else MAX_DOC_CANDIDATES
    cap = min(cap, MAX_DOC_CANDIDATES)

    strict = search_knowledge_docs(query, limit=cap)
    if strict:
        for d in strict:
            d["pick_source"] = "strict"
        return strict, "strict"

    relaxed = search_knowledge_docs_relaxed(query, limit=cap)
    if relaxed:
        for d in relaxed:
            d["pick_source"] = "relaxed"
        return relaxed, "relaxed"

    guess = _first_docs_in_db(cap)
    for d in guess:
        d["pick_source"] = "guess"
    return guess, "guess"


def load_doc_content(file_name: str) -> str:
    """Chỉ đọc đúng một file trong database mỗi lần gọi (nội dung đầy đủ cho LLM)."""
    path = _database_dir() / file_name
    return _safe_read(path)
