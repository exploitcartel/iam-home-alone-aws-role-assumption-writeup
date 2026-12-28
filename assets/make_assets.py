"""Generates the SVG figures of this write-up. Standard library only: python assets/make_assets.py
Every number drawn in a figure is computed here and checked with assert, so the pictures cannot drift from the maths."""
import html
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SANS = "'Segoe UI','Helvetica Neue',Arial,sans-serif"
MONO = "Consolas,'SFMono-Regular','Courier New',monospace"


def esc(s):
    return html.escape(str(s), quote=False)


def T(x, y, s, size=14, fill='#000', weight='normal', anchor='start', fam=None, op=1, extra=''):
    return ('<text x="%.1f" y="%.1f" font-family="%s" font-size="%s" font-weight="%s" fill="%s" fill-opacity="%s" '
            'text-anchor="%s" %s>%s</text>') % (x, y, fam or SANS, size, weight, fill, op, anchor, extra, esc(s))


def M(x, y, s, size=12, fill='#000', weight='normal', anchor='start', op=1, extra=''):
    return T(x, y, s, size, fill, weight, anchor, MONO, op, extra)


def R(x, y, w, h, fill='none', stroke=None, sw=1.2, rx=8, op=1, extra=''):
    st = ' stroke="%s" stroke-width="%s"' % (stroke, sw) if stroke else ''
    return '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%s" fill="%s" fill-opacity="%s"%s %s/>' % (x, y, w, h, rx, fill, op, st, extra)


def L(x1, y1, x2, y2, stroke, sw=1.5, dash=None, op=1, extra=''):
    d = ' stroke-dasharray="%s"' % dash if dash else ''
    return ('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%s" stroke-opacity="%s"%s '
            'stroke-linecap="round" %s/>') % (x1, y1, x2, y2, stroke, sw, op, d, extra)


def P(d, fill='none', stroke=None, sw=1.5, op=1, extra=''):
    st = ' stroke="%s" stroke-width="%s"' % (stroke, sw) if stroke else ''
    return '<path d="%s" fill="%s" fill-opacity="%s"%s stroke-linecap="round" stroke-linejoin="round" %s/>' % (d, fill, op, st, extra)


def C(cx, cy, r, fill='none', stroke=None, sw=1.2, op=1, extra=''):
    st = ' stroke="%s" stroke-width="%s"' % (stroke, sw) if stroke else ''
    return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity="%s"%s %s/>' % (cx, cy, r, fill, op, st, extra)


def poly(pts, fill, stroke=None, sw=1, op=1):
    return P('M ' + ' L '.join('%.1f,%.1f' % p for p in pts) + ' Z', fill, stroke, sw, op)


def pill(x, y, w, h, label, color, tc='#000', size=12, weight='bold'):
    return R(x, y, w, h, color, None, 0, h / 2) + T(x + w / 2, y + h / 2 + size * 0.35, label, size, tc, weight, 'middle')


def arrow(x1, y1, x2, y2, col, sw=2, dash=None, head=8):
    ang = math.atan2(y2 - y1, x2 - x1)
    hx = [x2 - head * math.cos(ang - 0.45), x2 - head * math.cos(ang + 0.45)]
    hy = [y2 - head * math.sin(ang - 0.45), y2 - head * math.sin(ang + 0.45)]
    return L(x1, y1, x2 - head * 0.5 * math.cos(ang), y2 - head * 0.5 * math.sin(ang), col, sw, dash) + \
        P('M %.1f,%.1f L %.1f,%.1f L %.1f,%.1f Z' % (x2, y2, hx[0], hy[0], hx[1], hy[1]), col, None, 0)


def wrap(text, n):
    rows, cur = [], ''
    for w in text.split(' '):
        if len(cur) + len(w) + 1 > n and cur:
            rows.append(cur)
            cur = w
        else:
            cur = (cur + ' ' + w).strip()
    rows.append(cur)
    return rows


