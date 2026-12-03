"""Write every HTML page, the search index, the sitemap and robots.txt.

All markup lives in website/templates/; this module only prepares the context
each template needs.
"""

import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from markupsafe import Markup

from . import collect, config, notebooks, quizzes, rendering, templating
from .collect import Module, PageRef


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _page_title(*parts: str) -> str:
    return " | ".join(part for part in parts if part)


# ---------------------------------------------------------------------------
# Notebook and solution pages
# ---------------------------------------------------------------------------


def _stage_maps(modules: List[Module]) -> Tuple[Dict[str, int], Dict[str, str]]:
    """(module number -> stage index, module number -> stage title)."""
    roadmap = _roadmap(modules)
    stage_of = _stage_of(roadmap)
    titles = {m.num: str(stage["title"]) for stage in roadmap for m in stage["members"]}
    stage_of.update(config.MATH_STAGE_OF)
    titles.update(config.MATH_STAGE_TITLES)
    return stage_of, titles


def _all_elements() -> Dict[str, Tuple[str, str]]:
    merged = dict(config.MODULE_ELEMENTS)
    merged.update(config.MATH_MODULE_ELEMENTS)
    return merged


def write_notebook_pages(
    modules: List[Module],
    order: List[PageRef],
    dist_dir: Path,
    all_modules: Optional[List[Module]] = None,
) -> None:
    prefix = "../../"
    stage_of, stage_titles = _stage_maps(all_modules if all_modules is not None else modules)
    elements = _all_elements()
    for module in modules:
        file_prefix = "%sfiles/%s/" % (prefix, module.slug)
        quiz_modules = all_modules if all_modules is not None else modules
        # Shared by the lecture/exercise reader and the solution reader.
        reader_context = {
            "stage_of": stage_of,
            "stage_title": stage_titles.get(module.num, ""),
            "elements": elements,
            "is_math": module.num.startswith("M"),
        }

        for nb in module.notebooks:
            href = "notebooks/%s/%s.html" % (module.slug, nb.stem)
            previous, following = collect.find_neighbours(order, href)
            cells, headings = notebooks.render_cells(nb.data, file_prefix)
            quiz_html = (
                quizzes.render_quiz(module, quiz_modules, nb.stem)
                if not nb.is_exercise
                else ""
            )
            _write(
                dist_dir / href,
                templating.render(
                    "notebook.html",
                    p=prefix,
                    page_title=_page_title(nb.title, config.SITE_TITLE),
                    description=nb.search_text[:160] or config.SITE_DESCRIPTION,
                    modules=modules,
                    module=module,
                    nb=nb,
                    nb_solution=module.solution_for(nb),
                    canonical=config.page_url(href),
                    cells=Markup(cells),
                    quiz=Markup(quiz_html),
                    headings=headings,
                    with_toc=True,
                    current_slug=module.slug,
                    current_nb=nb.stem,
                    previous=previous,
                    following=following,
                    **reader_context,
                ),
            )

        for solution in module.solutions:
            href = "solutions/%s/%s.html" % (module.slug, solution.stem)
            cells, headings = notebooks.render_cells(solution.data, file_prefix)
            _write(
                dist_dir / href,
                templating.render(
                    "solution.html",
                    p=prefix,
                    page_title=_page_title("参考答案：%s" % solution.title, config.SITE_TITLE),
                    description="练习参考答案与解析。",
                    modules=modules,
                    module=module,
                    solution=solution,
                    canonical=config.page_url(href),
                    cells=Markup(cells),
                    headings=headings,
                    with_toc=True,
                    current_slug=module.slug,
                    **reader_context,
                ),
            )


# ---------------------------------------------------------------------------
# Module pages
# ---------------------------------------------------------------------------


def write_module_pages(
    modules: List[Module],
    order: List[PageRef],
    dist_dir: Path,
    all_modules: Optional[List[Module]] = None,
) -> None:
    prefix = "../"
    stage_of, stage_titles = _stage_maps(all_modules if all_modules is not None else modules)
    elements = _all_elements()
    for module in modules:
        href = "modules/%s.html" % module.slug
        previous, following = collect.find_neighbours(order, href)
        readme_html = ""
        if module.readme_md:
            readme_html = rendering.render_markdown(
                module.readme_md, "%sfiles/%s/" % (prefix, module.slug)
            )
        _write(
            dist_dir / href,
            templating.render(
                "module.html",
                p=prefix,
                page_title=_page_title(
                    "模块 %s：%s" % (module.num, module.zh_title), config.SITE_TITLE
                ),
                description=module.summary or config.SITE_DESCRIPTION,
                modules=modules,
                module=module,
                readme=Markup(readme_html) if readme_html else "",
                canonical=config.page_url(href),
                current_slug=module.slug,
                previous=previous,
                following=following,
                stage_of=stage_of,
                stage_title=stage_titles.get(module.num, ""),
                elements=elements,
                is_math=module.num.startswith("M"),
            ),
        )


