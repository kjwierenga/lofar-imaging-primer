"""How LOFAR makes an image: a short Manim animation.

Render:  ../.venv/bin/manim -qh lofar_imaging.py LofarImaging
No LaTeX is needed. All text uses Text(), not Tex().
"""
import numpy as np
from manim import *

import sim

config.background_color = "#0f1318"
Text.set_default(font="Noto Sans")

SKYC = YELLOW_C
STC = BLUE_C
REMC = ORANGE
ACC = TEAL_C
DIM = GREY_B


def T(s, size=28, color=WHITE, **kw):
    return Text(s, font_size=size, color=color, **kw)


def set_img(m, rgb):
    """Put a new RGB array into an ImageMobject."""
    m.pixel_array = np.dstack([rgb, np.full(rgb.shape[:2], 255, np.uint8)])


def img(rgb, height):
    m = ImageMobject(rgb)
    m.set_resampling_algorithm(RESAMPLING_ALGORITHMS["linear"])
    m.height = height
    return m


def pixel_img(rgb, height):
    m = ImageMobject(rgb)
    m.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
    m.height = height
    return m


def frame_for(m, color=GREY_C):
    return SurroundingRectangle(m, buff=0, color=color, stroke_width=1.5)


class LofarImaging(Scene):
    # ------------------------------------------------------------ helpers
    def cap(self, text, wait=0.0):
        new = T(text, 25, GREY_A, line_spacing=0.9).to_edge(DOWN, buff=0.35)
        if new.width > 12.8:
            new.set_width(12.8)
        if getattr(self, "_cap", None) is not None:
            self.play(FadeOut(self._cap, shift=DOWN * 0.1), FadeIn(new, shift=UP * 0.1), run_time=0.6)
        else:
            self.play(FadeIn(new, shift=UP * 0.1), run_time=0.6)
        self._cap = new
        if wait:
            self.wait(wait)

    def clear_cap(self):
        if getattr(self, "_cap", None) is not None:
            self.play(FadeOut(self._cap), run_time=0.4)
            self._cap = None

    def heading(self, num, text):
        h = VGroup(T(num, 22, ACC), T(text, 36, WHITE)).arrange(RIGHT, buff=0.25, aligned_edge=DOWN)
        h.to_corner(UL, buff=0.45)
        return h

    # ------------------------------------------------------------ main
    def construct(self):
        self.s_title()
        self.s_resolution()
        self.s_visibility()
        self.s_uv()
        self.s_prepare()
        self.s_image()
        self.s_clean()
        self.s_loop_and_summary()

    # ------------------------------------------------------------ 0. title
    def s_title(self):
        t = T("How LOFAR makes an image", 54, WHITE)
        s = T("from antenna signals to a picture of the sky", 28, GREY_B).next_to(t, DOWN, buff=0.35)
        self.play(Write(t, run_time=1.4), FadeIn(s, shift=UP * 0.2, run_time=1.2))
        self.wait(1.2)
        self.play(FadeOut(t), FadeOut(s))

    # ------------------------------------------------------------ 1. why many stations
    def s_resolution(self):
        h = self.heading("1", "One big telescope, made of many small ones")
        self.play(FadeIn(h, shift=RIGHT * 0.2))

        f = T("resolution  ≈  wavelength / diameter", 36).shift(UP * 1.6)
        self.play(Write(f), run_time=1.5)
        n = VGroup(T("λ = 2 m   (LOFAR HBA, 150 MHz)", 28, GREY_A),
                   T("1 arcsecond needs a dish of about 400 km", 30, SKYC)).arrange(DOWN, buff=0.25).next_to(f, DOWN, buff=0.5)
        self.play(FadeIn(n[0]))
        self.play(FadeIn(n[1], shift=UP * 0.15))
        self.wait(1.5)

        dish = DashedVMobject(Circle(radius=1.75, color=SKYC, stroke_width=3), num_dashes=40)
        dish.shift(DOWN * 0.45)
        lab = T("400 km dish?", 24, SKYC).move_to(dish.get_center())
        self.play(FadeOut(f), FadeOut(n), Create(dish), FadeIn(lab))
        self.wait(0.6)

        st = sim.stations()
        far = np.array([[-17, 11], [20, 3], [-6, -20], [12, 19], [-21, -8], [23, -14]])
        dots = VGroup()
        c = dish.get_center()
        for x, y in st:
            dots.add(Dot(c + np.array([x, y, 0]) * 0.14, radius=0.05, color=STC if np.hypot(x, y) < 2.5 else REMC))
        for x, y in far:
            dots.add(Dot(c + np.array([x, y, 0]) * 0.115, radius=0.05, color=REMC))
        self.play(FadeOut(lab), LaggedStart(*[FadeIn(d, scale=2) for d in dots], lag_ratio=0.03), run_time=2.5)
        self.cap("LOFAR has stations in the Netherlands and in other European countries.\n"
                 "Each station is a small telescope. Together they work like one large telescope with holes.", 3.0)
        self.wait(1.0)

        self._stations_group = dots
        self.play(FadeOut(dish), FadeOut(h), FadeOut(dots))
        self.clear_cap()

    # ------------------------------------------------------------ 2. visibility
    def s_visibility(self):
        h = self.heading("2", "Two stations make one number")
        self.play(FadeIn(h, shift=RIGHT * 0.2))

        A = Dot(np.array([-5.3, -1.6, 0]), color=STC, radius=0.1)
        B = Dot(np.array([-3.0, -2.1, 0]), color=STC, radius=0.1)
        base = Line(A.get_center(), B.get_center(), color=STC, stroke_width=2)
        la = T("station 1", 18, STC).next_to(A, LEFT, buff=0.15)
        lb = T("station 2", 18, STC).next_to(B, DOWN, buff=0.15)
        self.play(FadeIn(A), FadeIn(B), FadeIn(la), FadeIn(lb), Create(base))

        alpha = ValueTracker(np.radians(75))     # direction of the source on the sky
        ph = ValueTracker(0)                     # wave phase, makes the waves move
        lam = 1.0

        def s_vec():
            a = alpha.get_value()
            return np.array([np.cos(a), np.sin(a), 0])

        def fronts():
            s = s_vec()
            perp = np.array([-s[1], s[0], 0])
            g = VGroup()
            centre = np.array([-4.1, -0.9, 0])
            for n in range(-7, 8):
                off = (n - ph.get_value() % 1) * lam * 0.9
                p0 = centre + s * off + s * 1.2
                if abs(off) < 2.8:
                    g.add(Line(p0 - perp * 1.3, p0 + perp * 1.3, stroke_width=2, color=SKYC, stroke_opacity=0.55))
            return g

        wf = always_redraw(fronts)
        src = always_redraw(lambda: Dot(np.array([-4.1, -0.9, 0]) + s_vec() * 3.5, color=SKYC, radius=0.12).set_z_index(3))
        srcl = always_redraw(lambda: T("source", 18, SKYC).next_to(src, UR, buff=0.1))
        self.add(wf)
        self.play(FadeIn(src), FadeIn(srcl))
        self.play(ph.animate.set_value(2.0), run_time=2.0, rate_func=linear)

        def delay_phase():
            b = B.get_center() - A.get_center()
            return 2 * np.pi * np.dot(b, s_vec()) / (lam * 0.9)

        # signals
        t0 = ValueTracker(0)
        ax1 = np.array([-0.3, 1.7, 0])
        ax2 = np.array([-0.3, 0.2, 0])

        def wave(origin, extra):
            return always_redraw(lambda: FunctionGraph(
                lambda x: 0.45 * np.sin(2 * np.pi * x / 1.6 - 2 * np.pi * t0.get_value() + extra()),
                x_range=[0, 3.5], color=ACC, stroke_width=3).shift(origin))
        w1 = wave(ax1, lambda: 0.0)
        w2 = wave(ax2, lambda: delay_phase())
        l1 = T("signal 1", 20, GREY_B).next_to(ax1 + np.array([0, 0.7, 0]), RIGHT, buff=0).shift(LEFT * 0.1)
        l2 = T("signal 2: the same wave, but later", 20, GREY_B).next_to(ax2 + np.array([0, -0.7, 0]), RIGHT, buff=0).shift(LEFT * 0.1)
        self.play(FadeIn(w1), FadeIn(w2), FadeIn(l1), FadeIn(l2))
        self.play(t0.animate.set_value(1.5), ph.animate.set_value(3.5), run_time=2.0, rate_func=linear)

        self.cap("A wave from the sky reaches station 2 a little later than station 1.\n"
                 "The correlator multiplies the two signals and averages the result.", 2.0)

        # complex plane
        plane = NumberPlane(x_range=[-1.5, 1.5, 1], y_range=[-1.5, 1.5, 1], x_length=2.6, y_length=2.6,
                            background_line_style={"stroke_opacity": 0.25, "stroke_color": GREY_C},
                            axis_config={"stroke_color": GREY_B, "stroke_width": 1.5}).move_to(np.array([5.2, 0.4, 0]))
        pl = T("visibility", 22, WHITE).next_to(plane, UP, buff=0.15)
        arrow = always_redraw(lambda: Arrow(plane.get_origin(),
                                            plane.c2p(np.cos(-delay_phase()), np.sin(-delay_phase())),
                                            buff=0, color=YELLOW, stroke_width=5, max_tip_length_to_length_ratio=0.25))
        self.play(FadeIn(plane), FadeIn(pl), FadeIn(arrow))
        self.cap("The result is one complex number: a visibility.\n"
                 "Its angle is the delay. Its length is how much signal there is.", 0.5)
        self.play(alpha.animate.set_value(np.radians(35)), ph.animate.set_value(5.0), t0.animate.set_value(3.0),
                  run_time=4.0, rate_func=smooth)
        self.play(alpha.animate.set_value(np.radians(110)), ph.animate.set_value(7.0), t0.animate.set_value(4.5),
                  run_time=3.5, rate_func=smooth)
        self.wait(0.3)

        self.remove(wf, w1, w2, arrow)
        self.play(*[FadeOut(m) for m in [A, B, base, la, lb, src, srcl, l1, l2, plane, pl]])
        self.clear_cap()

        # ---- fringes
        sky_c = np.array([-3.2, 0.1, 0])
        side = 4.4
        box = Square(side_length=side, color=GREY_C, stroke_width=1.5).move_to(sky_c)
        sky_l = T("the sky", 22, GREY_B).next_to(box, UP, buff=0.12)
        srcs = [(-0.22, 0.18, 1.0), (0.2, -0.12, 0.7), (0.05, 0.3, 0.5)]   # l, m in sky widths, flux

        u = ValueTracker(0.6)
        v = ValueTracker(0.0)
        n = 96
        yy, xx = np.mgrid[0:n, 0:n]
        L = (xx / (n - 1) - 0.5)
        M = -(yy / (n - 1) - 0.5)

        def fringe_rgb():
            c = np.cos(2 * np.pi * (u.get_value() * L + v.get_value() * M))
            a = (c + 1) / 2
            r = 18 + a * 40
            g = 26 + a * 170
            b = 38 + a * 160
            return np.dstack([r, g, b]).astype(np.uint8)
        fr = ImageMobject(fringe_rgb())
        fr.set_resampling_algorithm(RESAMPLING_ALGORITHMS["linear"])
        fr.height = side
        fr.move_to(sky_c)
        fr.add_updater(lambda m: set_img(m, fringe_rgb()))
        dots = always_redraw(lambda: VGroup(*[Dot(sky_c + np.array([l, m, 0]) * side, radius=0.05 + 0.07 * s, color=SKYC) for l, m, s in srcs]))
        self.play(FadeIn(fr), Create(box), FadeIn(sky_l))
        self.add(dots)
        self.bring_to_front(dots)

        def vis():
            z = sum(s * np.exp(-2j * np.pi * (u.get_value() * l + v.get_value() * m)) for l, m, s in srcs)
            return z

        plane = NumberPlane(x_range=[-2.4, 2.4, 1], y_range=[-2.4, 2.4, 1], x_length=3.6, y_length=3.6,
                            background_line_style={"stroke_opacity": 0.25, "stroke_color": GREY_C},
                            axis_config={"stroke_color": GREY_B, "stroke_width": 1.5}).move_to(np.array([3.2, 0.5, 0]))
        pl = T("visibility", 22).next_to(plane, UP, buff=0.12)
        arrow = always_redraw(lambda: Arrow(plane.get_origin(), plane.c2p(vis().real, vis().imag), buff=0,
                                            color=YELLOW, stroke_width=5, max_tip_length_to_length_ratio=0.2))
        uvp = NumberPlane(x_range=[-8, 8, 4], y_range=[-8, 8, 4], x_length=1.9, y_length=1.9,
                          background_line_style={"stroke_opacity": 0.2, "stroke_color": GREY_C},
                          axis_config={"stroke_color": GREY_B, "stroke_width": 1}).move_to(np.array([5.9, -2.0, 0]))
        uvl = T("baseline (u,v)", 18, STC).next_to(uvp, UP, buff=0.08)
        uvd = always_redraw(lambda: Dot(uvp.c2p(u.get_value(), v.get_value()), color=STC, radius=0.07))
        uvd2 = always_redraw(lambda: Dot(uvp.c2p(-u.get_value(), -v.get_value()), color=STC, radius=0.07, fill_opacity=0.4))
        self.play(FadeIn(plane), FadeIn(pl), FadeIn(arrow), FadeIn(uvp), FadeIn(uvl), FadeIn(uvd), FadeIn(uvd2))
        self.cap("Each baseline sees the sky through a pattern of stripes.\n"
                 "The visibility says how well the sky matches the stripes.", 1.5)
        self.play(u.animate.set_value(1.6), run_time=2.0)
        self.play(u.animate.set_value(5.0), run_time=2.5)
        self.cap("A longer baseline gives finer stripes. It sees smaller details.", 0.2)
        self.play(u.animate.set_value(0.4), run_time=2.2)
        self.cap("A baseline that points in another direction gives stripes in that direction.", 0.2)
        self.play(u.animate.set_value(2.6), v.animate.set_value(2.6), run_time=2.0)
        self.play(u.animate.set_value(-2.6), v.animate.set_value(2.6), run_time=2.0)
        self.play(u.animate.set_value(0.0), v.animate.set_value(3.4), run_time=1.6)
        self.cap("Each visibility is one Fourier component of the sky.", 2.0)

        fr.clear_updaters()
        self.remove(dots, arrow, uvd, uvd2)
        self.play(*[FadeOut(m) for m in [fr, box, sky_l, plane, pl, uvp, uvl, h]])
        self.clear_cap()

    # ------------------------------------------------------------ 3. (u,v) plane
    def s_uv(self):
        h = self.heading("3", "The Earth turns and fills the (u,v) plane")
        self.play(FadeIn(h, shift=RIGHT * 0.2))
        steps = 48
        samples = sim.sample_cells(hours=8.0, dec=50.0, bw=0.0, steps=steps)
        k = 7.5   # keep the plane square on screen
        cover_all = [None] * steps
        acc = np.zeros((sim.N, sim.N))

        def render(i):
            nonlocal acc
            ku, kv = samples[i]
            cur = np.zeros_like(acc)
            np.add.at(cur, (kv + sim.H, ku + sim.H), 1)
            rgb = sim.colour(np.where(acc > 0, 0.45, 0.0), 0, 1)
            rgb[::-1][cur > 0] = [255, 255, 255]
            return rgb

        accs = []
        for i in range(steps):
            ku, kv = samples[i]
            np.add.at(acc, (kv + sim.H, ku + sim.H), 1)
            accs.append(acc.copy())

        def frame_rgb(i):
            a = accs[i]
            prev = accs[i - 1] if i > 0 else np.zeros_like(a)
            cur = (a - prev) > 0
            rgb = sim.colour(np.where(a > 0, 0.3, 0.0), 0, 1)
            rgb[::-1][cur] = [255, 255, 255]
            return rgb

        uvimg = pixel_img(frame_rgb(0), 5.2).move_to(np.array([2.6, -0.1, 0]))
        fr = frame_for(uvimg)
        uvl = T("(u,v) plane", 24, WHITE).next_to(uvimg, UP, buff=0.12)
        axl = T("u", 20, GREY_B).next_to(uvimg, RIGHT, buff=0.1).shift(DOWN * 0.0)
        axv = T("v", 20, GREY_B).next_to(uvimg, UP, buff=0.1).shift(RIGHT * 2.8)
        st = sim.stations()
        stg = VGroup(*[Dot(np.array([-4.8, -0.2, 0]) + np.array([x, y, 0]) * 0.22, radius=0.045,
                           color=STC if np.hypot(x, y) < 2.5 else REMC) for x, y in st])
        stl = T("stations", 22, GREY_B).next_to(stg, UP, buff=0.35).align_to(uvl, UP)
        self.play(FadeIn(uvimg), Create(fr), FadeIn(uvl), FadeIn(stg), FadeIn(stl))
        self.cap("Each pair of stations gives one point in the (u,v) plane. 38 stations give 703 pairs.", 1.5)
        idx = ValueTracker(0)
        uvimg.add_updater(lambda m: set_img(m, frame_rgb(int(round(idx.get_value())))))
        hrs = T("", 22, ACC)

        def hours_label():
            return T(f"observing time: {idx.get_value() / (steps - 1) * 8:0.1f} h", 24, ACC).next_to(fr, DOWN, buff=0.15)
        hl = always_redraw(hours_label)
        self.add(hl)
        self.cap("The Earth turns. Each baseline seen from the source changes. Each point draws an arc.", 0)
        self.play(idx.animate.set_value(steps - 1), run_time=9.0, rate_func=linear)
        uvimg.clear_updaters()
        self.cap("More arcs mean more Fourier components of the sky. The holes between the arcs remain.", 2.5)
        self.remove(hl)
        self.play(*[FadeOut(m) for m in [uvimg, fr, uvl, stg, stl, h]])
        self.clear_cap()

    # ------------------------------------------------------------ 4. prepare data
    def s_prepare(self):
        h = self.heading("4", "Before imaging: flag and calibrate")
        self.play(FadeIn(h, shift=RIGHT * 0.2))
        rng = np.random.default_rng(3)

        # RFI flagging: a time-frequency picture with bad stripes
        W, Hh = 48, 32
        data = rng.normal(0, 0.12, (Hh, W)) + 0.35
        bad = np.zeros((Hh, W), bool)
        data[9, :] += 2.2
        bad[9, :] = True
        data[20, 14:30] += 1.7
        bad[20, 14:30] = True
        data[:, 38] += 1.3
        bad[:, 38] = True
        rgb = sim.colour(data[::-1], 0, 2.4)
        p = pixel_img(rgb, 3.0).move_to(np.array([-3.6, 0.5, 0]))
        pf = frame_for(p)
        pt = T("visibilities: time vs. frequency", 20, GREY_B).next_to(p, UP, buff=0.12)
        self.play(FadeIn(p), Create(pf), FadeIn(pt))
        self.cap("Radio and TV transmitters add bad data. This is RFI. AOFlagger finds it and marks it.", 1.2)
        rgb2 = rgb.copy()
        flag = np.stack([bad[::-1]] * 3, -1)
        rgb2[bad[::-1]] = [20, 20, 20]
        p2 = pixel_img(rgb2, 3.0).move_to(p)
        self.play(FadeIn(p2, run_time=1.2))
        self.remove(p)
        ft = T("flagged data are ignored", 20, ACC).next_to(p, DOWN, buff=0.12)
        self.play(FadeIn(ft))

        # calibration: scattered phase arrows get aligned
        plane = NumberPlane(x_range=[-1.5, 1.5, 1], y_range=[-1.5, 1.5, 1], x_length=3.0, y_length=3.0,
                            background_line_style={"stroke_opacity": 0.25, "stroke_color": GREY_C},
                            axis_config={"stroke_color": GREY_B, "stroke_width": 1.5}).move_to(np.array([3.6, 0.5, 0]))
        pt2 = T("one baseline, one source", 20, GREY_B).next_to(plane, UP, buff=0.12)
        err = rng.normal(0, 0.9, 8)
        arrows = VGroup(*[Arrow(plane.get_origin(), plane.c2p(1.1 * np.cos(0.5 + e), 1.1 * np.sin(0.5 + e)), buff=0,
                                color=ORANGE, stroke_width=4, max_tip_length_to_length_ratio=0.2) for e in err])
        self.play(FadeIn(plane), FadeIn(pt2))
        self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.1))
        self.cap("The instrument and the ionosphere change the phases. Calibration removes these errors.", 1.5)
        good = VGroup(*[Arrow(plane.get_origin(), plane.c2p(1.1 * np.cos(0.5), 1.1 * np.sin(0.5)), buff=0,
                              color=YELLOW, stroke_width=4, max_tip_length_to_length_ratio=0.2) for _ in err])
        self.play(Transform(arrows, good), run_time=2.0)
        self.wait(1.5)
        self.play(*[FadeOut(m) for m in [p2, pf, pt, ft, plane, pt2, arrows, h]])
        self.clear_cap()

    # ------------------------------------------------------------ 5. grid + FFT
    def s_image(self):
        h = self.heading("5", "Grid, then Fourier transform")
        self.play(FadeIn(h, shift=RIGHT * 0.2))
        samples = sim.sample_cells(hours=4.0, dec=50.0, bw=24.0)
        cnt = sim.coverage(samples)
        dirty, beam = sim.dirty_and_beam(cnt)
        self.dirty, self.beam = dirty, beam
        true = sim.truth()
        self.true = true
        ms = max(dirty.max(), 1e-9)

        rgb_uv = sim.colour(np.where(cnt > 0, 0.55, 0.0), 0, 1)
        uvi = pixel_img(rgb_uv, 3.6).move_to(np.array([-4.0, 0.3, 0]))
        uvf = frame_for(uvi)
        uvt = T("(u,v) plane, on a regular grid", 20, GREY_B).next_to(uvi, UP, buff=0.12)
        dimg = img(sim.colour(dirty, -0.05 * ms, ms, 0.75), 3.6).move_to(np.array([4.0, 0.3, 0]))
        dfr = frame_for(dimg)
        dtl = T("dirty image", 20, GREY_B).next_to(dimg, UP, buff=0.12)
        arr = Arrow(np.array([-1.7, 0.3, 0]), np.array([1.7, 0.3, 0]), buff=0, color=WHITE, stroke_width=5)
        fl = T("inverse Fourier transform", 22, WHITE).next_to(arr, UP, buff=0.12)
        self.play(FadeIn(uvi), Create(uvf), FadeIn(uvt))
        self.cap("The Fourier transform needs a regular grid. So each visibility goes into a grid cell, with a weight.", 2.0)
        self.play(GrowArrow(arr), FadeIn(fl))
        self.play(FadeIn(dimg), Create(dfr), FadeIn(dtl), run_time=1.5)
        self.cap("The inverse Fourier transform of the gridded visibilities gives the dirty image.", 2.5)

        # sky * beam = dirty
        self.play(*[FadeOut(m) for m in [uvi, uvf, uvt, arr, fl, dimg, dfr, dtl]])
        sz = 2.9
        ti = img(sim.colour(true, 0, true.max(), 0.5), sz).move_to(np.array([-4.6, 0.3, 0]))
        bi = img(sim.colour(beam, -0.15, 0.5), sz).move_to(np.array([-0.2, 0.3, 0]))
        di = img(sim.colour(dirty, -0.05 * ms, ms, 0.75), sz).move_to(np.array([4.2, 0.3, 0]))
        frs = VGroup(frame_for(ti), frame_for(bi), frame_for(di))
        t1 = T("true sky", 20, GREY_B).next_to(ti, UP, buff=0.12)
        t2 = T("dirty beam", 20, GREY_B).next_to(bi, UP, buff=0.12)
        t3 = T("dirty image", 20, GREY_B).next_to(di, UP, buff=0.12)
        conv = T("∗", 48).move_to((ti.get_right() + bi.get_left()) / 2)
        eq = T("=", 48).move_to((bi.get_right() + di.get_left()) / 2)
        self.play(FadeIn(ti), FadeIn(t1), FadeIn(frs[0]))
        self.play(FadeIn(conv), FadeIn(bi), FadeIn(t2), FadeIn(frs[1]))
        self.play(FadeIn(eq), FadeIn(di), FadeIn(t3), FadeIn(frs[2]))
        self.cap("The same transform of the grid cells gives the dirty beam.\n"
                 "The dirty image is the true sky convolved with the dirty beam. Gaps in the grid make side lobes.", 4.0)
        self.keep = (ti, bi, di, frs, t1, t2, t3, conv, eq, h)
        self.ms = ms

    # ------------------------------------------------------------ 6. CLEAN
    def s_clean(self):
        ti, bi, di, frs, t1, t2, t3, conv, eq, h = self.keep
        ms = self.ms
        self.play(*[FadeOut(m) for m in [ti, bi, frs, t1, t2, t3, conv, eq]], FadeOut(h), FadeOut(di), FadeOut(self._cap))
        self._cap = None
        h = self.heading("6", "CLEAN removes the beam")
        self.play(FadeIn(h, shift=RIGHT * 0.2))

        checkpoints = [0, 1, 2, 3, 6, 12, 25, 50, 100, 200, 400]
        snaps, peaks = sim.clean_run(self.dirty, self.beam, checkpoints)
        fwhm = sim.beam_fwhm(self.beam)

        def res_rgb(i):
            return sim.colour(snaps[i][0], -0.05 * ms, ms, 0.75)

        def mod_rgb(i):
            m = snaps[i][1]
            return sim.colour(m, 0, ms * 0.6, 0.6)
        size = 4.3
        left = img(res_rgb(0), size).move_to(np.array([-3.4, -0.1, 0]))
        right = img(mod_rgb(0), size).move_to(np.array([3.4, -0.1, 0]))
        lf, rf = frame_for(left), frame_for(right)
        lt = T("residual image", 22, GREY_B).next_to(left, UP, buff=0.12)
        rt = T("model: list of point sources", 22, GREY_B).next_to(right, UP, buff=0.12)
        self.play(FadeIn(left), Create(lf), FadeIn(lt), FadeIn(right), Create(rf), FadeIn(rt))

        def pos(px, py):
            return left.get_center() + np.array([(px - sim.N / 2) / sim.N * size, -(py - sim.N / 2) / sim.N * size, 0])
        px, py = peaks[0]
        ring = Circle(radius=0.22, color=WHITE, stroke_width=3).move_to(pos(px, py))
        self.cap("1. Find the brightest pixel.", 0)
        self.play(Create(ring))
        self.cap("2. Subtract a small part of the dirty beam at that pixel. 3. Save it as a model component.", 0)

        def morph(a, b, run):
            self.play(UpdateFromAlphaFunc(left, lambda m, al: set_img(m, ((1 - al) * res_rgb(a) + al * res_rgb(b)).astype(np.uint8))),
                      UpdateFromAlphaFunc(right, lambda m, al: set_img(m, ((1 - al) * mod_rgb(a) + al * mod_rgb(b)).astype(np.uint8))),
                      run_time=run)
        morph(0, 1, 1.0)
        morph(1, 3, 0.9)
        self.cap("Repeat many times. The side lobes go. The model grows.", 0)
        self.play(FadeOut(ring), run_time=0.3)
        last = 3
        for c, run in [(6, 0.8), (12, 0.8), (25, 0.9), (50, 0.9), (100, 1.0), (200, 1.0), (400, 1.0)]:
            morph(last, c, run)
            last = c
        self.wait(0.8)

        # restore
        restored = sim.restore(snaps[400][1], snaps[400][0], fwhm)
        rest_rgb = sim.colour(restored, -0.05 * ms, ms, 0.75)
        self.cap("Finally, replace each component with a small Gaussian, the clean beam. Add the residual.", 0)
        left2 = img(rest_rgb, size).move_to(np.array([0, -0.1, 0]))
        lf2 = frame_for(left2)
        t_out = T("clean image", 22, GREY_B).next_to(left2, UP, buff=0.12)
        self.play(FadeOut(right), FadeOut(rf), FadeOut(rt), FadeOut(lt),
                  left.animate.move_to(np.array([0, -0.1, 0])), lf.animate.move_to(np.array([0, -0.1, 0])), run_time=1.0)
        self.play(FadeIn(left2, run_time=1.5), FadeIn(t_out))
        self.remove(left, lf)
        self.add(lf2)
        self.wait(2.0)
        self.final_img = (left2, lf2, t_out, h)

    # ------------------------------------------------------------ 7. self-cal and summary
    def s_loop_and_summary(self):
        left2, lf2, t_out, h = self.final_img
        self.play(*[FadeOut(m) for m in [lf2, t_out, h]], left2.animate.scale(0.55).move_to(np.array([0, -1.7, 0])), run_time=1.0)
        self.clear_cap()
        h2 = self.heading("7", "Repeat: self-calibration")
        self.play(FadeIn(h2))

        def box(text, pos, col):
            r = RoundedRectangle(corner_radius=0.12, width=2.7, height=0.8, color=col, stroke_width=2.5).move_to(pos)
            return VGroup(r, T(text, 22, WHITE).move_to(r))
        b1 = box("calibrate", np.array([-3.6, 1.0, 0]), ORANGE)
        b2 = box("image + CLEAN", np.array([0.0, 1.0, 0]), ACC)
        b3 = box("sky model", np.array([3.6, 1.0, 0]), SKYC)
        a1 = Arrow(b1.get_right(), b2.get_left(), buff=0.1, color=GREY_B)
        a2 = Arrow(b2.get_right(), b3.get_left(), buff=0.1, color=GREY_B)
        a3 = CurvedArrow(b3.get_top() + UP * 0.05, b1.get_top() + UP * 0.05, angle=TAU / 4.5, color=GREY_B)
        self.play(FadeIn(b1), FadeIn(b2), FadeIn(b3))
        self.play(GrowArrow(a1), GrowArrow(a2), Create(a3))
        self.cap("The CLEAN model is a better sky model than the first one. Use it to calibrate again. Repeat.", 3.5)
        self.play(*[FadeOut(m) for m in [b1, b2, b3, a1, a2, a3, h2, left2]])
        self.clear_cap()

        # summary
        names = ["visibilities", "flag RFI", "calibrate", "grid", "FFT", "CLEAN", "image"]
        cols = [STC, ORANGE, ORANGE, ACC, ACC, ACC, SKYC]
        boxes = VGroup()
        for n, c in zip(names, cols):
            r = RoundedRectangle(corner_radius=0.1, width=1.62, height=0.7, color=c, stroke_width=2.5)
            boxes.add(VGroup(r, T(n, 17, WHITE).move_to(r)))
        boxes.arrange(RIGHT, buff=0.32).move_to(UP * 0.8)
        arrows = VGroup(*[Arrow(boxes[i].get_right(), boxes[i + 1].get_left(), buff=0.03, color=GREY_B, stroke_width=3,
                                max_tip_length_to_length_ratio=0.5) for i in range(len(boxes) - 1)])
        self.play(LaggedStart(*[FadeIn(b, shift=RIGHT * 0.2) for b in boxes], lag_ratio=0.25), run_time=3.0)
        self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.1), run_time=1.0)
        fin = T("Many stations. Fourier transforms. Careful calibration.", 30, WHITE).shift(DOWN * 1.2)
        self.play(FadeIn(fin, shift=UP * 0.2))
        self.wait(3.0)
        self.play(*[FadeOut(m) for m in [boxes, arrows, fin]])
        self.wait(0.5)
