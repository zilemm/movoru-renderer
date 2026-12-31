"""Starts the real notebook cell on a Linux machine in a cloud and uses it through the real private link, both ways: the connector link with the official MCP client, and the key with colab.py.
There is no graphics card and no Colab here, so nvidia-smi and the Colab screen are small stand-ins. Everything else is real. Needs: pip install mcp pillow playwright, and Chrome"""
import asyncio, io, json, os, pathlib, re, signal, subprocess, sys, tempfile, time, urllib.error, urllib.request
REPO = pathlib.Path(__file__).resolve().parent.parent; T = pathlib.Path(tempfile.mkdtemp()); ok = bad = 0
def check(name, is_true, more=''):
    global ok, bad; ok += bool(is_true); bad += not is_true; print('ok ' if is_true else 'BAD', name, '' if is_true else str(more)[:300], flush=True)
cell = ''.join(next(c for c in json.loads((REPO/'Movoru-JDUYVDKF.ipynb').read_text(encoding='utf-8'))['cells'] if c['cell_type'] == 'code')['source'])
for name, text in {'cell.py': cell, 'bin/nvidia-smi': '#!/bin/bash\ncase "$1" in *memory*) echo "Pretend T4, 100 MiB, 15360 MiB, 1 %";; *) echo "Pretend T4";; esac\n', 'mods/IPython/__init__.py': '', 'mods/IPython/display.py': 'HTML = str\ndef display(x): pass\ndef clear_output(*a, **k): pass\n', 'mods/google/colab/__init__.py': '',
                   'mods/google/colab/output.py': f'import json, os\ndef eval_js(js, timeout_sec=5):\n    s = js[js.index("rdr.set(")+8:js.rindex(") : ")]; f = os.open({str(T/"new")!r}, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600); os.write(f, s.encode()); os.close(f); os.replace({str(T/"new")!r}, {str(T/"now")!r}); return "ok"\n'}.items():
    p = T/name; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text)
(T/'bin/nvidia-smi').chmod(0o755); os.environ['PATH'] = f'{T/"bin"}:{os.environ["PATH"]}'
now = lambda: json.loads((T/'now').read_text()) if (T/'now').exists() else {}
def until(f, s):
    end = time.time()+s
    while time.time() < end:
        if f(now()): return True
        time.sleep(.3)
    return False
def ask(url, method='GET', body=None, **h):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, body, {'User-Agent': 'Mozilla/5.0', **{k.replace('_', '-'): v for k, v in h.items()}}, method=method), timeout=30) as r: return r.status, r.read(), r.headers
    except urllib.error.HTTPError as e: return e.code, e.read(), e.headers
    except OSError as e: return 0, str(e).encode(), {}