# ---------------------------------------------------------------------------
# Exercise hub page
# ---------------------------------------------------------------------------


def _progress_keys(modules: List[Module]) -> List[str]:
    """Every notebook page that counts towards the study-progress meter."""
    return [
        "notebooks/%s/%s.html" % (module.slug, nb.stem)
        for module in modules
        for nb in module.notebooks
    ]


def write_exercises_page(modules: List[Module], dist_dir: Path) -> None:
    """A single hub that collects every exercise notebook across all modules."""
    groups = []
    for module in modules:
        if not module.exercises and module.status == "todo":
            groups.append({"module": module, "rows": [], "planned": True})
            continue
        if not module.exercises:
            groups.append({"module": module, "rows": [], "planned": False})
            continue
        rows = []
        for nb in module.exercises:
            solution = module.solution_for(nb)
            rows.append(
                {
                    "nb": nb,
                    "href": "notebooks/%s/%s.html" % (module.slug, nb.stem),
                    "solution_href": (
                        "solutions/%s/%s.html" % (module.slug, solution.stem)
                        if solution
                        else ""
                    ),
                }
            )
        groups.append({"module": module, "rows": rows, "planned": False})

    total = sum(len(group["rows"]) for group in groups)
    stage_of, _ = _stage_maps(modules)
    _write(
        dist_dir / "exercises.html",
        templating.render(
            "exercises.html",
            p="",
            active="exercises",
            page_title=_page_title("全部习题与参考答案", config.SITE_TITLE),
            description="课程全部模块的习题 Notebook 与参考答案汇总，支持按模块查看完成进度。",
            modules=modules,
            groups=groups,
            total_exercises=total,
            progress_keys=",".join(
                row["href"] for group in groups for row in group["rows"]
            ),
            canonical=config.page_url("exercises.html"),
            stage_of=stage_of,
            elements=config.MODULE_ELEMENTS,
        ),
    )


# ---------------------------------------------------------------------------
# Home page
# ---------------------------------------------------------------------------


def _course_jsonld(modules: List[Module]) -> str:
    """Schema.org Course markup so search engines understand the syllabus."""
    payload: Dict[str, object] = {
        "@context": "https://schema.org",
        "@type": "Course",
        "name": config.SITE_TITLE,
        "description": config.SITE_DESCRIPTION,
        "inLanguage": "zh-CN",
        "teaches": [module.zh_title for module in modules],
        "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "online"},
    }
    if config.SITE_BASE_URL:
        payload["url"] = config.SITE_BASE_URL
    return json.dumps(payload, ensure_ascii=False)


def _colab_intro() -> Markup:
    if config.GITHUB_REPO:
        return Markup(
            "每份课件页面都有“在 Colab 中打开”按钮，点击即可在浏览器中直接运行，无需本地安装。"
        )
    return Markup(
        "下载任意模块的 <code>.ipynb</code> 课件并上传至 "
        '<a href="https://colab.research.google.com/" target="_blank" rel="noopener">'
        "Google Colab</a> 即可在浏览器中直接运行"
        "（课件内置了缺失依赖自动检测与数据上传引导）。"
    )


def _roadmap(modules: List[Module]) -> List[Dict[str, object]]:
    """Resolve ROADMAP_STAGES into real Module objects for the home page."""
    by_num = {module.num: module for module in modules}
    stages: List[Dict[str, object]] = []
    for index, stage in enumerate(config.ROADMAP_STAGES, start=1):
        members = [by_num[num] for num in stage["modules"] if num in by_num]
        if not members:
            continue
        stages.append(
            {
                "index": index,
                "icon": stage["icon"],
                "title": stage["title"],
                "desc": stage["desc"],
                "members": members,
                "done": all(m.status == "done" for m in members),
            }
        )
    return stages


def _stage_of(roadmap: List[Dict[str, object]]) -> Dict[str, int]:
    """Module number -> roadmap stage index: the stage colour (.pt-sN) everywhere."""
    return {m.num: stage["index"] for stage in roadmap for m in stage["members"]}


