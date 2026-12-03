/* ==========================================================================
   AI for Materials Science — Course Portal Client Helpers

   Markdown and syntax highlighting are rendered at build time, so this file
   only handles: KaTeX math, copy buttons, site search, table-of-contents
   scroll-spy, the solution gate, study-progress tracking and the module
   filter.
   Works over HTTP(S) and over the local file:// protocol.
   ========================================================================== */

(function () {
  "use strict";

  var SOLUTION_STORAGE_KEY = "ai4m-solution-revealed";
  var PROGRESS_STORAGE_KEY = "ai4m-progress";
  var QUIZ_STORAGE_KEY = "ai4m-quiz-state";
  var THEME_STORAGE_KEY = "ai4m-theme";

  /* ------------------------------------------------------- screen readers */

  var liveRegion = null;

  function announce(message) {
    if (!liveRegion) {
      liveRegion = document.createElement("div");
      liveRegion.className = "visually-hidden";
      liveRegion.setAttribute("role", "status");
      liveRegion.setAttribute("aria-live", "polite");
      document.body.appendChild(liveRegion);
    }
    liveRegion.textContent = message;
  }

  /* ----------------------------------------------------------- dark theme */

  function initThemeToggle() {
    var button = document.getElementById("theme-toggle");
    if (!button) return;

    function current() {
      return document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";
    }

    function apply(theme) {
      document.documentElement.setAttribute("data-theme", theme);
      button.setAttribute("aria-pressed", theme === "dark" ? "true" : "false");
    }

    apply(current());

    button.addEventListener("click", function () {
      var next = current() === "dark" ? "light" : "dark";
      apply(next);
      try { localStorage.setItem(THEME_STORAGE_KEY, next); } catch (e) { /* ignore */ }
      announce(next === "dark" ? "已切换到深色主题" : "已切换到浅色主题");
    });

    if (window.matchMedia) {
      var media = window.matchMedia("(prefers-color-scheme: dark)");
      var onChange = function (event) {
        var stored = null;
        try { stored = localStorage.getItem(THEME_STORAGE_KEY); } catch (e) { /* ignore */ }
        if (!stored) apply(event.matches ? "dark" : "light");
      };
      if (media.addEventListener) media.addEventListener("change", onChange);
      else if (media.addListener) media.addListener(onChange);
    }
  }

  /* ---------------------------------------------------------------- math */

  function renderMath() {
    if (typeof katex === "undefined") return;
    document.querySelectorAll(".math-inline, .math-block").forEach(function (el) {
      var tex = el.getAttribute("data-tex");
      if (!tex) return;
      try {
        katex.render(tex, el, {
          displayMode: el.classList.contains("math-block"),
          throwOnError: false,
          strict: false,
        });
      } catch (e) {
        /* Leave the raw TeX in place when it cannot be parsed. */
      }
    });
  }

  /* ------------------------------------------------------------ copy code */

  function getCellCode(cell) {
    var editor = cell && cell.querySelector(".nb-code-editor");
    if (editor) return editor.value;
    var codeEl = cell && cell.querySelector(".highlight pre, .codehilite pre, pre");
    return codeEl ? codeEl.innerText : "";
  }

  function initCopyButtons() {
    document.querySelectorAll(".nb-copy-btn").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var cell = btn.closest(".nb-cell-code");
        var text = getCellCode(cell);
        if (!text || !navigator.clipboard || !navigator.clipboard.writeText) return;
        navigator.clipboard.writeText(text).then(function () {
          var old = btn.textContent;
          btn.textContent = "已复制";
          announce("代码已复制到剪贴板");
          setTimeout(function () { btn.textContent = old; }, 1500);
        });
      });
    });
  }

  /* ---------------------------------------------------- pyodide runner */

  var PYODIDE_CDN = "https://cdn.jsdelivr.net/pyodide/v0.26.4/full/";
  var pyodidePromise = null;
  var UNSUPPORTED_IMPORTS = /\b(?:import|from)\s+(rdkit|torch|torch_geometric|chemprop|mace|pymatgen|ase|autogluon|dgl|deepchem)\b/;

  function loadScriptOnce(src) {
    return new Promise(function (resolve, reject) {
      if (typeof window.loadPyodide === "function") {
        resolve();
        return;
      }
      var s = document.createElement("script");
      s.src = src;
      s.async = true;
      s.onload = resolve;
      s.onerror = function () { reject(new Error("无法加载 Pyodide 运行时，请检查网络连接")); };
      document.head.appendChild(s);
    });
  }

  function getAssetsBaseUrl() {
    var scripts = document.getElementsByTagName("script");
    for (var i = scripts.length - 1; i >= 0; i--) {
      var src = scripts[i].getAttribute("src") || "";
      if (src.indexOf("app.js") !== -1) {
        try {
          var abs = new URL(src, window.location.href).href;
          return abs.slice(0, abs.lastIndexOf("/") + 1);
        } catch (e) { /* fallback below */ }
      }
    }
    return "assets/";
  }

  function mountAi4mStyle(pyodide) {
    var base = getAssetsBaseUrl() + "py/";
    var files = ["ai4m_style.py", "ai4m.mplstyle", "math4ai_style.py", "math4ai.mplstyle"];
    try { pyodide.FS.mkdirTree("/home/pyodide"); } catch (e) { /* exists */ }
    return Promise.all(files.map(function (name) {
      return fetch(base + name)
        .then(function (res) { return res.ok ? res.arrayBuffer() : null; })
        .then(function (buf) {
          if (!buf) return;
          var data = new Uint8Array(buf);
          pyodide.FS.writeFile("/home/pyodide/" + name, data);
          try { pyodide.FS.writeFile("/home/" + name, data); } catch (e) { /* ignore */ }
        })
        .catch(function () { /* skip if unavailable */ });
    }));
  }

  function mountModuleDatasets(pyodide) {
    var el = document.getElementById("pyodide-datasets");
    if (!el) return Promise.resolve();
    var list = [];
    try { list = JSON.parse(el.textContent || "[]"); } catch (e) { list = []; }
    if (!list.length) return Promise.resolve();

    try { pyodide.FS.mkdirTree("/home/pyodide/data"); } catch (e) { /* exists */ }
    return Promise.all(list.map(function (ds) {
      return fetch(ds.url)
        .then(function (res) {
          if (!res.ok) return null;
          return res.arrayBuffer();
        })
        .then(function (buf) {
          if (!buf) return;
          pyodide.FS.writeFile("/home/pyodide/data/" + ds.name, new Uint8Array(buf));
        })
        .catch(function () { /* skip unavailable dataset */ });
    }));
  }

  function ensurePyodide(onStatus) {
    if (pyodidePromise) return pyodidePromise;
    pyodidePromise = (async function () {
      if (onStatus) onStatus("正在加载 Python 运行环境（首次约需 5–10 秒）...");
      await loadScriptOnce(PYODIDE_CDN + "pyodide.js");
      var pyodide = await window.loadPyodide({ indexURL: PYODIDE_CDN });
      if (onStatus) onStatus("正在挂载课程样式与本模块数据集...");
      await Promise.all([mountAi4mStyle(pyodide), mountModuleDatasets(pyodide)]);
      await pyodide.runPythonAsync(
        "import os, sys, io, base64, traceback, ast, warnings\n" +
        "os.chdir('/home/pyodide')\n" +
        "if '/home/pyodide' not in sys.path: sys.path.insert(0, '/home/pyodide')\n" +
        "os.environ['MPLBACKEND'] = 'Agg'\n" +
        "warnings.simplefilter('ignore', DeprecationWarning)\n" +
        "warnings.simplefilter('ignore', FutureWarning)\n" +
        "def _ai4m_exec(code):\n" +
        "    warnings.simplefilter('ignore', DeprecationWarning)\n" +
        "    warnings.simplefilter('ignore', FutureWarning)\n" +
        "    out_buf = io.StringIO()\n" +
        "    err_buf = io.StringIO()\n" +
        "    old_out, old_err = sys.stdout, sys.stderr\n" +
        "    sys.stdout, sys.stderr = out_buf, err_buf\n" +
        "    images = []\n" +
        "    err_text = ''\n" +
        "    result_repr = ''\n" +
        "    result_html = ''\n" +
        "    try:\n" +
        "        tree = ast.parse(code, '<cell>', 'exec')\n" +
        "        last_expr = None\n" +
        "        if tree.body and isinstance(tree.body[-1], ast.Expr) and not code.rstrip().endswith(';'):\n" +
        "            last_expr = ast.Expression(tree.body.pop().value)\n" +
        "            ast.fix_missing_locations(last_expr)\n" +
        "        if tree.body:\n" +
        "            exec(compile(tree, '<cell>', 'exec'), globals())\n" +
        "        if last_expr is not None:\n" +
        "            val = eval(compile(last_expr, '<cell>', 'eval'), globals())\n" +
        "            if val is not None:\n" +
        "                if hasattr(val, '_repr_html_'):\n" +
        "                    try:\n" +
        "                        result_html = val._repr_html_() or ''\n" +
        "                    except Exception:\n" +
        "                        result_repr = repr(val)\n" +
        "                if not result_html:\n" +
        "                    result_repr = repr(val)\n" +
        "        if 'matplotlib.pyplot' in sys.modules:\n" +
        "            import matplotlib.pyplot as plt\n" +
        "            for num in plt.get_fignums():\n" +
        "                fig = plt.figure(num)\n" +
        "                buf = io.BytesIO()\n" +
        "                fig.savefig(buf, format='png', bbox_inches='tight', dpi=130)\n" +
        "                images.append(base64.b64encode(buf.getvalue()).decode('ascii'))\n" +
        "            plt.close('all')\n" +
        "    except Exception:\n" +
        "        err_text = traceback.format_exc()\n" +
        "    finally:\n" +
        "        sys.stdout, sys.stderr = old_out, old_err\n" +
        "    return {'stdout': out_buf.getvalue(), 'stderr': err_buf.getvalue(), 'result': result_repr, 'html': result_html, 'images': images, 'error': err_text}\n"
      );
      return pyodide;
    })().catch(function (err) {
      pyodidePromise = null;
      throw err;
    });
    return pyodidePromise;
  }

  function getOrCreateLiveOutput(cell) {
    var box = cell.querySelector(".nb-live-output");
    if (box) return box;
    box = document.createElement("div");
    box.className = "nb-live-output";
    box.innerHTML =
      '<div class="nb-live-header">' +
      '<span>浏览器实时运行结果</span>' +
      '<button type="button" class="nb-live-clear">清空</button>' +
      '</div>' +
      '<div class="nb-live-body"></div>';
    box.querySelector(".nb-live-clear").addEventListener("click", function () {
      box.remove();
    });
    cell.appendChild(box);
    return box;
  }

  function renderLiveResult(box, res) {
    var body = box.querySelector(".nb-live-body");
    body.innerHTML = "";

    var hasOutput = false;
    if (res.stdout) {
      hasOutput = true;
      var preOut = document.createElement("pre");
      preOut.className = "nb-live-stdout";
      preOut.textContent = res.stdout;
      body.appendChild(preOut);
    }
    if (res.stderr) {
      hasOutput = true;
      var preErr = document.createElement("pre");
      preErr.className = "nb-live-stderr";
      preErr.textContent = res.stderr;
      body.appendChild(preErr);
    }
    if (res.html) {
      hasOutput = true;
      var htmlDiv = document.createElement("div");
      htmlDiv.className = "nb-output-html";
      htmlDiv.innerHTML = res.html;
      body.appendChild(htmlDiv);
    } else if (res.result) {
      hasOutput = true;
      var preRes = document.createElement("pre");
      preRes.className = "nb-live-stdout";
      preRes.textContent = res.result;
      body.appendChild(preRes);
    }
    if (res.images && res.images.length) {
      hasOutput = true;
      res.images.forEach(function (b64) {
        var img = document.createElement("img");
        img.className = "nb-live-img";
        img.alt = "运行生成的图表";
        img.src = "data:image/png;base64," + b64;
        body.appendChild(img);
      });
    }
    if (res.error) {
      hasOutput = true;
      var preTb = document.createElement("pre");
      preTb.className = "nb-live-error";
      preTb.textContent = res.error;
      body.appendChild(preTb);
    }
    if (!hasOutput) {
      var empty = document.createElement("div");
      empty.className = "nb-live-status";
      empty.textContent = "✓ 执行完成（无文本或图像输出）";
      body.appendChild(empty);
    }
  }

  function runCodeCell(cell, runBtn) {
    var code = getCellCode(cell);
    var box = getOrCreateLiveOutput(cell);
    var body = box.querySelector(".nb-live-body");
    var setStatus = function (msg, isWarn) {
      body.innerHTML = "";
      var div = document.createElement("div");
      div.className = isWarn ? "nb-live-warn" : "nb-live-status";
      div.textContent = msg;
      body.appendChild(div);
    };

    var unsupported = code.match(UNSUPPORTED_IMPORTS);
    if (unsupported) {
      setStatus(
        "⚠️ 此代码块使用了浏览器端 Pyodide 暂不支持的库（" + unsupported[1] + "），请点击页面顶部的「▶ 在 Colab 中打开」运行完整环境。",
        true
      );
      return;
    }

    runBtn.disabled = true;
    var oldLabel = runBtn.textContent;
    runBtn.textContent = "⏳ 运行中";

    ensurePyodide(setStatus)
      .then(async function (pyodide) {
        setStatus("正在检查并加载所需科学计算库...");
        await pyodide.loadPackagesFromImports(code);
        setStatus("正在执行代码...");
        pyodide.globals.set("_ai4m_code", code);
        var pyRes = await pyodide.runPythonAsync("_ai4m_exec(_ai4m_code)");
        var jsRes = pyRes.toJs({ dict_converter: Object.fromEntries });
        if (pyRes.destroy) pyRes.destroy();
        renderLiveResult(box, jsRes);
      })
      .catch(function (err) {
        setStatus("运行出错：" + (err && err.message ? err.message : String(err)), true);
      })
      .finally(function () {
        runBtn.disabled = false;
        runBtn.textContent = oldLabel;
      });
  }

  function toggleCellEditor(cell, editBtn) {
    var hl = cell.querySelector(".highlight, .codehilite") || cell.querySelector("pre");
    var existing = cell.querySelector(".nb-code-editor");
    if (existing) {
      if (hl) hl.hidden = false;
      existing.hidden = !existing.hidden;
      if (hl) hl.hidden = !existing.hidden;
      editBtn.textContent = existing.hidden ? "✎ 编辑" : "预览高亮";
      if (!existing.hidden) existing.focus();
      return;
    }
    if (!hl) return;
    var pre = hl.tagName === "PRE" ? hl : hl.querySelector("pre");
    var raw = pre ? pre.innerText : "";
    var ta = document.createElement("textarea");
    ta.className = "nb-code-editor";
    ta.spellcheck = false;
    ta.value = raw;
    var lines = raw.split("\n").length;
    ta.rows = Math.min(Math.max(lines + 1, 3), 24);

    ta.addEventListener("keydown", function (e) {
      if (e.key === "Tab") {
        e.preventDefault();
        var start = ta.selectionStart;
        var end = ta.selectionEnd;
        ta.value = ta.value.substring(0, start) + "    " + ta.value.substring(end);
        ta.selectionStart = ta.selectionEnd = start + 4;
      } else if (e.key === "Enter" && (e.shiftKey || e.ctrlKey || e.metaKey)) {
        e.preventDefault();
        var rBtn = cell.querySelector(".nb-run-btn");
        if (rBtn && !rBtn.disabled) runCodeCell(cell, rBtn);
      }
    });

    hl.hidden = true;
    hl.insertAdjacentElement("afterend", ta);
    editBtn.textContent = "预览高亮";
    ta.focus();
  }

  function initCodeRunner() {
    document.querySelectorAll(".nb-cell-code").forEach(function (cell) {
      var runBtn = cell.querySelector(".nb-run-btn");
      var editBtn = cell.querySelector(".nb-edit-btn");
      if (runBtn) {
        runBtn.addEventListener("click", function () {
          runCodeCell(cell, runBtn);
        });
      }
      if (editBtn) {
        editBtn.addEventListener("click", function () {
          toggleCellEditor(cell, editBtn);
        });
      }
    });
  }

  /* ------------------------------------------------------- module filter */

  function initModuleFilter() {
    var input = document.getElementById("module-search");
    if (!input) return;
    var cards = document.querySelectorAll(".module-card");
    input.addEventListener("input", function () {
      var q = input.value.trim().toLowerCase();
      cards.forEach(function (card) {
        var text = card.textContent.toLowerCase();
        card.style.display = !q || text.indexOf(q) !== -1 ? "" : "none";
      });
    });
  }

  /* ---------------------------------------------------------- site search */

  var KIND_LABEL = { module: "模块", notebook: "课件", exercise: "习题", solution: "答案" };

  function scoreEntry(entry, query) {
    var title = entry.title.toLowerCase();
    var text = (entry.text || "").toLowerCase();
    if (title.indexOf(query) !== -1) return 100 - title.indexOf(query);
    var hit = text.indexOf(query);
    if (hit !== -1) return 50 - Math.min(hit / 50, 40);
    return 0;
  }

  function excerptAround(text, query) {
    var lower = text.toLowerCase();
    var hit = lower.indexOf(query);
    if (hit === -1) return text.slice(0, 90);
    var start = Math.max(0, hit - 30);
    return (start > 0 ? "…" : "") + text.slice(start, start + 100) + "…";
  }

  function escapeHtml(value) {
    var div = document.createElement("div");
    div.textContent = value == null ? "" : String(value);
    return div.innerHTML;
  }

  function initSiteSearch() {
    var input = document.getElementById("site-search");
    var panel = document.getElementById("site-search-results");
    var index = window.AI4M_SEARCH_INDEX;
    if (!input || !panel) return;
    if (!index || !index.length) {
      var wrapper = input.closest(".global-search");
      if (wrapper) wrapper.hidden = true;
      return;
    }
    var base = window.AI4M_BASE || "";

    function close() {
      panel.hidden = true;
      panel.innerHTML = "";
    }

    function run() {
      var query = input.value.trim().toLowerCase();
      if (query.length < 1) return close();

      var hits = index
        .map(function (entry) { return { entry: entry, score: scoreEntry(entry, query) }; })
        .filter(function (item) { return item.score > 0; })
        .sort(function (a, b) { return b.score - a.score; })
        .slice(0, 12);

      if (!hits.length) {
        panel.innerHTML = '<div class="search-empty">没有找到匹配内容</div>';
        panel.hidden = false;
        return;
      }

      panel.innerHTML = hits
        .map(function (item) {
          var entry = item.entry;
          return (
            '<a class="search-hit" role="option" href="' + base + escapeHtml(entry.href) + '">' +
            '<span class="search-hit-kind search-kind-' + escapeHtml(entry.kind) + '">' +
            escapeHtml(KIND_LABEL[entry.kind] || entry.kind) + " " + escapeHtml(entry.module) +
            "</span>" +
            '<span class="search-hit-title">' + escapeHtml(entry.title) + "</span>" +
            '<span class="search-hit-text">' +
            escapeHtml(excerptAround(entry.text || "", query)) + "</span>" +
            "</a>"
          );
        })
        .join("");
      panel.hidden = false;
    }

    input.addEventListener("input", run);
    input.addEventListener("focus", run);
    input.addEventListener("keydown", function (event) {
      if (event.key === "Escape") { input.blur(); close(); }
      if (event.key === "Enter") {
        var first = panel.querySelector(".search-hit");
        if (first) window.location.href = first.getAttribute("href");
      }
    });
    document.addEventListener("click", function (event) {
      if (!event.target.closest(".global-search")) close();
    });
    document.addEventListener("keydown", function (event) {
      if (event.key !== "/" || event.ctrlKey || event.metaKey || event.altKey) return;
      var el = event.target || document.activeElement;
      var tag = el && el.tagName;
      if (el === input || tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || (el && el.isContentEditable)) {
        return;
      }
      event.preventDefault();
      input.focus();
    });
  }

  /* ------------------------------------------------------ study progress */

  /* Completed notebooks are stored as a map of page href -> 1 in
     localStorage. Every surface (module table, home cards, sidebar, the
     buttons on a notebook page) reads the same map, so a tick made anywhere
     shows up everywhere on the next render. */

  function readProgress() {
    try {
      var raw = localStorage.getItem(PROGRESS_STORAGE_KEY);
      var parsed = raw ? JSON.parse(raw) : null;
      return parsed && typeof parsed === "object" ? parsed : {};
    } catch (e) {
      return {};
    }
  }

  function writeProgress(state) {
    try {
      localStorage.setItem(PROGRESS_STORAGE_KEY, JSON.stringify(state));
    } catch (e) { /* private mode or full quota: progress is best-effort */ }
  }

  function splitKeys(value) {
    return (value || "")
      .split(",")
      .map(function (key) { return key.trim(); })
      .filter(function (key) { return key.length > 0; });
  }

  function paintProgress() {
    var state = readProgress();

    document.querySelectorAll(".progress-check").forEach(function (box) {
      box.checked = state[box.getAttribute("data-progress-key")] === 1;
    });

    document.querySelectorAll("[data-progress-toggle]").forEach(function (btn) {
      var done = state[btn.getAttribute("data-progress-key")] === 1;
      btn.setAttribute("aria-pressed", done ? "true" : "false");
      btn.classList.toggle("btn-progress-done", done);
      btn.textContent = done ? "☑ 已学完（点击取消）" : "☐ 标记为已学完";
    });

    document.querySelectorAll("[data-progress-mark]").forEach(function (link) {
      link.classList.toggle(
        "progress-marked",
        state[link.getAttribute("data-progress-mark")] === 1
      );
    });

    document.querySelectorAll("[data-progress-keys]").forEach(function (panel) {
      var keys = splitKeys(panel.getAttribute("data-progress-keys"));
      var done = keys.filter(function (key) { return state[key] === 1; }).length;
      var pct = keys.length ? Math.round((done / keys.length) * 100) : 0;
      var fill = panel.querySelector("[data-progress-fill]");
      var count = panel.querySelector("[data-progress-count]");
      if (fill) fill.style.width = pct + "%";
      if (count) count.textContent = done + " / " + keys.length;
      panel.classList.toggle("progress-complete", keys.length > 0 && done === keys.length);
    });
  }

  var currentUser = null;
  var canUseApi = window.location.protocol !== "file:";

  function apiFetch(path, options) {
    var opts = options || {};
    opts.credentials = "same-origin";
    if (opts.body && !opts.headers) {
      opts.headers = { "Content-Type": "application/json" };
    }
    return fetch(path, opts).then(function (res) {
      return res.json().catch(function () { return {}; }).then(function (data) {
        if (!res.ok) throw new Error(data.error || "请求失败");
        return data;
      });
    });
  }

  function syncCloudProgress(mergeLocal) {
    if (!canUseApi || !currentUser) return Promise.resolve();
    var local = readProgress();
    var localKeys = Object.keys(local).filter(function (k) { return local[k] === 1; });
    var req = (mergeLocal && localKeys.length > 0)
      ? apiFetch("/api/progress", { method: "PUT", body: JSON.stringify({ keys: localKeys }) })
      : apiFetch("/api/progress", { method: "GET" });
    return req.then(function (data) {
      if (data && data.progress) {
        writeProgress(data.progress);
        paintProgress();
      }
    }).catch(function () { /* keep local progress on network error */ });
  }

  function setDone(key, done) {
    if (!key) return;
    var state = readProgress();
    if (done) state[key] = 1;
    else delete state[key];
    writeProgress(state);
    paintProgress();
    if (canUseApi && currentUser) {
      apiFetch("/api/progress", {
        method: "PUT",
        body: JSON.stringify({ item_key: key, done: !!done })
      }).catch(function () { /* best-effort cloud sync */ });
    }
  }

  function initProgress() {
    document.querySelectorAll(".progress-check").forEach(function (box) {
      box.addEventListener("change", function () {
        setDone(box.getAttribute("data-progress-key"), box.checked);
        announce(box.checked ? "已标记为学完" : "已取消标记");
      });
    });

    document.querySelectorAll("[data-progress-toggle]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var key = btn.getAttribute("data-progress-key");
        var done = readProgress()[key] !== 1;
        setDone(key, done);
        announce(done ? "已标记为学完" : "已取消标记");
      });
    });

    var reset = document.getElementById("progress-reset");
    if (reset) {
      reset.addEventListener("click", function () {
        if (!window.confirm("确定清空记录的全部学习进度吗？此操作不可撤销。")) return;
        try {
          localStorage.removeItem(PROGRESS_STORAGE_KEY);
          localStorage.removeItem(QUIZ_STORAGE_KEY);
        } catch (e) { /* ignore */ }
        paintProgress();
        if (canUseApi && currentUser) {
          apiFetch("/api/progress", {
            method: "PUT",
            body: JSON.stringify({ reset: true })
          }).catch(function () { /* ignore */ });
        }
        announce("学习进度已重置");
      });
    }

    paintProgress();

    /* Keep tabs in sync: ticking a notebook in one tab updates the others. */
    window.addEventListener("storage", function (event) {
      if (!event.key || event.key === PROGRESS_STORAGE_KEY) paintProgress();
    });
  }

    /* ------------------------------------------------------ lesson quizzes */

    function readQuizState() {
      try {
        var raw = localStorage.getItem(QUIZ_STORAGE_KEY);
        var parsed = raw ? JSON.parse(raw) : null;
        return parsed && typeof parsed === "object" ? parsed : {};
      } catch (e) {
        return {};
      }
    }

    function writeQuizState(state) {
      try {
        localStorage.setItem(QUIZ_STORAGE_KEY, JSON.stringify(state));
      } catch (e) { /* quiz feedback remains usable when storage is unavailable */ }
    }

    function initQuizzes() {
      document.querySelectorAll(".quiz-section[data-quiz-key]").forEach(function (quiz) {
        var key = quiz.getAttribute("data-quiz-key");
        var questions = Array.prototype.slice.call(quiz.querySelectorAll("[data-quiz-question]"));
        if (!key || !questions.length) return;

        var state = readQuizState();
        var saved = state[key] && typeof state[key] === "object" ? state[key] : {};
        var answered = 0;

        questions.forEach(function (question, questionIndex) {
          var options = Array.prototype.slice.call(question.querySelectorAll("[data-quiz-option]"));
          var explanation = question.querySelector("[data-quiz-explanation]");
          var previous = saved[String(questionIndex)];

          function choose(optionIndex, persist) {
            var selected = options[optionIndex];
            if (!selected) return;
            options.forEach(function (option, index) {
              option.disabled = true;
              option.classList.toggle("is-selected", index === optionIndex);
              option.classList.toggle("is-correct", option.getAttribute("data-correct") === "true");
            });
            if (explanation) explanation.hidden = false;
            question.setAttribute("data-answered", "true");
            answered += 1;
            if (persist) {
              var nextState = readQuizState();
              if (!nextState[key] || typeof nextState[key] !== "object") nextState[key] = {};
              nextState[key][String(questionIndex)] = {
                selected: optionIndex,
                correct: selected.getAttribute("data-correct") === "true",
              };
              writeQuizState(nextState);
            }
          }

          if (previous && Number.isInteger(previous.selected)) {
            choose(previous.selected, false);
          } else {
            options.forEach(function (option, optionIndex) {
              option.addEventListener("click", function () {
                if (question.getAttribute("data-answered") === "true") return;
                choose(optionIndex, true);
                if (answered === questions.length) {
                  var complete = quiz.querySelector("[data-quiz-complete]");
                  if (complete) complete.hidden = false;
                  setDone(key, true);
                }
              });
            });
          }
        });

        if (answered === questions.length) {
          var complete = quiz.querySelector("[data-quiz-complete]");
          if (complete) complete.hidden = false;
        }
      });
    }

  /* ------------------------------------------------------------------ toc */

  function initToc() {
    var links = document.querySelectorAll(".toc-list a");
    if (!links.length || !("IntersectionObserver" in window)) return;

    var byId = {};
    links.forEach(function (link) {
      var id = decodeURIComponent(link.getAttribute("href").slice(1));
      byId[id] = link;
    });

    var observer = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          links.forEach(function (link) { link.classList.remove("toc-active"); });
          var link = byId[entry.target.id];
          if (link) link.classList.add("toc-active");
        });
      },
      { rootMargin: "-80px 0px -70% 0px", threshold: 0 }
    );

    Object.keys(byId).forEach(function (id) {
      var target = document.getElementById(id);
      if (target) observer.observe(target);
    });
  }

  /* -------------------------------------------------------- solution gate */

  function initSolutionGate() {
    var gate = document.getElementById("solution-gate");
    var body = document.getElementById("solution-body");
    var button = document.getElementById("solution-reveal");
    if (!gate || !body || !button) return;

    function reveal() {
      gate.hidden = true;
      body.hidden = false;
      renderMath();
    }

    try {
      if (sessionStorage.getItem(SOLUTION_STORAGE_KEY) === "1") {
        reveal();
        return;
      }
    } catch (e) { /* private mode: fall through to the gate */ }

    button.addEventListener("click", function () {
      try { sessionStorage.setItem(SOLUTION_STORAGE_KEY, "1"); } catch (e) { /* ignore */ }
      reveal();
    });
  }

  /* ------------------------------------------------------- mobile sidebar */

  function initResponsiveDisclosures() {
    if (window.matchMedia && window.matchMedia("(max-width: 900px)").matches) {
      document.querySelectorAll(".sidebar-disclosure, .toc-disclosure").forEach(function (el) {
        el.removeAttribute("open");
      });
    }
  }

  /* ---------------------------------------------------------- auth & sync */

  function initAuth() {
    var btn = document.getElementById("auth-btn");
    var modal = document.getElementById("auth-modal");
    if (!btn || !modal) return;
    if (!canUseApi) {
      btn.hidden = true;
      return;
    }

    var form = document.getElementById("auth-form");
    var accountPanel = document.getElementById("auth-account-panel");
    var tabsWrap = modal.querySelector(".auth-tabs");
    var title = document.getElementById("auth-modal-title");
    var desc = modal.querySelector(".auth-modal-desc");
    var nameWrap = document.getElementById("auth-name-wrap");
    var nameInput = document.getElementById("auth-name");
    var emailInput = document.getElementById("auth-email");
    var passInput = document.getElementById("auth-password");
    var submitBtn = document.getElementById("auth-submit");
    var errBox = document.getElementById("auth-error");
    var userNameEl = document.getElementById("auth-user-name");
    var userEmailEl = document.getElementById("auth-user-email");
    var logoutBtn = document.getElementById("auth-logout");
    var mode = "login";

    function renderAuthButton() {
      if (currentUser) {
        btn.textContent = currentUser.name;
        btn.classList.add("is-authed");
        btn.title = "已登录：" + currentUser.email + "（点击管理账号）";
      } else {
        btn.textContent = "登录 / 注册";
        btn.classList.remove("is-authed");
        btn.title = "登录或注册账号以云端保存学习进度";
      }
    }

    function setMode(nextMode) {
      mode = nextMode;
      errBox.hidden = true;
      modal.querySelectorAll(".auth-tab").forEach(function (tab) {
        var active = tab.getAttribute("data-auth-tab") === mode;
        tab.classList.toggle("active", active);
        tab.setAttribute("aria-selected", active ? "true" : "false");
      });
      if (mode === "register") {
        title.textContent = "注册课程学习账号";
        submitBtn.textContent = "注册并同步进度";
        nameWrap.hidden = false;
        passInput.setAttribute("autocomplete", "new-password");
      } else {
        title.textContent = "登录以云端保存进度";
        submitBtn.textContent = "登录";
        nameWrap.hidden = true;
        passInput.setAttribute("autocomplete", "current-password");
      }
    }

    function openModal() {
      errBox.hidden = true;
      if (currentUser) {
        tabsWrap.hidden = true;
        form.hidden = true;
        desc.hidden = true;
        accountPanel.hidden = false;
        title.textContent = "学习账号";
        userNameEl.textContent = currentUser.name;
        userEmailEl.textContent = currentUser.email;
      } else {
        tabsWrap.hidden = false;
        form.hidden = false;
        desc.hidden = false;
        accountPanel.hidden = true;
        setMode(mode);
      }
      modal.hidden = false;
      if (!currentUser) emailInput.focus();
    }

    function closeModal() {
      modal.hidden = true;
    }

    btn.addEventListener("click", openModal);
    modal.querySelectorAll("[data-auth-close]").forEach(function (el) {
      el.addEventListener("click", closeModal);
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && !modal.hidden) closeModal();
    });

    modal.querySelectorAll(".auth-tab").forEach(function (tab) {
      tab.addEventListener("click", function () {
        setMode(tab.getAttribute("data-auth-tab"));
      });
    });

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      errBox.hidden = true;
      submitBtn.disabled = true;
      var endpoint = mode === "register" ? "/api/register" : "/api/login";
      var payload = {
        email: emailInput.value.trim(),
        password: passInput.value
      };
      if (mode === "register") payload.name = nameInput.value.trim();

      apiFetch(endpoint, { method: "POST", body: JSON.stringify(payload) })
        .then(function (data) {
          currentUser = data.user;
          renderAuthButton();
          closeModal();
          passInput.value = "";
          return syncCloudProgress(true);
        })
        .then(function () {
          announce("已登录并同步学习进度");
        })
        .catch(function (err) {
          errBox.textContent = err.message || "操作失败，请重试";
          errBox.hidden = false;
        })
        .finally(function () {
          submitBtn.disabled = false;
        });
    });

    logoutBtn.addEventListener("click", function () {
      apiFetch("/api/logout", { method: "POST" })
        .finally(function () {
          currentUser = null;
          renderAuthButton();
          closeModal();
          announce("已退出登录");
        });
    });

    apiFetch("/api/me", { method: "GET" })
      .then(function (data) {
        if (data && data.user) {
          currentUser = data.user;
          renderAuthButton();
          return syncCloudProgress(true);
        }
      })
      .catch(function () { /* ignore when offline */ });
  }

  document.addEventListener("DOMContentLoaded", function () {
    initThemeToggle();
    renderMath();
    initCopyButtons();
    initCodeRunner();
    initModuleFilter();
    initSiteSearch();
    initToc();
    initProgress();
    initQuizzes();
    initAuth();
    initSolutionGate();
    initResponsiveDisclosures();
  });
})();
