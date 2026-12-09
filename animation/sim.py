"""Small numerical model of LOFAR-like imaging. Used by the animation to draw real data."""
import numpy as np

N = 128                  # image and grid size in pixels
H = N // 2
PIX = 5.0                # pixel size in arcsec
C = 299792458.0
ARC = 206264.806
DU = ARC / (N * PIX)     # size of one (u,v) cell in wavelengths
LAT = np.radians(52.9)

# Sky model: (x arcsec, y arcsec, flux Jy, size arcsec; 0 = point source)
SKY = [(0, 0, 1.0, 0), (-120, 18, 12, 26), (135, -12, 9, 22),
       (-240, -190, 1.5, 0), (210, 215, 0.8, 0), (-60, 230, 0.5, 0)]


def stations():
    """24 core and 14 remote stations in km. The layout is made up."""
    rng = np.random.default_rng(7)
    pts = []
    while len(pts) < 24:
        x, y = rng.normal(0, 0.75, 2)
        if np.hypot(x, y) < 2.2:
            pts.append((x, y))
    for i in range(14):
        a = i * 2.399963 + 0.4
        d = 3.5 + 12.5 * (i / 13) ** 1.15 * (0.9 + 0.2 * rng.random())
        pts.append((d * np.cos(a), d * np.sin(a)))
    return np.array(pts)


def baselines(st):
    i, j = np.triu_indices(len(st), 1)
    return (st[j] - st[i]) * 1000.0          # east, north in metres


def uv_cells(bl, hour_angle, dec_deg, freqs):
    """(u,v) in grid cells for one hour angle (radians). Returns arrays of shape (nbase, nfreq)."""
    sd, cd = np.sin(np.radians(dec_deg)), np.cos(np.radians(dec_deg))
    sH, cH = np.sin(hour_angle), np.cos(hour_angle)
    X, Y, Z = -bl[:, 1] * np.sin(LAT), bl[:, 0], bl[:, 1] * np.cos(LAT)
    u = sH * X + cH * Y
    v = -sd * cH * X + sd * sH * Y + cd * Z
    k = np.asarray(freqs)[None, :] / C / DU
    return u[:, None] * k, v[:, None] * k


def sample_cells(hours=4.0, dec=50.0, bw=24.0, steps=48, nf=6):
    """Return a list (one item per time step) of integer (ku, kv) arrays, conjugates included."""
    bl = baselines(stations())
    freqs = 144e6 + (np.linspace(-0.5, 0.5, nf) * bw * 1e6 if bw > 0 else np.zeros(1))
    out = []
    for t in range(steps):
        ha = (t / (steps - 1) - 0.5) * hours * 15 * np.pi / 180
        u, v = uv_cells(bl, ha, dec, freqs)
        ku, kv = np.rint(u.ravel()).astype(int), np.rint(v.ravel()).astype(int)
        ok = (np.abs(ku) < H) & (np.abs(kv) < H) & ((ku != 0) | (kv != 0))
        ku, kv = ku[ok], kv[ok]
        out.append((np.concatenate([ku, -ku]), np.concatenate([kv, -kv])))
    return out


def coverage(samples):
    c = np.zeros((N, N))
    for ku, kv in samples:
        np.add.at(c, (kv + H, ku + H), 1)
    return c


def truth():
    y, x = np.mgrid[0:N, 0:N]
    img = np.zeros((N, N))
    for sx, sy, s, sg in SKY:
        sp = np.hypot(sg / PIX, 0.9)
        cx, cy = H + sx / PIX, H + sy / PIX
        img += s / (2 * np.pi * sp ** 2) * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * sp ** 2))
    return img


def model_vis(ku, kv):
    v = np.zeros(ku.shape, complex)
    q2 = ku ** 2 + kv ** 2
    for sx, sy, s, sg in SKY:
        g = 2 * np.pi ** 2 * (sg / PIX) ** 2 / N ** 2
        v += s * np.exp(-g * q2) * np.exp(-2j * np.pi * (ku * sx / PIX + kv * sy / PIX) / N)
    return v


def to_image(grid):
    """Inverse FFT of a centred (u,v) grid to a centred image."""
    return np.fft.fftshift(np.fft.ifft2(np.fft.ifftshift(grid))) * N * N


def dirty_and_beam(cnt):
    ku, kv = np.meshgrid(np.arange(N) - H, np.arange(N) - H)
    vis = model_vis(ku.astype(float), kv.astype(float)) * (cnt > 0)
    w = (cnt > 0).astype(float)                  # uniform weights: one unit per occupied cell
    sw = w.sum()
    return (to_image(vis).real / sw), (to_image(w).real / sw)


def beam_fwhm(beam):
    seen = np.zeros_like(beam, bool)
    stack = [(H, H)]
    seen[H, H] = True
    area = 0
    while stack:
        y, x = stack.pop()
        area += 1
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < N and 0 <= xx < N and not seen[yy, xx] and beam[yy, xx] >= 0.5:
                seen[yy, xx] = True
                stack.append((yy, xx))
    return max(1.5, 2 * np.sqrt(area / np.pi))


def clean_run(dirty, beam, checkpoints, gain=0.15):
    """Hogbom CLEAN. Returns {iteration: (residual, model)} and the first peaks."""
    res, model = dirty.copy(), np.zeros_like(dirty)
    snaps, peaks = {}, []
    for it in range(max(checkpoints) + 1):
        if it in checkpoints:
            snaps[it] = (res.copy(), model.copy())
        py, px = np.unravel_index(np.argmax(np.abs(res)), res.shape)
        amt = gain * res[py, px]
        if len(peaks) < 6:
            peaks.append((px, py))
        model[py, px] += amt
        y0, x0 = py - H, px - H                       # shift the beam to the peak
        ys, xs = slice(max(0, y0), min(N, N + y0)), slice(max(0, x0), min(N, N + x0))
        bys, bxs = slice(max(0, -y0), min(N, N - y0)), slice(max(0, -x0), min(N, N - x0))
        res[ys, xs] -= amt * beam[bys, bxs]
    return snaps, peaks


def restore(model, residual, fwhm):
    sg = fwhm / 2.3548
    y, x = np.mgrid[0:N, 0:N]
    g = np.exp(-((x - H) ** 2 + (y - H) ** 2) / (2 * sg ** 2))
    conv = np.fft.fftshift(np.fft.ifft2(np.fft.fft2(np.fft.ifftshift(model)) * np.fft.fft2(np.fft.ifftshift(g)))).real
    return conv + residual


_STOPS = np.array([[0, 0, 4], [40, 11, 84], [101, 21, 110], [159, 42, 99], [212, 72, 66],
                   [245, 125, 21], [250, 193, 39], [252, 255, 164]], float)


def colour(a, vmin, vmax, gamma=1.0):
    """Map an array to inferno-like RGB (uint8). Row 0 of the result is the top of the picture (m up)."""
    v = np.clip((a - vmin) / (vmax - vmin), 0, 1) ** gamma * (len(_STOPS) - 1)
    k = np.minimum(v.astype(int), len(_STOPS) - 2)
    f = (v - k)[..., None]
    rgb = _STOPS[k] * (1 - f) + _STOPS[k + 1] * f
    return rgb[::-1].astype(np.uint8)
