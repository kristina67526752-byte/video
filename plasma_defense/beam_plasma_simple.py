#!/usr/bin/env python3
"""
ПУЧКОВО-ПЛАЗМЕННАЯ НЕУСТОЙЧИВОСТЬ — ПРОСТАЯ ВЕРСИЯ. Все величины в СИ.

Как запустить (нужны numpy, scipy, matplotlib):
    python3 beam_plasma_simple.py           окно «Пучок в плазме»
    python3 beam_plasma_simple.py --dust    окно «Пылевая плазма» (опыт PK-4 на МКС)
    python3 beam_plasma_simple.py --test    автоматические проверки

Что делает программа
    Через плазму летит пучок быстрых электронов. В плазме сама собой появляется и растёт
    электрическая волна. Программа считает это двумя способами:
      1) ТЕОРИЯ: решает одно уравнение и находит, как быстро растёт волна (инкремент γ);
      2) РАСЧЁТ ЧАСТИЦ: двигает 131 072 частицы в их общем электрическом поле.
    Если оба способа дают одно и то же γ — расчёту можно верить и дальше, где теории нет:
    там видно, как электроны застревают в волне и рост останавливается.
    Второе окно — то же самое в пылевой плазме: поток ионов раскачивает волны в облаке пыли.

Разделы файла
    1. Постоянные
    2. Теория для пучка: дисперсионное уравнение и инкремент γ
    3. Расчёт частиц для пучка (метод частиц в ячейках, PIC)
    4. Пылевая плазма: теория и расчёт частиц
    5. Окна с графиками
    6. Проверки и запуск

Литература
    [1] Ахиезер А. И., Файнберг Я. Б. // ДАН СССР. 1949. Т. 69. С. 555 — дисперсионное уравнение.
    [2] Александров А. Ф., Богданкевич Л. С., Рухадзе А. А. Основы электродинамики плазмы.
        М.: Высшая школа, 1988 — вывод уравнения, яма волны.
    [3] O'Neil T. M., Winfrey J. H., Malmberg J. H. // Phys. Fluids. 1971. V. 14. P. 1204 —
        захват электронов волной и остановка роста.
    [4] Birdsall C. K., Langdon A. B. Plasma Physics via Computer Simulation. 1991 —
        метод частиц; пучковая неустойчивость — разделы 5-10…5-12; «тихий старт» — глава 16.
    [5] Фортов В. Е. и др. Пылевая плазма // УФН. 2004. Т. 174. С. 495 — теория пылевых волн.
    [6] Jaiswal S. и др. // Phys. Plasmas. 2018. V. 25. 083705 — условия и измерения PK-4 на МКС.
    [7] Epstein P. S. // Phys. Rev. 1924. V. 23. P. 710 — трение пылинки о газ.
    [8] Rosenberg M. // J. Vac. Sci. Technol. A. 1996. V. 14. P. 631 — ионы с учётом
        столкновений с газом (модель BGK: Bhatnagar, Gross, Krook // Phys. Rev. 1954).
    [9] Matthews L. S. и др. // J. Plasma Phys. 2021. V. 87. 905870618 — скорость ионов неона.
"""
import argparse
import sys

import numpy as np
from scipy.optimize import brentq
from scipy.special import ndtri, wofz

# =============================================================================
# 1. ПОСТОЯННЫЕ
# =============================================================================
E_CHARGE = 1.602176634e-19    # заряд электрона по модулю, Кл
M_E = 9.1093837015e-31        # масса электрона, кг
EPS0 = 8.8541878128e-12       # электрическая постоянная, Ф/м
K_B = 1.380649e-23            # постоянная Больцмана, Дж/К
AMU = 1.66053906660e-27       # атомная единица массы, кг


def plasma_frequency(n, m=M_E, q=E_CHARGE):
    """Плазменная частота ω_p = √(n q²/(ε₀ m)), рад/с: так быстро колеблются
    частицы с концентрацией n, зарядом q и массой m, если их сдвинуть."""
    return np.sqrt(n * q * q / (EPS0 * m))


def quiet_gaussian(n):
    """«Тихий старт» [4, гл. 16]: n чисел с нормальным распределением без случайного шума —
    точные квантили, переставленные в бит-реверсном порядке, чтобы скорость частицы
    не зависела от её места."""
    bits = int(np.ceil(np.log2(n)))
    j = np.arange(n)
    r = np.zeros(n, dtype=np.int64)
    for _ in range(bits):
        r = (r << 1) | (j & 1)
        j >>= 1
    return ndtri((r + 0.5) / (1 << bits))


# =============================================================================
# 2. ТЕОРИЯ ДЛЯ ПУЧКА: ДИСПЕРСИОННОЕ УРАВНЕНИЕ [1, 2]
#
#    1 − ω_p²/ω² − ω_b²/(ω − k v_b)² = 0,     ω_b² = (n_b/n_p)·ω_p²
#
#    ω — частота волны, k = 2π/λ — волновое число (λ — длина волны), v_b — скорость пучка.
#    Первая дробь — электроны плазмы, вторая — электроны пучка.
#    Умножаем на знаменатели — получаем многочлен 4-й степени по ω, у него 4 корня.
#    Если корень комплексный, ω = ω_r + iγ, то волна растёт как e^{γt}: γ — инкремент.
# =============================================================================
def theory(k, n_p, alpha, vb):
    """Для каждого k: (γ — инкремент, 1/с; ω_r — частота растущей волны, рад/с)."""
    wp = plasma_frequency(n_p)
    gam, wr = [], []
    for K in np.atleast_1d(k) * vb / wp:                    # считаем в долях ω_p
        A = np.array([1.0, -2.0 * K, K * K])                # (W − K)²,  W = ω/ω_p
        P = np.polysub(np.polymul([1.0, 0.0, 0.0], A), A)   # W²(W − K)² − (W − K)²
        P = np.polysub(P, [alpha, 0.0, 0.0])                # − α W²
        r = np.roots(P)
        i = np.argmax(r.imag)                               # корень с самым большим γ
        gam.append(max(r[i].imag, 0.0) * wp)
        wr.append(r[i].real * wp)
    return np.array(gam), np.array(wr)


def most_unstable(n_p, alpha, vb):
    """Самая быстро растущая волна: (k, γ, ω_r). Перебираем k около резонанса k = ω_p/v_b."""
    wp = plasma_frequency(n_p)
    k = np.linspace(0.5, 1.5, 2001) * wp / vb
    g, w = theory(k, n_p, alpha, vb)
    i = int(np.argmax(g))
    return k[i], g[i], w[i]