# The top-level "portal" pages: an overview home page plus one page per
# topic. (filename, active nav key, title, description)
PORTAL_PAGES = (
    ("index.html", "home", "材料人工智能实战课程", config.SITE_DESCRIPTION),
    ("syllabus.html", "syllabus", "课程大纲",
     "十一个课程模块的完整大纲：每个模块的互动 Notebook 课件、课后习题、数据集与学习进度。"),
    ("guide.html", "guide", "学习指南",
     "如何学习本课程：Notebook 互动标记、“先预测、再运行、后修改”的学习节奏，以及 Colab 与本地环境配置。"),
    ("guides.html", "guides", "交互式讲义",
     "按课程模块浏览可交互的 HTML 教学指南与速查图。"),
    ("slides.html", "slides", "讲课幻灯片",
     "全部模块的讲课幻灯片，浏览器中直接打开，方向键翻页。"),
)


def _portal_context(
    modules: List[Module], math_modules: Optional[List[Module]] = None
) -> Dict[str, object]:
    """Context shared by every portal page (each template uses what it needs)."""
    roadmap = _roadmap(modules)
    m_list = math_modules or []
    return {
        "p": "",
        "modules": modules,
        "part1": [m for m in modules if m.semester == "part1"],
        "part2": [m for m in modules if m.semester == "part2"],
        "total_notebooks": sum(len(m.notebooks) for m in modules),
        "total_lectures": sum(len(m.lectures) for m in modules),
        "total_exercises": sum(len(m.exercises) for m in modules),
        "total_slides": sum(len(m.slides) for m in modules),
        "all_progress_keys": ",".join(_progress_keys(modules)),
        "slide_modules": [m for m in modules if m.slides],
        "roadmap": roadmap,
        "stage_of": _stage_of(roadmap),
        "elements": config.MODULE_ELEMENTS,
        "first_href": "modules/%s.html" % modules[0].slug if modules else "syllabus.html",
        "colab_text": _colab_intro(),
        "course_jsonld": Markup(_course_jsonld(modules)),
        "math_modules": m_list,
        "math_done_count": sum(1 for m in m_list if m.status == "done"),
        "math_total_notebooks": sum(len(m.notebooks) for m in m_list),
        "math_total_exercises": sum(len(m.exercises) for m in m_list),
        "math_elements": config.MATH_MODULE_ELEMENTS,
        "math_stage_of": config.MATH_STAGE_OF,
    }


def write_portal_pages(
    modules: List[Module],
    dist_dir: Path,
    math_modules: Optional[List[Module]] = None,
    guides: Optional[List[dict]] = None,
    cheatsheets: Optional[List[dict]] = None,
) -> None:
    context = _portal_context(modules, math_modules)
    context["guides"] = guides or []
    context["cheatsheets"] = cheatsheets or []
    for filename, active, title, description in PORTAL_PAGES:
        page_title = (
            _page_title(config.SITE_TITLE, title)
            if active == "home"
            else _page_title(title, config.SITE_TITLE)
        )
        _write(
            dist_dir / filename,
            templating.render(
                filename,
                active=active,
                page_title=page_title,
                description=description,
                canonical=config.page_url(filename),
                **context,
            ),
        )


def write_guides_page(
    guides: List[dict], cheatsheets: List[dict], dist_dir: Path
) -> None:
    _write(
        dist_dir / "guides.html",
        templating.render(
            "guides.html",
            p="",
            active="guides",
            page_title=_page_title("交互式讲义与速查表", config.SITE_TITLE),
            description="按课程模块浏览交互式 HTML 讲义和可下载的 SVG 速查表。",
            guides=guides,
            cheatsheets=cheatsheets,
            canonical=config.page_url("guides.html"),
        ),
    )


def write_math_page(math_modules: List[Module], dist_dir: Path) -> None:
    """Render the Basic Math for AI prerequisite course hub (math.html)."""
    if not math_modules:
        return
    _write(
        dist_dir / "math.html",
        templating.render(
            "math.html",
            p="",
            active="math",
            page_title=_page_title("数学基础 · Basic Math for AI", config.SITE_TITLE),
            description=(
                "零基础人工智能数学先修课：初等函数与激活直觉、线性代数与 SVD、"
                "微积分与优化、概率统计与信息论，纯 NumPy 可视化实战。"
            ),
            canonical=config.page_url("math.html"),
            modules=math_modules,
            part1=[m for m in math_modules if m.semester == "part1"],
            part2=[m for m in math_modules if m.semester == "part2"],
            total_notebooks=sum(len(m.notebooks) for m in math_modules),
            total_lectures=sum(len(m.lectures) for m in math_modules),
            total_exercises=sum(len(m.exercises) for m in math_modules),
            done_count=sum(1 for m in math_modules if m.status == "done"),
            all_progress_keys=",".join(_progress_keys(math_modules)),
            stage_of=config.MATH_STAGE_OF,
            elements=config.MATH_MODULE_ELEMENTS,
        ),
    )