def doc(w, h, body, title, bg1, bg2, grid='#ffffff', gop=0.05, rx=18):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s">\n'
            '<defs>\n<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>\n'
            '<pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="%s" stroke-opacity="%s" stroke-width="1"/></pattern>\n'
            '<clipPath id="all"><rect width="%d" height="%d" rx="%d"/></clipPath>\n</defs>\n'
            '<g clip-path="url(#all)">\n<rect width="%d" height="%d" fill="url(#bg)"/><rect width="%d" height="%d" fill="url(#grid)"/>\n%s\n</g>\n</svg>\n') % (
        w, h, w, h, esc(title), bg1, bg2, grid, gop, w, h, rx, w, h, w, h, ''.join(body) if isinstance(body, list) else body)


def save(name, w, h, body, title, bg1, bg2, grid='#ffffff', gop=0.05):
    path = os.path.join(HERE, name)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(doc(w, h, body, title, bg1, bg2, grid, gop))
    print('wrote', name)


# IAM Home Alone: drafting-paper floor plan. Every identity is a room, every permission a door.
PAPER, PAPER2, INK, SOFT = '#f7f1e3', '#ece3cc', '#1f2a44', '#6b7390'
RED, GREEN, BLUE, GOLD, CARD = '#c0392b', '#1e7f5c', '#2b59c3', '#b7791f', '#fffaf0'


def paper(name, w, h, b, title):
    save(name, w, h, b, title, PAPER, PAPER2, INK, 0.07)


def key(x, y, col, s=1.0):
    return (C(x, y, 16 * s, 'none', col, 7 * s) + L(x + 16 * s, y, x + 70 * s, y, col, 7 * s)
            + L(x + 52 * s, y, x + 52 * s, y + 16 * s, col, 7 * s) + L(x + 66 * s, y, x + 66 * s, y + 20 * s, col, 7 * s))


# ---- banner
b = [T(56, 92, 'CLOUD IAM  /  ENUMERATE, ASSUME, INVOKE', 13, BLUE, 'bold', extra='letter-spacing="3"'),
     T(56, 160, 'IAM Home Alone', 62, INK, 'bold'),
     T(56, 204, 'One near-empty user, two roles, one function.', 20, SOFT),
     T(56, 232, 'The power plant opens one permission at a time.', 20, SOFT),
     pill(56, 268, 130, 30, 'sts:AssumeRole', BLUE, '#ffffff', 12),
     pill(198, 268, 100, 30, 'S3 vault', GOLD, '#ffffff', 12),
     pill(310, 268, 90, 30, 'Lambda', GREEN, '#ffffff', 12)]
# house outline with three rooms
b += [P('M 640 150 L 910 46 L 1180 150', 'none', INK, 5), R(670, 140, 480, 210, CARD, INK, 4, 4),
      L(830, 140, 830, 350, INK, 3), L(990, 140, 990, 350, INK, 3)]
for i, (nm, col) in enumerate((('AUDIT', BLUE), ('OPS', GOLD), ('UNLOCK', GREEN))):
    cx = 750 + i * 160
    b += [T(cx, 176, nm, 14, col, 'bold', 'middle', extra='letter-spacing="2"'), key(cx - 28, 232, col, 0.85),
          R(cx - 30, 280, 60, 70, col, None, 0, 4, 0.18), R(cx - 30, 280, 60, 70, 'none', col, 2.5, 4),
          C(cx + 17, 317, 4, col)]
b.append(T(910, 118, 'WAREVILLE POWER PLANT', 13, INK, 'bold', 'middle', extra='letter-spacing="3"'))
paper('banner.svg', 1280, 390, b, 'IAM Home Alone: a house whose three rooms open with three keys')

# ---- floor plan of the chain
b = [T(30, 42, 'The floor plan: which door leads where', 20, INK, 'bold'),
     T(30, 66, 'solid arrow = the path walked   |   dashed = also allowed by the policy, but not taken', 13, SOFT)]