# =============================================================================
# 3. РАСЧЁТ ЧАСТИЦ ДЛЯ ПУЧКА — метод частиц в ячейках (PIC) по книге [4]
#
#    Отрезок длиной 8 длин волны, концы замкнуты в кольцо. На нём 1024 ячейки сетки,
#    65 536 частиц плазмы (стоят) и 65 536 частиц пучка (летят со скоростью v_b).
#    Ионы — неподвижный положительный фон. Один шаг по времени Δt = 0.1/ω_p:
#      1) заряд частиц раскладывается по узлам сетки;
#      2) по заряду находится поле E (теорема Гаусса через преобразование Фурье);
#      3) поле в точке каждой частицы;
#      4) частицы толкаются полем и сдвигаются («чехарда»).
# =============================================================================
class BeamPIC:
    def __init__(self, n_p=1.0e16, alpha=0.01, vb=1.0e7, ng=1024, npart=65536, n_waves=8,
                 seed=1e-4):
        self.n_p, self.alpha, self.vb = n_p, alpha, vb
        self.wp = float(plasma_frequency(n_p))
        self.dt = 0.1 / self.wp                                   # шаг по времени, с
        # --- теория: самая быстрая волна; отрезок = ровно n_waves таких волн
        self.k_main, self.gamma_th, self.omega_th = most_unstable(n_p, alpha, vb)
        self.v_phase = self.omega_th / self.k_main                # скорость волны, м/с
        self.m = n_waves                                          # номер главной волны
        self.L = 2 * np.pi * n_waves / self.k_main                # длина отрезка, м
        self.ng = ng
        self.dx = self.L / ng
        k = 2 * np.pi * np.arange(ng // 2 + 1) / self.L           # волновые числа сетки
        k_safe = k.copy()
        k_safe[0] = 1.0
        self.solve = np.cos(0.5 * k * self.dx) ** 4 / (1j * k_safe * EPS0)   # E_k = ρ_k·solve
        self.solve[0] = 0.0
        # --- частицы: равномерно по отрезку, плазма стоит, пучок летит
        N = self.N = npart
        x0 = (np.arange(N) + 0.5) * self.L / N
        rng = np.random.default_rng(1)
        xb = x0.copy()
        for mm in range(1, 3 * n_waves + 1):          # затравка: чуть сдвигаем частицы пучка
            eps = seed if mm == self.m else 0.1 * seed
            xb += eps / k[mm] * np.cos(k[mm] * x0 + rng.uniform(0, 2 * np.pi))
        self.x = np.concatenate([x0, xb % self.L])                # координаты, м
        self.v = np.concatenate([np.zeros(N), np.full(N, vb)])    # скорости, м/с
        self.n_b = alpha * n_p                                    # концентрация пучка, м⁻³
        self.w = np.array([n_p, self.n_b]) * self.L / N           # «вес» частицы плазмы и пучка
        self.t = 0.0
        self.hist_t, self.hist_A, self.hist_W = [], [], []
        self._field()
        self.v -= 0.5 * (-E_CHARGE / M_E) * self._at_particles() * self.dt   # «чехарда»: v на полшага назад
        self.K0 = self.kinetic().sum()                         # энергия частиц в начале, Дж/м³
        self._record()

    def _field(self):
        """Шаги 1–2: заряд на сетку (каждая частица делит заряд между двумя узлами)
        и поле через Фурье: ik·E_k = ρ_k/ε₀ (теорема Гаусса)."""
        xi = self.x / self.dx
        i = np.minimum(xi.astype(np.int64), self.ng - 1)
        f = xi - i
        self._i, self._f = i, f
        self.dens = []
        for s in range(2):                                        # 0 — плазма, 1 — пучок
            sl = slice(s * self.N, (s + 1) * self.N)
            c = np.bincount(i[sl], weights=1 - f[sl], minlength=self.ng + 1)
            c += np.bincount(i[sl] + 1, weights=f[sl], minlength=self.ng + 1)
            c[0] += c[self.ng]                                    # концы отрезка замкнуты
            self.dens.append(c[:self.ng] * self.w[s] / self.dx)   # концентрация в узлах, м⁻³
        rho = E_CHARGE * (self.n_p + self.n_b - self.dens[0] - self.dens[1])   # ионы − электроны
        self.Ek = np.fft.rfft(rho) * self.solve
        self.E = np.fft.irfft(self.Ek, self.ng)                   # поле в узлах, В/м

    def _at_particles(self):
        """Шаг 3: поле в точке частицы — с теми же долями, что и при раскладке заряда."""
        Ee = np.append(self.E, self.E[0])
        return Ee[self._i] * (1 - self._f) + Ee[self._i + 1] * self._f

    def kinetic(self):
        """Кинетическая энергия плазмы и пучка, Дж/м³."""
        return np.array([0.5 * M_E * self.w[s] / self.L * np.sum(self.v[s * self.N:(s + 1) * self.N] ** 2)
                         for s in range(2)])

    def step(self, n=1):
        """Шаг 4: «чехарда» — новая скорость, потом новая координата [4]."""
        for _ in range(n):
            W_field = 0.5 * EPS0 * np.mean(self.E ** 2)           # энергия поля в момент t, Дж/м³
            K_old = self.kinetic()
            self.v += (-E_CHARGE / M_E) * self._at_particles() * self.dt
            K = 0.5 * (K_old + self.kinetic())                    # энергия частиц в момент t
            self.hist_W.append(W_field + K.sum())                 # полная энергия
            self.x = (self.x + self.v * self.dt) % self.L
            self.t += self.dt
            self._field()
            self._record()

    def _record(self):
        self.hist_t.append(self.t)
        self.hist_A.append(self.amplitude())

    def amplitude(self):
        """Амплитуда главной волны, В/м."""
        return 2 * abs(self.Ek[self.m]) / self.ng

    # ------------------------------------------------------------ что измеряем
    def saturation(self):
        """Момент остановки роста: первый максимум амплитуды (потом она упала ниже 85 %
        максимума). Возвращает номер записи или None, если рост ещё идёт."""
        A = np.array(self.hist_A)
        top = np.maximum.accumulate(A)
        drop = np.nonzero((A < 0.85 * top) & (top > 1000 * A[0]))[0]
        return int(np.argmax(A[:drop[0]])) if drop.size else None

    def gamma_measured(self):
        """γ из расчёта: наклон прямой ln A(t) от t = 4/γ до момента, когда амплитуда
        достигла 5 % от максимума (пока волна маленькая)."""
        j = self.saturation()
        if j is None:
            return None
        t, A = np.array(self.hist_t), np.array(self.hist_A)
        sel = (t >= 4 / self.gamma_th) & (t <= t[j]) & (A < 0.05 * A[j])
        if sel.sum() < 20:
            return None
        return float(np.polyfit(t[sel], np.log(A[sel]), 1)[0])

    def energy_error(self):
        """Насколько изменилась полная энергия (поле + частицы), в долях энергии пучка."""
        W = np.array(self.hist_W)
        return float(np.abs(W - W[0]).max() / self.K0) if W.size else 0.0

    def bounce_frequency(self, A):
        """Частота качания электрона в яме волны ω_B = √(e k E₀/m) [3], рад/с."""
        return np.sqrt(E_CHARGE * self.k_main * A / M_E)

    def separatrix(self, x):
        """Граница ямы волны на графике x–v [2, 3]: (v − v_ф)² = (2eE₀/mk)(1 − sin(kx + φ))."""
        A, phase = self.amplitude(), np.angle(self.Ek[self.m])
        dv = np.sqrt(2 * E_CHARGE * A / (M_E * self.k_main) * (1 - np.sin(self.k_main * x + phase)))
        return self.v_phase + dv, self.v_phase - dv


# =============================================================================
# 4. ПЫЛЕВАЯ ПЛАЗМА (опыт PK-4 на МКС [6])
#
#    В неоне висят пластиковые шарики (диаметр 3.38 мкм, заряд −2200e). Поле разряда
#    гонит сквозь облако ионы неона. Это та же неустойчивость, что в разделах 2–3:
#        пучок электронов  →  поток ионов;     электроны плазмы  →  пылинки;
#        волна в плазме    →  волна плотности пыли.
#    Новое — газ: ионы и пыль трутся о атомы неона. Из-за трения появляется порог:
#    волна растёт, только если поле разряда больше порогового.
#
#    Теория [5]:  ω(ω + iν_dn) = ω_pd²/ε_п(k)
#      ω_pd — плазменная частота пыли; ν_dn — трение пыли о газ (формула Эпштейна [7]);
#      ε_п(k) — как электроны и ионы плазмы откликаются на заряд пыли (ионы — с учётом
#      дрейфа и столкновений с газом, модель BGK [8]; Z — функция дисперсии плазмы).
#    Расчёт частиц: пылинки — частицы (как в разделе 3), ионы и электроны — через ε_п(k).
# =============================================================================
M_NE = 20.1797 * AMU          # масса иона неона, кг
PK4 = dict(p=40.0,            # давление неона, Па
           T_g=300.0,         # температура газа, К
           n_e=1.27e14,       # концентрация электронов, м⁻³
           T_e=8.56 * E_CHARGE / K_B,    # температура электронов (8.56 эВ), К
           T_i=0.025 * E_CHARGE / K_B,   # температура ионов (0.025 эВ), К
           E=240.0,           # поле разряда 2.4 В/см, В/м
           n_d=1.0e11,        # концентрация пылинок, м⁻³
           Z_d=2200.0,        # заряд пылинки в единицах e
           d=3.38e-6,         # диаметр пылинки, м
           m_d=3.1e-14)       # масса пылинки, кг
ISS = dict(v_wave=(16e-3, 33e-3), nu_dn=105.0, E_thr=152.0)   # измерено на МКС [6]


def dust_plasma(E=240.0, collisions=True):
    """Все величины пылевой плазмы при поле разряда E (В/м). collisions=False — без газа."""
    P = PK4
    n_g = P["p"] / (K_B * P["T_g"])                      # концентрация атомов газа, м⁻³
    mu = 43.2 / P["p"]                                   # подвижность иона: 190 м/с при 50 Па, 2.2 В/см [9]
    v_g = np.sqrt(8 * K_B * P["T_g"] / (np.pi * M_NE))   # средняя скорость атома газа, м/с
    a = P["d"] / 2
    n_i = P["n_e"] + P["Z_d"] * P["n_d"]                 # ионов столько, чтобы заряд был нулевой
    return dict(
        E=E, collisions=collisions, n_d=P["n_d"], m_d=P["m_d"], q_d=-P["Z_d"] * E_CHARGE, T_g=P["T_g"],
        u_i=mu * E,                                                        # скорость ионов u = μE
        nu_in=E_CHARGE / (M_NE * mu) if collisions else 0.0,               # столкновения ионов с газом
        nu_dn=1.39 * 4 * np.pi / 3 * a * a * n_g * M_NE * v_g / P["m_d"] if collisions else 0.0,  # Эпштейн [7]
        w_pd=float(plasma_frequency(P["n_d"], P["m_d"], P["Z_d"] * E_CHARGE)),
        lambda_De=np.sqrt(EPS0 * K_B * P["T_e"] / (P["n_e"] * E_CHARGE ** 2)),   # дебаевские радиусы
        lambda_Di=np.sqrt(EPS0 * K_B * P["T_i"] / (n_i * E_CHARGE ** 2)),
        v_Ti=np.sqrt(K_B * P["T_i"] / M_NE))


def plasma_response(k, d):
    """ε_п(k) = 1 + χ_e + χ_i: отклик электронов и ионов на заряд пыли [5, 8]."""
    k = np.asarray(k, dtype=float)
    s = np.sqrt(2.0) * k * d["v_Ti"]
    z = (-k * d["u_i"] + 1j * d["nu_in"]) / s
    Z = 1j * np.sqrt(np.pi) * wofz(z)                    # функция дисперсии плазмы
    chi_i = (1 + z * Z) / (1 + 1j * d["nu_in"] / s * Z) / (k * d["lambda_Di"]) ** 2
    return 1 + 1 / (k * d["lambda_De"]) ** 2 + chi_i


def dust_omega(k, d):
    """Корень ω(ω + iν) = ω_pd²/ε_п(k): ω = ω_r + iγ, рад/с."""
    nu = d["nu_dn"]
    return -0.5j * nu + np.sqrt(d["w_pd"] ** 2 / plasma_response(k, d) - 0.25 * nu * nu + 0j)


def dust_most_unstable(d):
    """Самая быстро растущая пылевая волна: (k, γ, ω_r)."""
    k = np.linspace(0.005, 3.0, 3000) / d["lambda_Di"]
    w = dust_omega(k, d)
    i = int(np.argmax(w.imag))
    return k[i], w[i].imag, w[i].real


def dust_threshold(collisions=True):
    """Пороговое поле разряда, В/м: при большем поле волны растут. Без газа порога нет (0)."""
    g = lambda E: dust_most_unstable(dust_plasma(E, collisions))[1]
    if g(1.0) > 0:
        return 0.0
    return brentq(g, 1.0, 5000.0, xtol=0.01)


class DustPIC:
    """Расчёт частиц: пылинки — частицы; поле E_k = ρ_k/(ik ε₀ ε_п(k)) — пыль, экранированная
    ионами и электронами. Трение о газ: v → [(1 − νΔt/2)v + (q/m)EΔt]/(1 + νΔt/2)."""

    def __init__(self, E=240.0, collisions=True, ng=512, npart=65536, n_waves=8, seed=1e-3):
        d = self.d = dust_plasma(E, collisions)
        self.dt = 0.1 / d["w_pd"]
        self.k_main, self.gamma_th, self.omega_th = dust_most_unstable(d)
        if self.gamma_th <= 0:                       # ниже порога — длину берём из случая без газа
            self.k_main = dust_most_unstable(dust_plasma(E, False))[0]
            self.omega_th = float(dust_omega(self.k_main, d).real)
            self.gamma_th = float(dust_omega(self.k_main, d).imag)
        self.m = n_waves
        self.L = 2 * np.pi * n_waves / self.k_main
        self.ng = ng
        self.dx = self.L / ng
        k = 2 * np.pi * np.arange(ng // 2 + 1) / self.L
        k_safe = k.copy()
        k_safe[0] = 1.0
        self.solve = np.cos(0.5 * k * self.dx) ** 4 / (1j * k_safe * EPS0 * plasma_response(k_safe, d))
        self.solve[0] = 0.0
        self.smooth = np.cos(0.5 * k * self.dx) ** 16                 # сглаживание для картинки
        N = self.N = npart
        x0 = (np.arange(N) + 0.5) * self.L / N
        x = x0.copy()
        rng = np.random.default_rng(1)
        for mm in range(1, 6 * n_waves + 1):                          # затравка
            eps = seed if mm == self.m else 0.3 * seed
            x += eps / k[mm] * np.cos(k[mm] * x0 + rng.uniform(0, 2 * np.pi))
        self.x = x % self.L
        self.v = np.sqrt(K_B * d["T_g"] / d["m_d"]) * quiet_gaussian(N)   # пыль при температуре газа
        nu = d["nu_dn"] * self.dt
        self._a = (1 - 0.5 * nu) / (1 + 0.5 * nu)
        self._b = d["q_d"] / d["m_d"] * self.dt / (1 + 0.5 * nu)
        self.t = 0.0
        self.hist_t, self.hist_z = [], []
        self._field()
        self.v -= 0.5 * d["q_d"] / d["m_d"] * self.dt * self._at_particles()
        self._record()

    def _field(self):
        xi = self.x / self.dx
        i = np.minimum(xi.astype(np.int64), self.ng - 1)
        f = xi - i
        self._i, self._f = i, f
        c = np.bincount(i, weights=1 - f, minlength=self.ng + 1)
        c += np.bincount(i + 1, weights=f, minlength=self.ng + 1)
        c[0] += c[self.ng]
        n = c[:self.ng] * (self.d["n_d"] * self.L / self.N) / self.dx      # концентрация пыли
        self.dn = np.fft.rfft(n / self.d["n_d"] - 1.0)                    # δn/n по волнам
        self.E = np.fft.irfft(self.d["q_d"] * self.d["n_d"] * self.dn * self.solve, self.ng)

    def _at_particles(self):
        Ee = np.append(self.E, self.E[0])
        return Ee[self._i] * (1 - self._f) + Ee[self._i + 1] * self._f

    def step(self, n=1):
        for _ in range(n):
            self.v = self._a * self.v + self._b * self._at_particles()
            self.x = (self.x + self.v * self.dt) % self.L
            self.t += self.dt
            self._field()
            self._record()

    def _record(self):
        self.hist_t.append(self.t)
        self.hist_z.append(2 * self.dn[self.m] / self.ng)        # волна плотности: амплитуда и фаза

    def amplitude(self):
        """Амплитуда главной волны плотности δn_d/n_d."""
        return 2 * abs(self.dn[self.m]) / self.ng

    def density(self):
        """n_d/n_d0 вдоль отрезка (слегка сглажено от шума частиц)."""
        return 1 + np.fft.irfft(self.dn * self.smooth, self.ng)

    def measured(self):
        """γ и ω главной волны из расчёта: наклон ln|δn| и фазы от времени, пока волна мала."""
        t, z = np.array(self.hist_t), np.array(self.hist_z)
        t_seed = 4.0 / max(self.d["nu_dn"], 0.3 * self.d["w_pd"])   # затухли лишние решения
        big = np.nonzero(np.abs(z) > 0.1)[0]                         # волна стала большой
        if big.size == 0:
            return None, None
        sel = (t > t_seed) & (t < t[big[0]])                         # только участок роста
        if sel.sum() < 20:
            return None, None
        g = np.polyfit(t[sel], np.log(np.abs(z[sel])), 1)[0]
        w = -np.polyfit(t[sel], np.unwrap(np.angle(z[sel])), 1)[0]
        return float(g), float(w)


class CrestSpeed:
    """Скорость гребней: насколько сдвинулась картинка плотности за 10 мс (по максимуму
    совпадения двух картинок), минус средняя скорость пыли — как измеряли на МКС."""

    def __init__(self):
        self.prev, self.values, self.speed = None, [], None

    def update(self, s):
        a = s.density() - 1.0
        if self.prev is None:
            self.prev = (s.t, a)
        if s.t - self.prev[0] < 0.01 or np.abs(a).max() < 0.3:
            return
        t0, a0 = self.prev
        cc = np.fft.irfft(np.conj(np.fft.rfft(a0)) * np.fft.rfft(a), s.ng)
        j = int(np.argmax(cc))
        cm, c0, cp = cc[j - 1], cc[j], cc[(j + 1) % s.ng]
        frac = 0.5 * (cm - cp) / (cm - 2 * c0 + cp) if cm - 2 * c0 + cp != 0 else 0.0
        shift = ((j + frac + s.ng // 2) % s.ng - s.ng // 2) * s.dx
        self.values.append((s.t, shift / (s.t - t0) - float(np.mean(s.v))))
        self.prev = (s.t, a)
        self.speed = float(np.median([v for t, v in self.values if t > s.t - 0.3]))


# =============================================================================
# 5. ОКНА С ГРАФИКАМИ
# =============================================================================
STYLE = {"figure.facecolor": "#1a1a19", "axes.facecolor": "#232322", "axes.edgecolor": "#6a6a66",
         "axes.labelcolor": "#f0efec", "text.color": "#f0efec", "xtick.color": "#bdbcb3",
         "ytick.color": "#bdbcb3", "axes.grid": True, "grid.color": "#3a3a37", "font.size": 9,
         "axes.titlesize": 10, "axes.titleweight": "bold", "axes.titlelocation": "left",
         "legend.facecolor": "#232322", "legend.edgecolor": "#6a6a66", "legend.fontsize": 8}
BLUE, ORANGE, GREEN, VIOLET, GREY = "#4b93e8", "#f07a3a", "#22b07d", "#9a8ff0", "#bdbcb3"


class ChoiceSlider:
    """Ползунок, который выбирает значение из списка."""

    def __init__(self, fig, rect, label, values, start, fmt):
        from matplotlib.widgets import Slider
        self.values, self.fmt = list(values), fmt
        self.s = Slider(fig.add_axes(rect), label, 0, len(values) - 1, valinit=start, valstep=1,
                        color=VIOLET)
        self.s.valtext.set_text(fmt(self.value))
        self.s.on_changed(lambda _: self.s.valtext.set_text(fmt(self.value)))

    @property
    def value(self):
        return self.values[int(self.s.val)]


class BeamWindow:
    """Окно «Пучок в плазме»: 4 графика, таблица чисел, кнопки и ползунки."""

    def __init__(self):
        import matplotlib.pyplot as plt
        from matplotlib.widgets import Button
        plt.rcParams.update(STYLE)
        self.plt = plt
        fig = self.fig = plt.figure(figsize=(14, 8.2))
        fig.canvas.manager.set_window_title("Пучок в плазме")
        fig.text(0.05, 0.965, "Пучок электронов в плазме: волна растёт, захватывает электроны "
                 "и перестаёт расти", fontsize=13, weight="bold")
        self.ax_ph = fig.add_axes([0.06, 0.56, 0.47, 0.35])
        self.ax_E = fig.add_axes([0.06, 0.29, 0.47, 0.15])
        self.ax_A = fig.add_axes([0.64, 0.66, 0.33, 0.25])
        self.ax_g = fig.add_axes([0.64, 0.37, 0.33, 0.21])
        self.ax_E2 = self.ax_E.twinx()
        self.text = fig.text(0.64, 0.285, "", family="DejaVu Sans Mono", fontsize=8.6, va="top")
        self.stage = fig.text(0.06, 0.20, "", fontsize=9.5, va="top")
        # кнопки и ползунки
        self.btn = []
        for x, label, cb in ((0.05, "Пуск / пауза", self.toggle), (0.15, "Заново", self.reset),
                             (0.25, "Пылевая плазма →", self.open_dust)):
            b = Button(fig.add_axes([x, 0.025, 0.09 if x < 0.2 else 0.11, 0.045]), label,
                       color="#33332f", hovercolor="#4a4a44")
            b.label.set_color("#f0efec")
            b.on_clicked(lambda _, f=cb: f())
            self.btn.append(b)
        self.s_alpha = ChoiceSlider(fig, [0.50, 0.04, 0.12, 0.03], "n_b/n_p",
                                    [0.001, 0.002, 0.005, 0.01, 0.02, 0.05], 3, lambda v: f"{v:g}")
        self.s_vb = ChoiceSlider(fig, [0.75, 0.04, 0.12, 0.03], "v_b, 10⁶ м/с",
                                 [5e6, 1e7, 2e7], 1, lambda v: f"{v / 1e6:g}")
        for sl in (self.s_alpha, self.s_vb):
            sl.s.on_changed(lambda _: self.reset())
        self.running = False
        self.dust = None
        self.reset()
        self.timer = fig.canvas.new_timer(interval=40)
        self.timer.add_callback(self.tick)
        self.timer.start()

    def reset(self):
        s = self.sim = BeamPIC(alpha=self.s_alpha.value, vb=self.s_vb.value)
        self.sub = np.r_[np.arange(0, s.N, s.N // 3000), s.N + np.arange(0, s.N, s.N // 3000)]
        for ax in (self.ax_ph, self.ax_E, self.ax_E2, self.ax_A, self.ax_g):
            ax.cla()
        # 1. фазовый портрет
        ax = self.ax_ph
        ax.set_title("1. Где частица (x) и с какой скоростью летит (v)")
        ax.set_ylabel("скорость v, 10⁶ м/с")
        ax.set_xlim(0, s.L * 100)
        ax.set_ylim(-0.25 * s.vb / 1e6, 1.5 * s.vb / 1e6)
        ax.set_xlabel("координата x вдоль пучка, см  (где находится частица)")
        self.pts = ax.scatter([], [], s=1.2, linewidths=0)
        self.xs = np.linspace(0, s.L, 600)
        self.sep, = ax.plot([], [], color="white", lw=1.0, label="граница ямы волны")
        ax.scatter([], [], s=12, color=BLUE, label="электроны плазмы")
        ax.scatter([], [], s=12, color=ORANGE, label="электроны пучка")
        ax.legend(loc="upper right", ncol=3, markerscale=1.5)
        # 2. поле и сгустки
        ax = self.ax_E
        ax.set_title("2. Поле волны и сгустки пучка")
        ax.set_xlabel("координата x вдоль пучка, см")
        ax.set_ylabel("поле E, кВ/м", color=GREEN)
        ax.set_xlim(0, s.L * 100)
        self.ln_E, = ax.plot([], [], color=GREEN, lw=1.3)
        self.ax_E2.yaxis.tick_right()
        self.ax_E2.yaxis.set_label_position("right")
        self.ax_E2.set_ylabel("пучок: отклонение\nот средней, %", color=ORANGE)
        self.ax_E2.grid(False)
        self.ln_nb, = self.ax_E2.plot([], [], color=ORANGE, lw=1.0)
        # 3. рост волны
        ax = self.ax_A
        ax.set_title("3. Как растёт волна")
        ax.set_xlabel("время t, нс")
        ax.set_ylabel("амплитуда поля, В/м")
        ax.set_yscale("log")
        self.t_end = 30 / s.gamma_th
        ax.set_xlim(0, self.t_end * 1e9)
        self.E_scale = s.gamma_th ** 2 * M_E / (E_CHARGE * s.k_main)   # масштаб поля, В/м
        ax.set_ylim(s.amplitude() / 3, 30 * self.E_scale)
        self.ln_A, = ax.plot([], [], color=GREEN, lw=1.5, label="расчёт частиц")
        self.ln_th, = ax.plot([], [], "--", color=GREY, lw=1.2, label="теория: рост как e^(γt)")
        self.pt_sat, = ax.plot([], [], "o", color="white", ms=6, label="рост остановился")
        ax.legend(loc="lower right")
        # 4. теория: какие волны растут
        ax = self.ax_g
        ax.set_title("4. Теория: какая волна растёт быстрее всего")
        ax.set_xlabel("длина волны λ, см")
        ax.set_ylabel("инкремент γ, 10⁸ 1/с")
        lam = np.linspace(0.6, 2.0, 400) * 2 * np.pi / s.k_main
        g, _ = theory(2 * np.pi / lam, s.n_p, s.alpha, s.vb)
        ax.plot(lam * 100, g / 1e8, color=VIOLET, lw=1.5, label="теория (уравнение)")
        self.pt_g, = ax.plot([], [], "o", color=GREEN, ms=8, label="расчёт частиц")
        ax.set_xlim(lam[0] * 100, lam[-1] * 100)
        ax.set_ylim(0, 1.3 * g.max() / 1e8)
        ax.legend(loc="upper right")
        self.th_anchor = None
        self.update()

    def toggle(self):
        self.running = not self.running

    def tick(self):
        if self.running and self.sim.t < self.t_end:
            self.sim.step(5)
            self.update()
            self.fig.canvas.draw_idle()

    def update(self):
        s = self.sim
        x = s.x[self.sub] * 100
        v = s.v[self.sub] / 1e6
        self.pts.set_offsets(np.c_[x, v])
        self.pts.set_color([BLUE] * (len(self.sub) // 2) + [ORANGE] * (len(self.sub) // 2))
        A = s.amplitude()
        if A > 0.05 * self.E_scale:
            vu, vd = s.separatrix(self.xs)
            self.sep.set_data(np.r_[self.xs, np.nan, self.xs] * 100, np.r_[vu, np.nan, vd] / 1e6)
        else:
            self.sep.set_data([], [])
        xg = np.arange(s.ng) * s.dx * 100
        self.ln_E.set_data(xg, s.E / 1e3)
        Em = max(np.abs(s.E).max() / 1e3, 1e-6)
        self.ax_E.set_ylim(-1.2 * Em, 1.2 * Em)
        dnb = np.fft.irfft(np.fft.rfft(s.dens[1] / s.n_b - 1) * np.cos(0.5 * np.pi * np.arange(s.ng // 2 + 1) / (s.ng // 2)) ** 8, s.ng) * 100
        self.ln_nb.set_data(xg, dnb)
        Dm = max(np.abs(dnb).max(), 1e-6)
        self.ax_E2.set_ylim(-1.2 * Dm, 1.2 * Dm)
        t = np.array(s.hist_t)
        self.ln_A.set_data(t * 1e9, s.hist_A)
        if self.th_anchor is None and s.t >= 4 / s.gamma_th:     # привязка теории к расчёту в t = 4/γ
            i = int(np.searchsorted(t, 4 / s.gamma_th))
            self.th_anchor = (t[i], s.hist_A[i])
        if self.th_anchor is not None:
            tt = np.linspace(0, self.t_end, 100)
            self.ln_th.set_data(tt * 1e9, self.th_anchor[1] * np.exp(s.gamma_th * (tt - self.th_anchor[0])))
        j = s.saturation()
        g_m = s.gamma_measured()
        if j is not None:
            self.pt_sat.set_data([s.hist_t[j] * 1e9], [s.hist_A[j]])
        if g_m is not None:
            self.pt_g.set_data([2 * np.pi / s.k_main * 100], [g_m / 1e8])
        # таблица чисел
        lines = [f"плазменная частота f_p      {s.wp / 2 / np.pi / 1e6:7.0f} МГц",
                 f"длина самой быстрой волны   {2 * np.pi / s.k_main * 100:7.2f} см",
                 f"скорость волны / пучка      {s.v_phase / s.vb:7.2f}",
                 f"инкремент γ: теория         {s.gamma_th / 1e8:7.2f}·10⁸ 1/с"
                 f"  (рост в e раз за {1e9 / s.gamma_th:.1f} нс)",
                 "            расчёт          " + (f"{g_m / 1e8:7.2f}·10⁸ 1/с  (отличие "
                                                   f"{abs(g_m / s.gamma_th - 1) * 100:.1f} %)"
                                                   if g_m else "   — (меряется после остановки роста)")]
        if j is not None:
            As = s.hist_A[j]
            lines += [f"рост остановился при t      {s.hist_t[j] * 1e9:7.1f} нс,  поле {As / 1e3:.1f} кВ/м",
                      f"качание в яме ω_B / γ       {s.bounce_frequency(As) / s.gamma_th:7.2f}"]
        lines += [f"энергия сохраняется: ошибка {s.energy_error() * 100:7.2f} %",
                  f"время t                     {s.t * 1e9:7.1f} нс   " + ("▶ идёт" if self.running else "‖ пауза")]
        self.text.set_text("\n".join(lines))
        # что происходит сейчас
        if s.t < 4 / s.gamma_th:
            st = ("НАЧАЛО. Пучок чуть-чуть неровный (затравка 10⁻⁴). Из этой неровности начинает "
                  "расти волна.")
        elif j is None:
            st = ("РОСТ. Волна тормозит электроны пучка, они собираются в сгустки (график 2) и "
                  "отдают волне энергию. Волна растёт как e^(γt) — на графике 3 это прямая линия.")
        else:
            st = ("РОСТ ОСТАНОВИЛСЯ. Электроны пучка застряли в ямах волны (внутри белой линии на "
                  "графике 1) и качаются там: сначала отдают энергию волне, потом забирают обратно. "
                  "В сумме волне больше ничего не достаётся.")
        self.stage.set_text("\n".join(_wrap(st, 110)))

    def open_dust(self):
        self.running = False
        self.dust = DustWindow(self.plt)
        self.dust.fig.show()
        return self.dust


class DustWindow:
    """Окно «Пылевая плазма (PK-4 на МКС)»: 4 графика, таблица чисел, кнопки."""

    def __init__(self, plt=None):
        if plt is None:
            import matplotlib.pyplot as plt
        from matplotlib.widgets import Button, CheckButtons
        plt.rcParams.update(STYLE)
        self.plt = plt
        fig = self.fig = plt.figure(figsize=(14, 8.2))
        fig.canvas.manager.set_window_title("Пылевая плазма (PK-4 на МКС)")
        fig.text(0.05, 0.965, "Пылевая плазма (опыт PK-4 на МКС): поток ионов раскачивает волны "
                 "в облаке пыли", fontsize=13, weight="bold")
        self.ax_n = fig.add_axes([0.06, 0.78, 0.47, 0.13])
        self.ax_cam = fig.add_axes([0.06, 0.29, 0.47, 0.36])
        self.ax_A = fig.add_axes([0.64, 0.66, 0.33, 0.25])
        self.ax_thr = fig.add_axes([0.64, 0.37, 0.33, 0.21])
        self.text = fig.text(0.64, 0.285, "", family="DejaVu Sans Mono", fontsize=8.6, va="top")
        self.stage = fig.text(0.06, 0.20, "", fontsize=9.5, va="top")
        self.btn = []
        for x, label, cb in ((0.05, "Пуск / пауза", self.toggle), (0.15, "Заново", self.reset)):
            b = Button(fig.add_axes([x, 0.025, 0.09, 0.045]), label, color="#33332f", hovercolor="#4a4a44")
            b.label.set_color("#f0efec")
            b.on_clicked(lambda _, f=cb: f())
            self.btn.append(b)
        self.c_gas = CheckButtons(fig.add_axes([0.26, 0.02, 0.12, 0.055]), ["газ (трение)"], [True])
        for t in self.c_gas.labels:
            t.set_color("#f0efec")
        self.c_gas.on_clicked(lambda _: self.reset())
        self.s_E = ChoiceSlider(fig, [0.50, 0.04, 0.12, 0.03], "поле разряда, В/см",
                                [100.0, 150.0, 200.0, 240.0, 300.0, 400.0], 3, lambda v: f"{v / 100:g}")
        self.s_E.s.on_changed(lambda _: self.reset())
        self.running = False
        self.E_thr = dust_threshold(True)
        self.reset()
        self.timer = fig.canvas.new_timer(interval=40)
        self.timer.add_callback(self.tick)
        self.timer.start()

    @property
    def gas(self):
        return self.c_gas.get_status()[0]

    def reset(self):
        s = self.sim = DustPIC(E=self.s_E.value, collisions=self.gas)
        self.crest = CrestSpeed()
        self.t_end = 3.0
        for ax in (self.ax_n, self.ax_cam, self.ax_A, self.ax_thr):
            ax.cla()
        L = s.L * 1e3
        self.xg = np.arange(s.ng) * s.dx * 1e3
        # 1. плотность пыли сейчас
        ax = self.ax_n
        ax.set_title("1. Плотность пыли вдоль облака сейчас")
        ax.set_ylabel("n_d / средняя")
        ax.set_xlim(0, L)
        ax.set_ylim(0, 5)
        ax.set_xlabel("координата x вдоль облака, мм")
        self.ln_n, = ax.plot([], [], color=ORANGE, lw=1.3)
        # 2. «камера»
        ax = self.ax_cam
        self.T_cam = 1.5 * s.L / max(abs(s.omega_th / s.k_main), 1e-6)
        ax.set_title(f"2. Как видит камера: плотность пыли за последние {self.T_cam:.2f} с")
        ax.set_xlabel("координата x вдоль облака, мм")
        ax.set_ylabel("сколько секунд назад")
        self.cam = np.ones((200, 256))
        self.cam_next = 0.0
        self.im = ax.imshow(self.cam, origin="upper", aspect="auto", cmap="inferno", vmin=0, vmax=3,
                            extent=[0, L, -self.T_cam, 0])
        ax.grid(False)
        # 3. рост волны
        ax = self.ax_A
        ax.set_title("3. Как растёт волна плотности")
        ax.set_xlabel("время t, с")
        ax.set_ylabel("амплитуда δn_d / n_d")
        ax.set_yscale("log")
        ax.set_xlim(0, self.t_end)
        ax.set_ylim(1e-4, 5)
        self.ln_A, = ax.plot([], [], color=GREEN, lw=1.5, label="расчёт частиц")
        self.ln_th, = ax.plot([], [], "--", color=GREY, lw=1.2, label="теория: e^(γt)")
        ax.legend(loc="lower right")
        self.th_anchor = None
        # 4. порог
        ax = self.ax_thr
        ax.set_title("4. Порог: при каком поле волны растут")
        ax.set_xlabel("поле разряда E, В/см")
        ax.set_ylabel("инкремент γ, 1/с")
        Es = np.linspace(10, 450, 45)
        ax.plot(Es / 100, [dust_most_unstable(dust_plasma(E, True))[1] for E in Es], color=VIOLET,
                lw=1.5, label="с газом")
        ax.plot(Es / 100, [dust_most_unstable(dust_plasma(E, False))[1] for E in Es], "--", color=GREY,
                lw=1.2, label="без газа")
        ax.axhline(0, color="#6a6a66", lw=0.8)
        ax.axvline(2.4, color=ORANGE, lw=1.2, label="поле в опыте на МКС")
        ax.plot([self.E_thr / 100], [0], "o", color="white", ms=7, label=f"порог {self.E_thr / 100:.1f} В/см")
        ax.axvline(s.d["E"] / 100, color=GREEN, lw=1, ls=":", label="поле сейчас")
        ax.legend(loc="upper left", fontsize=7)
        self.update()

    def toggle(self):
        self.running = not self.running

    def tick(self):
        if self.running and self.sim.t < self.t_end:
            self.sim.step(10)
            self.crest.update(self.sim)
            self.update()
            self.fig.canvas.draw_idle()

    def update(self):
        s, d = self.sim, self.sim.d
        n = s.density()
        self.ln_n.set_data(self.xg, n)
        while s.t >= self.cam_next:                  # новая строка «камеры»
            self.cam = np.roll(self.cam, 1, axis=0)
            self.cam[0] = np.interp(np.linspace(0, s.L, 256), np.arange(s.ng) * s.dx, n)
            self.cam_next += self.T_cam / 200
        self.im.set_data(self.cam)
        t = np.array(s.hist_t)
        A = np.abs(np.array(s.hist_z))
        self.ln_A.set_data(t, A)
        t_seed = 4.0 / max(d["nu_dn"], 0.3 * d["w_pd"])
        if self.th_anchor is None and s.t >= t_seed:          # привязка теории к расчёту в t_seed
            i = int(np.searchsorted(t, t_seed))
            self.th_anchor = (t[i], A[i])
        if self.th_anchor is not None:
            tt = np.linspace(0, self.t_end, 100)
            self.ln_th.set_data(tt, np.minimum(self.th_anchor[1] * np.exp(s.gamma_th * (tt - self.th_anchor[0])), 1e3))
        g_m, w_m = s.measured()
        v_th = s.omega_th / s.k_main
        lines = [f"скорость ионов u_i           {d['u_i']:6.0f} м/с",
                 f"трение пыли о газ ν          {d['nu_dn']:6.0f} 1/с   (МКС: {ISS['nu_dn']:.0f})",
                 f"длина волны                  {2 * np.pi / s.k_main * 1e3:6.2f} мм",
                 f"инкремент γ: теория          {s.gamma_th:6.1f} 1/с" + ("" if s.gamma_th > 0 else "  (< 0: волны гаснут)"),
                 "             расчёт          " + (f"{g_m:6.1f} 1/с" if g_m else "    —"),
                 f"скорость волны: теория       {v_th * 1e3:6.1f} мм/с",
                 "  гребни в расчёте           " + (f"{self.crest.speed * 1e3:6.1f} мм/с" if self.crest.speed and self.gas else "    —")
                 + f"   (МКС: {ISS['v_wave'][0] * 1e3:.0f}–{ISS['v_wave'][1] * 1e3:.0f})",
                 f"порог по полю                {self.E_thr / 100:6.2f} В/см (оценка авторов: {ISS['E_thr'] / 100:.1f})",
                 f"время t                      {s.t:6.2f} с   " + ("▶ идёт" if self.running else "‖ пауза")]
        self.text.set_text("\n".join(lines))
        if s.gamma_th <= 0:
            st = ("НИЖЕ ПОРОГА. Ионы приносят волне меньше энергии, чем отнимает трение пыли о газ: "
                  "волны гаснут. Увеличьте поле разряда или уберите газ.")
        elif not self.gas and A.max() > 0.1:
            st = ("БЕЗ ГАЗА. Волна выросла и раскидала пылинки по скоростям: пыль «нагрелась», и "
                  "гребни размылись. Без трения пылинки проскакивают сквозь гребни. На МКС газ есть.")
        elif n.max() < 1.8:                          # гребней ещё нет
            st = ("РОСТ. Ионы летят сквозь облако быстрее волны и отдают ей энергию — как электроны "
                  "пучка в первом окне. Волна растёт как e^(γt) (график 3).")
        else:
            st = ("ГРЕБНИ. Волна стала большой: пыль собирается в узкие яркие гребни (графики 1 и 2). "
                  "Трение о газ не даёт пылинкам проскакивать, поэтому гребни острые, как на МКС.")
        self.stage.set_text("\n".join(_wrap(st, 110)))


def _wrap(text, width):
    import textwrap
    return textwrap.wrap(text, width)


# =============================================================================
# 6. ПРОВЕРКИ И ЗАПУСК
# =============================================================================
def run_beam(alpha=0.01):
    s = BeamPIC(alpha=alpha)
    while s.saturation() is None and s.t < 40 / s.gamma_th:
        s.step(20)
    return s


def test_plasma_frequency():
    """f_p = 898 МГц при n = 10¹⁶ м⁻³ (справочник: f_p = 8.98·√n Гц)."""
    f = plasma_frequency(1e16) / (2 * np.pi)
    assert abs(f / (8.98 * np.sqrt(1e16)) - 1) < 1e-3


def test_theory_known_value():
    """Теория: при n_b/n_p = 0.01 инкремент γ = 0.1365·ω_p."""
    g = most_unstable(1e16, 0.01, 1e7)[1] / plasma_frequency(1e16)
    assert abs(g - 0.1365) < 5e-4


def test_beam_pic():
    """Расчёт частиц: γ совпадает с теорией до 3 %; энергия сохраняется лучше 1 %;
    рост останавливается, когда частота качания в яме ω_B ≈ 1.8γ."""
    s = run_beam()
    j = s.saturation()
    assert j is not None
    assert abs(s.gamma_measured() / s.gamma_th - 1) < 0.03
    assert s.energy_error() < 0.01
    assert 1.6 < s.bounce_frequency(s.hist_A[j]) / s.gamma_th < 2.0


def test_dust_threshold():
    """Пыль: с газом порог 1.5–2 В/см, без газа порога нет."""
    assert 150 < dust_threshold(True) < 200
    assert dust_threshold(False) == 0.0


def test_dust_pic():
    """Пыль: γ из расчёта совпадает с теорией до 3 %, гребни бегут со скоростью 16–33 мм/с."""
    s = DustPIC()
    c = CrestSpeed()
    while s.t < 1.5:
        s.step(20)
        c.update(s)
    g, w = s.measured()
    assert abs(g / s.gamma_th - 1) < 0.03 and abs(w / s.omega_th - 1) < 0.01
    assert ISS["v_wave"][0] < c.speed < ISS["v_wave"][1]


def test_windows():
    """Оба окна открываются и считают."""
    import matplotlib
    matplotlib.use("Agg")
    w = BeamWindow()
    w.running = True
    for _ in range(20):
        w.tick()
    d = w.open_dust()
    d.running = True
    for _ in range(20):
        d.tick()


def run_tests():
    ok = True
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            try:
                f()
                print(f"  OK    {name}")
            except Exception as e:                     # noqa: BLE001
                ok = False
                print(f"  FAIL  {name}: {type(e).__name__} {e}")
    print("все проверки пройдены" if ok else "есть ошибки")
    return ok


def main():
    ap = argparse.ArgumentParser(description="Пучково-плазменная неустойчивость (простая версия)")
    ap.add_argument("--dust", action="store_true", help="окно пылевой плазмы")
    ap.add_argument("--test", action="store_true", help="автоматические проверки")
    a = ap.parse_args()
    if a.test:
        sys.exit(0 if run_tests() else 1)
    import matplotlib.pyplot as plt
    w = DustWindow(plt) if a.dust else BeamWindow()
    plt.show()
    return w


if __name__ == "__main__":
    main()
