"""A plain, friendly person for the few stories that need one: a vet (glasses, green scrubs, white coat). Nobody in particular,
on purpose: never a portrait of a real person, and not a named cast member.

draw_head(c, st, x, y, s, t, ang, blink, wide, mouth, look, glasses, skin) - front view, (x, y) = middle of the face.
      wide 0..1 surprised eyes and brows; mouth "smile" | "flat" | "o"; EAR = the opening of the ear on our left (head-local).
draw_body(c, st, x, y, s, skin) - neck, scrubs and open coat under the head at (x, y). Draw it first.
draw_child(c, st, x, y, s, t, ...) - a little girl kneeling (head at (x, y)), pigtails, a dress; arms: hug 0..1 (out to
      both sides), scratch 0..1 (one hand rubbing the other arm). Nobody in particular either.
"""
import math

from engine.core import TAU, Palette, ellipse, hexc, rounded_rect

SKIN = Palette("#e2ab86", "#f7d0b0", "#b87d58", "#5f3a22")
HAIR = Palette("#6a4a34", "#946c50", "#452d1e", "#2a1a10")
COAT = Palette("#f4f1ea", "#ffffff", "#cfcabe", "#6d675c")
SCRUB = Palette("#6fa9a4", "#a5d2cc", "#46807b", "#24494a")
EAR = (-133, 12)


def draw_head(c, st, x, y, s, t, ang=0.0, blink=False, wide=0.0, mouth="smile", look=(0.0, 0.0), glasses=True, skin=SKIN):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)

    def blob(path, pal, cx, cy, r, seed):
        c.new_path()
        path(c)
        c.set_source_rgba(*pal.base)
        c.fill()
        st.part(c, path, pal, cx, cy, r, seed=seed)

    for m in (-1, 1):                                        # ears
        blob(lambda cc, m=m: ellipse(cc, m * 128, 12, 26, 40, m * 0.12), skin, m * 128, 12, 36, 2400 + m)
        c.arc(m * 130, 12, 15, 0, TAU)
        c.set_source_rgba(*skin.dark[:3], 0.55)
        c.fill()

    def head(cc):
        cc.move_to(0, -150)
        cc.curve_to(92, -150, 126, -84, 122, -4)
        cc.curve_to(118, 78, 78, 146, 0, 150)
        cc.curve_to(-78, 146, -118, 78, -122, -4)
        cc.curve_to(-126, -84, -92, -150, 0, -150)
        cc.close_path()
    blob(head, skin, 0, -10, 140, 2402)

    def hair(cc):
        cc.move_to(-126, -14)
        cc.curve_to(-150, -120, -84, -190, 6, -184)
        cc.curve_to(96, -186, 148, -118, 126, -14)
        cc.curve_to(116, -60, 104, -86, 78, -100)
        cc.curve_to(30, -84, -40, -84, -66, -112)
        cc.curve_to(-100, -92, -116, -60, -126, -14)
        cc.close_path()
    blob(hair, HAIR, 0, -120, 130, 2403)
    for m in (-1, 1):                                        # brows, eyes
        st.line(c, [(m * 66, -50 - 14 * wide), (m * 44, -58 - 16 * wide), (m * 24, -50 - 14 * wide)], 7, HAIR.base)
        st.eye(c, m * 45, -10, 13 + 5 * wide, 0.1 if blink else 1.0, look)
        st.blush(c, m * 74, 36, 17, 0.45)
    if glasses:
        for m in (-1, 1):
            c.arc(m * 45, -10, 33, 0, TAU)
            c.set_source_rgba(*hexc("#3f5560"))
            c.set_line_width(5.5)
            c.stroke()
        st.line(c, [(-12, -12), (0, -17), (12, -12)], 5.5, hexc("#3f5560"))
    st.line(c, [(-3, 16), (8, 34), (-5, 38)], 4.5, skin.dark)
    if mouth == "o":
        ellipse(c, 0, 84, 15, 19)
        c.set_source_rgba(*hexc("#7a2f2a"))
        c.fill()
    elif mouth == "flat":
        st.line(c, [(-26, 82), (-8, 78), (10, 84), (28, 79)], 5.5, hexc("#7a3a2a"))
    else:
        st.smile(c, 0, 70, 46, hexc("#7a3a2a"), 0.9)
    c.restore()