# ---------------------------------------------------------------------------
# Search index, sitemap, robots
# ---------------------------------------------------------------------------


def _search_entry(title: str, href: str, kind: str, module_num: str, text: str) -> dict:
    return {"title": title, "href": href, "kind": kind, "module": module_num, "text": text}


def write_search_index(modules: List[Module], dist_dir: Path) -> None:
    entries: List[dict] = []
    for module in modules:
        entries.append(
            _search_entry(
                "模块 %s：%s" % (module.num, module.zh_title),
                "modules/%s.html" % module.slug,
                "module",
                module.num,
                rendering.plain_text(
                    "%s %s %s" % (module.summary, module.en_title, module.readme_md), 900
                ),
            )
        )
        for nb in module.notebooks:
            entries.append(
                _search_entry(
                    nb.title,
                    "notebooks/%s/%s.html" % (module.slug, nb.stem),
                    nb.kind if nb.is_exercise else "notebook",
                    module.num,
                    "%s %s" % (nb.filename, nb.search_text),
                )
            )
        for sol in module.solutions:
            entries.append(
                _search_entry(
                    "参考答案：%s" % sol.title,
                    "solutions/%s/%s.html" % (module.slug, sol.stem),
                    "solution",
                    module.num,
                    "%s %s" % (sol.filename, sol.search_text),
                )
            )

    # Emitted as JavaScript rather than JSON: fetch() of a local .json file is
    # blocked by CORS under file://, and the site must work when opened offline.
    payload = json.dumps(entries, ensure_ascii=False, separators=(",", ":"))
    _write(
        dist_dir / "assets" / "search-index.js",
        "window.AI4M_SEARCH_INDEX = %s;\n" % payload,
    )


def write_sitemap(
    modules: List[Module],
    dist_dir: Path,
    math_modules: Optional[List[Module]] = None,
) -> None:
    if not config.SITE_BASE_URL:
        _write(dist_dir / "robots.txt", "User-agent: *\nAllow: /\n")
        return
    base = config.SITE_BASE_URL.rstrip("/")
    m_list = math_modules or []
    hrefs = [page[0] for page in PORTAL_PAGES] + ["exercises.html"]
    if m_list:
        hrefs.append("math.html")
    all_mods = modules + m_list
    hrefs += [ref.href for ref in collect.reading_order(all_mods)]
    hrefs += [
        "solutions/%s/%s.html" % (module.slug, sol.stem)
        for module in all_mods
        for sol in module.solutions
    ]
    urls = "".join("  <url><loc>%s/%s</loc></url>\n" % (base, href) for href in hrefs)
    _write(
        dist_dir / "sitemap.xml",
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % urls,
    )
    _write(dist_dir / "robots.txt", "User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n" % base)


def write_site(
    modules: List[Module],
    dist_dir: Path,
    math_modules: Optional[List[Module]] = None,
) -> None:
    m_list = math_modules or []
    guides = collect.collect_guides(dist_dir)
    cheatsheets = collect.collect_cheatsheets(dist_dir)
    _write(dist_dir / "assets" / "pygments.css", rendering.pygments_css())
    order = collect.reading_order(modules)
    write_portal_pages(modules, dist_dir, m_list, guides, cheatsheets)
    write_guides_page(guides, cheatsheets, dist_dir)
    write_module_pages(modules, order, dist_dir, all_modules=modules)
    write_exercises_page(modules, dist_dir)
    write_notebook_pages(modules, order, dist_dir, all_modules=modules)

    if m_list:
        math_order = collect.reading_order(m_list)
        write_math_page(m_list, dist_dir)
        write_module_pages(m_list, math_order, dist_dir, all_modules=modules)
        write_notebook_pages(m_list, math_order, dist_dir, all_modules=modules)

    write_search_index(modules + m_list, dist_dir)
    write_sitemap(modules, dist_dir, m_list)