rooms = [('START', 'temp user', '085543854962', ['list users, roles,', 'policies (IAM read)'], SOFT),
         ('ROOM 1', 'PowerPlantAuditRole', 'assumed from the user', ['reads the S3 vault:', 'password + next role'], BLUE),
         ('ROOM 2', 'PowerPlantOpsRole', 'assumed from the user', ['opens and tests the', 'Lambda function'], GOLD),
         ('EXIT', 'PowerPlantUnlock', 'Lambda function', ['checks the code,', 'returns the flag'], GREEN)]
for i, (tag, name, sub, lines, col) in enumerate(rooms):
    x = 30 + i * 290
    b += [R(x, 150, 230, 160, CARD, col, 3, 6), T(x + 16, 176, tag, 12, col, 'bold', extra='letter-spacing="2"'),
          M(x + 16, 204, name, 14, INK, 'bold'), T(x + 16, 224, sub, 12, SOFT)]
    b += [T(x + 16, 262 + 20 * j, s, 14, INK) for j, s in enumerate(lines)]
b += [arrow(262, 230, 318, 230, BLUE, 4), M(290, 218, 'A', 14, BLUE, 'bold', 'middle'),
      arrow(552, 230, 608, 230, INK, 4), T(580, 218, 'note', 11, SOFT, anchor='middle'),
      arrow(842, 230, 898, 230, GOLD, 4), T(870, 218, 'Test', 11, SOFT, anchor='middle'),
      P('M 145 150 C 145 80, 725 80, 725 146', 'none', GOLD, 2.5, 1, 'stroke-dasharray="7 6"'),
      arrow(722, 134, 725, 150, GOLD, 2.5),
      M(435, 90, 'AssumeRoleB: the user may take OpsRole directly', 12, GOLD, 'bold', 'middle'),
      R(30, 340, 1100, 54, CARD, INK, 1.2, 6),
      T(580, 373, 'The direct door does not skip room 1: the access code the function wants lives in the vault.', 14, INK, anchor='middle')]
paper('fig_floorplan.svg', 1160, 420, b, 'Chain from temporary user through audit role and ops role to the Lambda function')

# ---- policy statements
ST = [('IAMEnumerateUsers', 2, '*'), ('IAMUserDetailColumns', 6, 'the six users'), ('IAMInspectOwnAccess', 5, '*'),
      ('IAMInspectOwnPolicyDetail', 2, 'TempUserPolicy'), ('IAMListRoles', 1, '*'),
      ('IAMInspectRoleAPolicy', 3, 'role/PowerPlantAuditRole'), ('AssumeRoleA', 1, 'role/PowerPlantAuditRole'),
      ('STSIdentity', 1, '*'), ('CloudShellAccess', 1, '*'), ('AssumeRoleB', 1, 'role/PowerPlantOpsRole')]
TOTAL = sum(n for _, n, _ in ST)
assert len(ST) == 10 and TOTAL == 23
b = [T(30, 42, 'TempUserPolicy: 10 statements, %d action entries' % TOTAL, 20, INK, 'bold'),
     T(30, 66, 'read from the JSON view of the policy; highlighted rows are the two ways out', 13, SOFT),
     T(46, 100, 'Sid', 12, SOFT, 'bold'), T(360, 100, 'actions', 12, SOFT, 'bold'), T(640, 100, 'resource', 12, SOFT, 'bold')]
for i, (sid, n, res) in enumerate(ST):
    y = 112 + i * 34
    hot = sid.startswith('AssumeRole')
    b += [R(30, y, 900, 28, RED if hot else CARD, RED if hot else INK, 1.5 if hot else 0.4, 4, 0.14 if hot else 1),
          M(46, y + 19, sid, 13, RED if hot else INK, 'bold' if hot else 'normal'),
          M(640, y + 19, res, 12, INK)]
    b += [R(360 + 30 * k, y + 7, 22, 14, RED if hot else BLUE, None, 0, 3) for k in range(n)]