def draw_body(c, st, x, y, s, skin=SKIN):
    """Shoulders and chest under the head at (x, y): green scrubs, open white coat."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)

    def blob(path, pal, cx, cy, r, seed):
        c.new_path()
        path(c)
        c.set_source_rgba(*pal.base)
        c.fill()
        st.part(c, path, pal, cx, cy, r, seed=seed)
    blob(lambda cc: rounded_rect(cc, -48, 110, 96, 120, 30), skin, 0, 170, 60, 2410)

    def torso(cc):
        cc.move_to(-70, 196)
        cc.curve_to(-190, 220, -240, 270, -252, 760)
        cc.line_to(-252, 1500)
        cc.line_to(252, 1500)
        cc.line_to(252, 760)
        cc.curve_to(240, 270, 190, 220, 70, 196)
        cc.curve_to(40, 236, -40, 236, -70, 196)
        cc.close_path()
    blob(torso, COAT, 0, 420, 260, 2411)

    def scrub(cc):
        cc.move_to(-70, 196)
        cc.curve_to(-40, 236, 40, 236, 70, 196)
        cc.curve_to(84, 330, 70, 560, 64, 760)
        cc.line_to(64, 1500)
        cc.line_to(-64, 1500)
        cc.line_to(-64, 760)
        cc.curve_to(-70, 560, -84, 330, -70, 196)
        cc.close_path()
    blob(scrub, SCRUB, 0, 420, 120, 2412)
    c.restore()


DRESS = Palette("#e88f8a", "#f7beb6", "#bf645f", "#6e2f2c")


def draw_child(c, st, x, y, s, t, hug=0.0, scratch=0.0, blink=False, wide=0.0, mouth="smile", look=(0.0, 0.0), front=None):
    """A little girl kneeling, seen from the front; (x, y) = middle of her face. `front(c)` draws what she holds
    (world coordinates) between her body and her arms, so hug=1 wraps her arms round it: hands at about
    (x ± 400 s, y + 470 s)."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)

    def blob(path, pal, cx, cy, r, seed):
        c.new_path()
        path(c)
        c.set_source_rgba(*pal.base)
        c.fill()
        st.part(c, path, pal, cx, cy, r, seed=seed)
    for m in (-1, 1):                                        # pigtails, behind the head
        blob(lambda cc, m=m: ellipse(cc, m * 168, -40 + 6 * math.sin(t * 2 + m), 46, 70, m * 0.4), HAIR, m * 168, -40, 60, 2440 + m)
    blob(lambda cc: rounded_rect(cc, -34, 120, 68, 70, 24), SKIN, 0, 150, 40, 2442)

    def dress(cc):
        cc.move_to(-70, 176)
        cc.curve_to(-120, 186, -150, 220, -160, 300)
        cc.line_to(-230, 640)
        cc.curve_to(-120, 670, 120, 670, 230, 640)
        cc.line_to(160, 300)
        cc.curve_to(150, 220, 120, 186, 70, 176)
        cc.curve_to(40, 206, -40, 206, -70, 176)
        cc.close_path()
    blob(dress, DRESS, 0, 420, 240, 2443)
    if front:
        c.save()
        c.scale(1 / s, 1 / s)
        c.translate(-x, -y)
        front(c)
        c.restore()

    def arm(sh, hand, elbow):
        for w, col in ((50, SKIN.line), (42, SKIN.base)):
            st.line(c, [sh, elbow, hand], w, col)
        c.arc(*hand, 27, 0, TAU)
        c.set_source_rgba(*SKIN.base)
        c.fill()
        for w, col in ((58, DRESS.line), (50, DRESS.base)):  # short puffed sleeve
            st.line(c, [sh, (sh[0] + (elbow[0] - sh[0]) * 0.3, sh[1] + (elbow[1] - sh[1]) * 0.3)], w, col)
    rub = 26 * math.sin(t * 22) * scratch
    for m in (-1, 1):
        sh = (m * 128, 236)
        down = (m * 150, 520)                                 # resting on her lap
        out = (m * 400, 470)                                  # round the shoulders of a cat on each side
        hand = (down[0] + (out[0] - down[0]) * hug, down[1] + (out[1] - down[1]) * hug)
        if m == 1 and scratch > 0:                           # her right hand rubs her left forearm
            hand = (hand[0] + (-120 - hand[0]) * scratch + rub, hand[1] + (430 - hand[1]) * scratch + 0.4 * rub)
        elbow = ((sh[0] + hand[0]) / 2 + m * 60 * (1 - hug), (sh[1] + hand[1]) / 2 + 50 - 90 * hug)
        arm(sh, hand, elbow)
    c.restore()
    draw_head(c, st, x, y, s * 0.92, t, ang=0.04 * math.sin(t * 1.3), blink=blink, wide=wide, mouth=mouth, look=look, glasses=False)


def draw_hand(c, st, x, y, elbow, s=1.0, glove=None, skin=SKIN, sleeve=COAT):
    """A hand pinching something thin at (x, y); the forearm, in a sleeve, comes from the world point `elbow`."""
    ex, ey = elbow
    ang = math.atan2(ey - y, ex - x) - math.pi / 2           # local +y runs down the forearm
    L = math.hypot(ex - x, ey - y) / s
    pal = glove or skin
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)

    def arm(cc):
        cc.move_to(-40, 92)
        cc.line_to(40, 92)
        cc.line_to(58, max(150, L))
        cc.line_to(-58, max(150, L))
        cc.close_path()
    palm = [lambda cc: ellipse(cc, 4, 58, 37, 42), lambda cc: rounded_rect(cc, -26, 70, 54, 46, 16)]
    fingers = [(-20, 18, 11, 30, -0.25), (20, 14, 11, 31, 0.28), (33, 30, 11, 27, 0.45)]
    paths = palm + [(lambda cc, f=f: ellipse(cc, *f)) for f in fingers]
    for p in paths:
        c.new_path()
        p(c)
        c.set_source_rgba(*pal.base)
        c.fill()
    st.silhouette(c, paths, pal, 0, 50, 46, seed=2430)
    st.line(c, [(12, 34), (16, 50)], 3, pal.dark, 0.7)
    c.new_path()
    arm(c)
    c.set_source_rgba(*sleeve.base)
    c.fill()
    st.part(c, arm, sleeve, 0, 200, 120, seed=2431)
    c.restore()
