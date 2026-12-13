import html, random, string
from Crypto.Hash import RIPEMD160

MSG_PRE = "Куб'юк Дмитро Юрійович"
MSG_BDAY = "Студент: Куб'юк Дмитро Юрійович"
ALPHABET = "абвгґдеєжзиіїйклмнопрстуфхцчшщьюяАБВГҐДЕЄЖЗИІЇЙКЛМНОПРСТУФХЦЧШЩЬЮЯ" + string.ascii_letters + string.digits + "!@#$%^&*()-_=+[]{};:,.?/"

r160 = lambda s: RIPEMD160.new(data=s.encode()).hexdigest()
fmt_hex = lambda h, n: f"{h[:-n]}<b style='color:#008000'>{h[-n:]}</b>"


def mutate(msg: str) -> str:
    chars = list(msg)
    for i in random.sample(range(len(chars)), min(random.randint(4, 8), len(chars))):
        chars[i] = random.choice(ALPHABET)
    return "".join(chars)


def preimage(msg: str, mode: int, n_hex: int = 4):
    target, hist, step = r160(msg)[-n_hex:], [], 0
    while True:
        step += 1
        cand = f"{msg}{step}" if mode == 1 else mutate(msg)
        if cand == msg:
            step -= 1
            continue
        h = r160(cand)
        hit = h[-n_hex:] == target
        if step <= 30 or hit:
            hist.append((step, cand, h))
        if hit:
            return step, hist


def birthday(msg: str, mode: int, n_hex: int = 8):
    seen, first30, step = {}, [], 0
    while True:
        step += 1
        cand = f"{msg}{step}" if mode == 1 else mutate(msg)
        if cand == msg:
            step -= 1
            continue
        h = r160(cand)
        tail = h[-n_hex:]
        if step <= 30:
            first30.append((step, cand, h))
        if tail in seen:
            ps, pc, ph = seen[tail]
            return step, first30, (ps, pc, ph), (step, cand, h)
        seen[tail] = (step, cand, h)


def table_pre(title: str, total: int, hist, n_hex: int = 4) -> str:
    body = []
    for i, (n, c, h) in enumerate(hist):
        if i == len(hist) - 1 and total > 31:
            body.append("<tr><td>...</td><td>...</td><td>...</td></tr>")
        body.append(f"<tr><td>{n}</td><td>{html.escape(c)}</td><td>{fmt_hex(h, n_hex)}</td></tr>")
    return f"<h3>{html.escape(title)} (спроб: {total})</h3><table><tr><th>№</th><th>Повідомлення</th><th>RIPEMD-160</th></tr>{''.join(body)}</table>"


def table_bday(title: str, total: int, first30, m1, m2, n_hex: int = 8) -> str:
    picked = {x[0]: x for x in first30}
    picked[m1[0]], picked[m2[0]] = m1, m2
    body, prev = [], 0
    for n, c, h in sorted(picked.values(), key=lambda x: x[0]):
        if prev and n > prev + 1:
            body.append("<tr><td>...</td><td>...</td><td>...</td></tr>")
        prev = n
        body.append(f"<tr><td>{n}</td><td>{html.escape(c)}</td><td>{fmt_hex(h, n_hex)}</td></tr>")
    return f"<h3>{html.escape(title)} (спроб: {total})</h3><table><tr><th>№</th><th>Повідомлення</th><th>RIPEMD-160</th></tr>{''.join(body)}</table>"


s_p1, h_p1 = preimage(MSG_PRE, 1)
s_p2, h_p2 = preimage(MSG_PRE, 2)
s_b1, f_b1, a_b1, b_b1 = birthday(MSG_BDAY, 1)
s_b2, f_b2, a_b2, b_b2 = birthday(MSG_BDAY, 2)

out = f"""<!doctype html><meta charset="utf-8">
<p><b>Прообраз M:</b> {html.escape(MSG_PRE)}<br><b>RIPEMD-160:</b> {fmt_hex(r160(MSG_PRE), 4)}</p>
{table_pre("Пошук прообразу — Варіант 1", s_p1, h_p1)}
{table_pre("Пошук прообразу — Варіант 2", s_p2, h_p2)}
<p><b>Дні народження M:</b> {html.escape(MSG_BDAY)}<br><b>RIPEMD-160:</b> {fmt_hex(r160(MSG_BDAY), 8)}</p>
{table_bday("Атака днів народження — Варіант 1", s_b1, f_b1, a_b1, b_b1)}
{table_bday("Атака днів народження — Варіант 2", s_b2, f_b2, a_b2, b_b2)}"""

open("cp1_run0.html", "w", encoding="utf-8").write(out)
print("ok")