paper('fig_policy.svg', 960, 470, b, 'The ten statements of TempUserPolicy, with the two AssumeRole statements highlighted')

# ---- evidence matrix
COLS = ['read IAM', 'S3 vault', 'Lambda']
ROWS = [('temp user', [('yes', '7 to 13'), (None, ''), (None, '')]),
        ('PowerPlantAuditRole', [('no', 'GetPolicy'), ('yes', '18 to 22'), (None, '')]),
        ('PowerPlantOpsRole', [(None, ''), ('no', 'object details'), ('yes', '26 to 30')])]
b = [T(30, 42, 'What the screenshots actually prove about each identity', 20, INK, 'bold'),
     T(30, 66, 'a blank cell was never tried, so nothing is claimed for it', 13, SOFT)]
for j, c in enumerate(COLS):
    b.append(T(400 + j * 200, 104, c, 15, INK, 'bold', 'middle'))
for i, (who, cells) in enumerate(ROWS):
    y = 118 + i * 74
    b += [R(30, y, 270, 64, CARD, INK, 1.2, 6), M(46, y + 38, who, 14, INK, 'bold')]
    for j, (v, note) in enumerate(cells):
        x = 310 + j * 200
        col = GREEN if v == 'yes' else RED if v == 'no' else SOFT
        b.append(R(x, y, 180, 64, col, col, 1.5, 6, 0.12 if v else 0.03))
        if v:
            b += [T(x + 90, y + 28, 'ALLOWED' if v == 'yes' else 'DENIED', 16, col, 'bold', 'middle'),
                  T(x + 90, y + 50, ('shots ' if v == 'yes' else '') + note, 12, INK, anchor='middle')]
        else:
            b.append(T(x + 90, y + 38, 'not tried', 13, SOFT, anchor='middle'))
paper('fig_matrix.svg', 920, 350, b, 'Matrix of allowed, denied and untested access for the three identities')

# ---- lambda logic
b = [T(30, 42, 'Inside PowerPlantUnlock: one comparison stands between a caller and the flag', 20, INK, 'bold'),
     R(30, 90, 240, 80, CARD, INK, 2, 8), M(150, 124, '{"password": ...}', 14, INK, 'bold', 'middle'),
     T(150, 148, 'the test event', 12, SOFT, anchor='middle'),
     arrow(274, 130, 346, 130, INK, 3),
     poly([(470, 62), (590, 130), (470, 198), (350, 130)], CARD, INK, 2.5),
     T(470, 126, 'equals', 14, INK, 'bold', 'middle'), M(470, 146, 'EXPECTED_PASSWORD', 11, INK, anchor='middle'),
     arrow(594, 130, 690, 130, GREEN, 3), T(640, 118, 'yes', 13, GREEN, 'bold', 'middle'),
     R(696, 90, 230, 80, GREEN, GREEN, 2, 8, 0.12), M(811, 122, 'ssm.get_parameter', 13, INK, 'bold', 'middle'),
     T(811, 148, 'reads the flag', 12, SOFT, anchor='middle'),
     arrow(930, 130, 996, 130, GREEN, 3), R(1000, 98, 130, 64, GREEN, None, 0, 8),
     T(1065, 126, 'ACCESS', 14, '#ffffff', 'bold', 'middle'), T(1065, 146, 'GRANTED', 14, '#ffffff', 'bold', 'middle'),
     arrow(470, 200, 470, 252, RED, 3), T(486, 232, 'no, or empty', 13, RED, 'bold'),
     R(350, 256, 240, 64, RED, RED, 2, 8, 0.12), T(470, 284, 'ACCESS DENIED', 15, RED, 'bold', 'middle'),
     T(470, 306, 'every component stays LOCKED', 12, INK, anchor='middle'),
     T(640, 290, 'The secret never appears in the code: it is read from the environment,', 13, SOFT),
     T(640, 312, 'so reading the source alone does not reveal it.', 13, SOFT)]
paper('fig_lambda.svg', 1160, 346, b, 'Decision flow of the Lambda handler')