run = subprocess.Popen([sys.executable, str(T/'cell.py')], cwd=T, env=dict(os.environ, PYTHONPATH=str(T/'mods')))
try:
    began = time.time(); check('the notebook starts and opens a private link', until(lambda s: s.get('state') == 'ready' and s.get('key') and s.get('link'), 1500), now().get('text')); s = now(); key, link = s.get('key', ''), s.get('link', '')
    if not link: raise SystemExit(1)
    check(f'the fast line: key and link after {time.time()-began:.0f} s', link.startswith('https://movoru.com/mcp/r/') and time.time()-began < 60)
    for secret in (key, link, link.rsplit('/', 1)[1], link.split('/')[2]): print(f'::add-mask::{secret}', flush=True)
    check('the screen says: waiting for the AI', s['step'] == 2)
    async def use(mode):
        from mcp import Client
        async with Client(link, mode=mode) as c:
            said = lambda r: ' '.join(getattr(x, 'text', '') for x in r.content)
            check(f'connector ({mode}): ten tools through the internet', len((await c.list_tools()).tools) == 10); check(f'connector ({mode}): the guide', 'blender_render.py' in said(await c.call_tool('read_guide', {}))); r = said(await c.call_tool('machine_status', {})); check(f'connector ({mode}): the machine', 'Pretend T4' in r, r)
            r = said(await c.call_tool('run_command', dict(command='uname -s; ls machine; echo $((6*7))'))); check(f'connector ({mode}): a command', 'Linux' in r and 'blender_render.py' in r and '42' in r, r)
            r = said(await c.call_tool('run_command', dict(command='for i in $(seq 0 5 60); do echo "$i of 60 frames, $((i/5)) s"; sleep 1; done # blender_render.py', wait_seconds=2))); n = int(re.search(r'job (\d+)', r)[1]); check(f'connector ({mode}): the screen shows the drawing', until(lambda s: s['state'] == 'rendering' and s['frames'], 8), now().get('state'))
            r = said(await c.call_tool('read_job', dict(job=n, wait_seconds=30))); check(f'connector ({mode}): a long job to its end', '60 of 60 frames' in r and 'exit code 0' in r, r)
            r = said(await c.call_tool('run_command', dict(command='sleep 300 & sleep 300', wait_seconds=0))); n = int(re.search(r'job (\d+)', r)[1]); r = said(await c.call_tool('stop_job', dict(job=n))); check(f'connector ({mode}): stopping a job ends everything it started', 'has ended' in r and subprocess.run(['pgrep', '-fx', 'sleep 300'], capture_output=True).returncode == 1, r)
            await c.call_tool('write_file', dict(path='job/make.py', content='from PIL import Image\nImage.linear_gradient("L").resize((640, 360)).save("p.png")\n')); r = said(await c.call_tool('run_command', dict(command=f'cd job && {sys.executable} make.py && head -c 30000000 /dev/urandom > film.mp4'))); check(f'connector ({mode}): a file and a program', 'exit code 0' in r, r)
            r = await c.call_tool('view_picture', dict(path='job/p.png')); check(f'connector ({mode}): sees a picture', any(x.type == 'image' and len(x.data) > 500 for x in r.content), said(r)); end = time.time()+1500
            while (r := await c.call_tool('share_file', dict(path='job/film.mp4'))).is_error and 'still opening' in said(r) and time.time() < end: await asyncio.sleep(5)
            print(f'the link for films after {time.time()-began:.0f} s', flush=True); film = re.search(r'https\S+', said(r))[0]; check(f'connector ({mode}): films go straight, not through movoru.com', '.trycloudflare.com/get/' in film)
            box = re.search(r'https\S+', said(await c.call_tool('ask_for_files', {})))[0]; return film, box
    for mode in ('auto', 'legacy'): film, box = asyncio.run(use(mode))
    whole = pathlib.Path('/content/work/job/film.mp4').read_bytes(); t = time.time(); s, b, h = ask(film); check('the person gets the whole film (30 MB)', s == 200 and b == whole and h.get('Content-Type') == 'video/mp4', s); s, b, h = ask(film, Range='bytes=5000000-5999999'); check('and can jump to the middle of it', s == 206 and b == whole[5000000:6000000], s)
    s, b, h = ask(box); check('the page for files opens', s == 200 and b'Drop your files here' in b, s); blob = os.urandom(45 << 20); a = ask(f'{box}?from=0&name=skill.zip', 'PUT', blob[:40 << 20]); z = ask(f'{box}?from={40 << 20}&name=skill.zip', 'PUT', blob[40 << 20:]); check('a big ZIP arrives in two parts (45 MB)', a[0] == z[0] == 200 and pathlib.Path('/content/work/uploads/skill.zip').read_bytes() == blob, (a[:2], z[:2]))
    # the page as a person uses it, in a real browser: the page lies on movoru.com, the file goes straight to this machine
    from playwright.sync_api import sync_playwright
    big = T/'from a phone.zip'; big.write_bytes(os.urandom(45 << 20)); went, wrong = {}, []
    with sync_playwright() as p:
        g = p.chromium.launch(channel='chrome').new_page(); g.on('pageerror', lambda e: wrong.append(str(e))); g.on('request', lambda r: went.update({r.url.split('/')[2]: went.get(r.url.split('/')[2], 0)+1}) if r.method == 'PUT' else None)
        t = time.time(); g.goto(box); g.set_input_files('#pick', str(big)); said = ''
        while time.time()-t < 120 and g.locator('#list b').inner_text() not in ('There', 'Stopped'): said = g.locator('#list small').inner_text() or said; time.sleep(.2)
        end = g.locator('#list b').inner_text(); print(f'45 MB in {time.time()-t:.0f} s, last words: {said}', flush=True)
        check('a browser sends 45 MB', end == 'There' and pathlib.Path('/content/work/uploads/from a phone.zip').read_bytes() == big.read_bytes(), (end, said, wrong)); check('every piece went straight to the machine, none through movoru.com', went and all(h.endswith('.trycloudflare.com') for h in went), sorted(h[-20:] for h in went)); check('the page says so', 'straight to your machine' in said, said)
    prog = T/'colab.py'; prog.write_text(re.search(r'```python\n(.*?)```', (REPO/'Movoru-Renderer-AI.md').read_text(encoding='utf-8'), re.S)[1]); home = T/'other'; home.mkdir()
    def colab(*a): r = subprocess.run([sys.executable, str(prog), *a], cwd=home, env=dict(os.environ, HOME=str(home)), capture_output=True, text=True, timeout=90); return r.returncode, r.stdout+r.stderr
    r = colab('connect', key); check('the key connects', r[0] == 0 and 'Pretend T4' in r[1], r[1]); r = colab('run', 'echo $((6*7))'); check('the key runs a command', r[0] == 0 and '42' in r[1], r[1])
    (home/'job').mkdir(); (home/'job/a.txt').write_text('hello'); r = colab('put', 'job', 'sent'); check('the key sends a folder', r[0] == 0, r[1]); r = colab('get', 'sent', 'back'); check('and gets it back', r[0] == 0 and (home/'back/a.txt').read_text() == 'hello', r[1])
    from_inside = subprocess.run(['ls', str(pathlib.Path.home()/'.cache/renderer-skill/key.json')], capture_output=True).returncode; check('a skill on the machine finds the worker', from_inside == 0)
finally:
    run.send_signal(signal.SIGINT)
    try: run.wait(60)
    except subprocess.TimeoutExpired: run.kill()
s = now(); check('stopping the cell: disconnected, no key left', s.get('state') == 'closed' and not s.get('key') and not s.get('link'), s.get('state')); check('the link is dead', ask(link, 'POST', b'{"jsonrpc": "2.0", "id": 1, "method": "tools/list"}', Content_Type='application/json')[0] >= 400); check('no key stays on the disk', not (pathlib.Path.home()/'.cache/renderer-skill/key.json').exists() and not (pathlib.Path.home()/'.cache/colab-machine/key').exists())
print(f'{ok} ok, {bad} bad'); sys.exit(bad > 0)
