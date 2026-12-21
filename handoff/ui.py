"""Server-rendered single page for the handoff UI (REQ-HANDOFF-UI-1)."""

from html import escape

from handoff.models import Handoff

_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Shift Handoff Log</title>
<style>
  :root {{ color-scheme: light dark; }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    padding: 2rem 1.25rem 4rem;
    font: 16px/1.55 ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
    background: #0f1115;
    color: #e7e9ee;
  }}
  main {{ max-width: 46rem; margin: 0 auto; }}
  h1 {{ font-size: 1.6rem; letter-spacing: -0.01em; margin: 0 0 0.25rem; }}
  p.lede {{ margin: 0 0 2rem; color: #9aa3b2; font-size: 0.94rem; }}
  section {{
    background: #171a21;
    border: 1px solid #262b36;
    border-radius: 10px;
    padding: 1.25rem;
    margin-bottom: 1.5rem;
  }}
  h2 {{ font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.08em; color: #9aa3b2; margin: 0 0 1rem; }}
  .field {{ display: flex; flex-direction: column; gap: 0.35rem; margin-bottom: 0.9rem; }}
  .row {{ display: flex; gap: 0.75rem; flex-wrap: wrap; }}
  .row > .field {{ flex: 1 1 10rem; }}
  label {{ font-size: 0.82rem; color: #b6becc; }}
  input, select, textarea {{
    font: inherit;
    padding: 0.5rem 0.6rem;
    border-radius: 7px;
    border: 1px solid #303643;
    background: #0f1115;
    color: #e7e9ee;
    width: 100%;
  }}
  textarea {{ resize: vertical; min-height: 4.5rem; }}
  button {{
    font: inherit;
    font-weight: 600;
    padding: 0.55rem 1.1rem;
    border-radius: 7px;
    border: 0;
    background: #4f7cff;
    color: #fff;
    cursor: pointer;
  }}
  button:disabled {{ opacity: 0.55; cursor: progress; }}
  #status {{ margin-left: 0.75rem; font-size: 0.85rem; color: #9aa3b2; }}
  #status.error {{ color: #ff7a7a; }}
  ul#list {{ list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 0.6rem; }}
  ul#list li {{
    border: 1px solid #262b36;
    border-left-width: 3px;
    border-radius: 7px;
    padding: 0.6rem 0.8rem;
    background: #12151b;
  }}
  li[data-severity="info"] {{ border-left-color: #4f9dff; }}
  li[data-severity="warning"] {{ border-left-color: #f2b544; }}
  li[data-severity="critical"] {{ border-left-color: #ff5f5f; }}
  .summary {{ display: block; margin-bottom: 0.25rem; }}
  .meta {{ font-size: 0.78rem; color: #8b93a3; }}
  .sev {{ text-transform: uppercase; letter-spacing: 0.05em; font-weight: 600; }}
  .empty {{ color: #8b93a3; font-size: 0.9rem; }}
</style>
</head>
<body>
<main>
  <h1>Shift Handoff Log</h1>
  <p class="lede">Record end-of-shift state, then read the next shift's briefing.</p>

  <section>
    <h2>New handoff</h2>
    <form id="create-form">
      <div class="row">
        <div class="field">
          <label for="author_id">Author</label>
          <input id="author_id" name="author_id" maxlength="80" required autocomplete="off">
        </div>
        <div class="field">
          <label for="severity">Severity</label>
          <select id="severity" name="severity" required>
            <option value="info">info</option>
            <option value="warning" selected>warning</option>
            <option value="critical">critical</option>
          </select>
        </div>
      </div>
      <div class="field">
        <label for="summary">Summary</label>
        <textarea id="summary" name="summary" maxlength="500" required></textarea>
      </div>
      <button type="submit" id="submit-button">Record handoff</button>
      <span id="status" role="status" aria-live="polite"></span>
    </form>
  </section>

  <section>
    <h2>Recent handoffs</h2>
    <ul id="list">{list_html}</ul>
  </section>
</main>
<script>
(function () {{
  var form = document.getElementById('create-form');
  var list = document.getElementById('list');
  var status = document.getElementById('status');
  var button = document.getElementById('submit-button');

  function setStatus(text, isError) {{
    status.textContent = text;
    status.className = isError ? 'error' : '';
  }}

  function render(rows) {{
    if (!rows.length) {{
      list.innerHTML = '<li class="empty">No handoffs recorded yet.</li>';
      return;
    }}
    list.innerHTML = '';
    rows.forEach(function (row) {{
      var li = document.createElement('li');
      li.setAttribute('data-severity', row.severity);
      li.setAttribute('data-testid', 'handoff-row');

      var summary = document.createElement('span');
      summary.className = 'summary';
      summary.textContent = row.summary;

      var meta = document.createElement('span');
      meta.className = 'meta';
      var sev = document.createElement('span');
      sev.className = 'sev';
      sev.textContent = row.severity;
      meta.appendChild(sev);
      meta.appendChild(document.createTextNode(' \\u00b7 ' + row.author_id + ' \\u00b7 ' + row.created_at));

      li.appendChild(summary);
      li.appendChild(meta);
      list.appendChild(li);
    }});
  }}

  function refresh() {{
    return fetch('/handoffs', {{ headers: {{ 'Accept': 'application/json' }} }})
      .then(function (response) {{
        if (!response.ok) {{ throw new Error('list failed'); }}
        return response.json();
      }})
      .then(render);
  }}

  form.addEventListener('submit', function (event) {{
    event.preventDefault();
    var payload = {{
      author_id: document.getElementById('author_id').value.trim(),
      severity: document.getElementById('severity').value,
      summary: document.getElementById('summary').value.trim()
    }};
    button.disabled = true;
    setStatus('Saving...', false);
    fetch('/handoffs', {{
      method: 'POST',
      headers: {{ 'Content-Type': 'application/json' }},
      body: JSON.stringify(payload)
    }})
      .then(function (response) {{
        if (response.status !== 201) {{
          return response.json().catch(function () {{ return {{}}; }}).then(function (body) {{
            throw new Error(body.detail || 'could not save handoff');
          }});
        }}
        return response.json();
      }})
      .then(function () {{
        form.reset();
        setStatus('Saved.', false);
        return refresh();
      }})
      .catch(function (error) {{
        setStatus(String(error.message || error), true);
      }})
      .then(function () {{ button.disabled = false; }});
  }});
}})();
</script>
</body>
</html>
"""


def _render_rows(rows: list[Handoff]) -> str:
    """Render the initial list region so the page is useful before JS runs."""
    if not rows:
        return '<li class="empty">No handoffs recorded yet.</li>'
    items: list[str] = []
    for row in rows:
        items.append(
            '<li data-severity="{sev}" data-testid="handoff-row">'
            '<span class="summary">{summary}</span>'
            '<span class="meta"><span class="sev">{sev}</span> &middot; {author} &middot; {created}</span>'
            "</li>".format(
                sev=escape(row.severity),
                summary=escape(row.summary),
                author=escape(row.author_id),
                created=escape(row.created_at.isoformat()),
            )
        )
    return "\n      ".join(items)


def render_page(rows: list[Handoff]) -> str:
    """Return the single-page HTML document (REQ-HANDOFF-UI-1)."""
    return _PAGE.format(list_html=_render_rows(rows))
