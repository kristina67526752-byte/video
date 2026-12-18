#!/usr/bin/env python3
"""
ПУЧКОВО-ПЛАЗМЕННАЯ НЕУСТОЙЧИВОСТЬ (вариант И11)

Запуск:   python3 beam_plasma.py            (тёмная тема)
          python3 beam_plasma.py --light    (светлая тема, лучше видно на проекторе)
Нужны:    numpy, matplotlib, scipy      (установка: pip install numpy matplotlib scipy)

ОКНО 1. Пучок электронов летит через плазму.
    Графики: 1 фазовый портрет, 2 поле волны E(x), 3 рост волны, 4 инкремент γ(k),
    5 спектр волн. Ползунки: n_b/n_p и скорость пучка v_b (как в задании).
    Кнопка «Таблица насыщения» — вычислительный эксперимент из задания: поле
    насыщения при разных n_b/n_p, расчёт против теории.
    Кнопка «Ионы подвижны» — ионы H⁺ тоже двигаются (третий сорт слоёв, заряд +e).
    Счёт идёт в 4 раза дольше: после насыщения поле собирается в сгустки и выдавливает
    плазму, в плотности ионов появляются ямы с запертым полем — каверны (ленгмюровские
    солитоны). На графике 2 розовая линия — плотность ионов, стадия 5.
ОКНО 2 (кнопка «Как на МКС»). Та же неустойчивость в пылевой плазме: поток ионов
    летит сквозь облако пылинок (опыт «Плазменный кристалл-4» на МКС, статьи
    с участием В. Е. Фортова). Сравнение расчёта с измерениями на МКС.

Что такое x и v. x — координата вдоль трубки, по которой летит пучок (в см).
    Поперёк пучка всё одинаково (это и есть 1D), поэтому одна «частица» расчёта —
    тонкий слой электронов поперёк пучка. У слоя два числа: где он (x) и как быстро
    летит (v). Концы куска длиной L склеены в кольцо: слой, вылетевший справа,
    влетает слева.

Все величины в СИ.

Литература
 [1] Ахиезер А. И., Файнберг Я. Б. — ДАН СССР, 1949 (неустойчивость пучка в плазме).
 [2] O'Neil T. M., Winfrey J. H., Malmberg J. H. — Phys. Fluids 14, 1204 (1971) (захват, насыщение).
 [3] Веденов А. А., Велихов Е. П., Сагдеев Р. З. — Ядерный синтез 1, 82 (1961) (квазилинейная теория).
 [4] Birdsall C. K., Langdon A. B. — Plasma Physics via Computer Simulation (метод частиц в ячейках).
 [5] Фортов В. Е., Храпак А. Г., Храпак С. А., Молотков В. И., Петров О. Ф. — Пылевая плазма, УФН 174, 495 (2004).
 [6] Molotkov V. I., Nefedov A. P., Torchinskii V. M., Fortov V. E., Khrapak A. G. — JETP 89, 477 (1999).
 [7] Fortov V. E. и др. — Phys. Plasmas 7, 1374 (2000).
 [8] Jaiswal S., Pustylnik M. Y., …, Fortov V. E. и др. — Phys. Plasmas 25, 083705 (2018) (PK-4 на МКС).
"""
import sys

import numpy as np

# =============================================================================
# 1. ПОСТОЯННЫЕ
# =============================================================================
E_CHARGE = 1.602176634e-19      # заряд электрона (по модулю), Кл
M_E = 9.1093837015e-31          # масса электрона, кг
EPS0 = 8.8541878128e-12         # электрическая постоянная, Ф/м
K_B = 1.380649e-23              # постоянная Больцмана, Дж/К
AMU = 1.66053906660e-27         # атомная единица массы, кг
M_P = 1.67262192369e-27         # масса протона (иона водорода H⁺), кг

N_P = 1.0e16                    # концентрация электронов плазмы, м⁻³ (лабораторная плазма)
ALPHAS = [0.001, 0.002, 0.005, 0.01, 0.02, 0.05]     # n_b/n_p (ползунок)
VBS = [5e6, 1e7, 2e7, 3e7]                           # скорость пучка, м/с (ползунок; все ≪ c)

# Цвета. Тёмная тема — основная; светлая (для проектора): python3 beam_plasma.py --light
DARK = dict(plasma="#4f9cff", beam="#ff7438", field="#2fd39a", theory="#a78bfa", ion="#ff6fb5",
            text="#e6edf3", text2="#9aa6b2", sep="#ffffff", bg="#0d1117", axes="#11161d",
            panel="#161b22", grid="#232a33", edge="#3b434d", zero="#4b5563",
            button="#262c36", button_hover="#353d49", slider="#7d8b9c", track="#2d333b",
            cell="#161b22", cell_head="#262c36", cell_edge="#3b434d", cloud="#05070a")
LIGHT = dict(plasma="#3b7ddd", beam="#e5622a", field="#1f9d73", theory="#7b5cf0", ion="#d63384",
             text="#1f2328", text2="#57606a", sep="#1f2328", bg="white", axes="white",
             panel="#f6f7f9", grid="#eceef1", edge="#c9ced6", zero="#b0b6bf",
             button="#e7e9ee", button_hover="#d5d9e0", slider="#9aa7b8", track="#d9dde3",
             cell="white", cell_head="#eef0f3", cell_edge="#d0d4da", cloud="#111418")
COL = dict(DARK)


def set_theme(dark=True):
    """Переключить тему окон (вызывать до открытия окон)."""
    COL.clear()
    COL.update(DARK if dark else LIGHT)


def plasma_frequency(n, m=M_E, q=E_CHARGE):
    """Плазменная частота ω_p = √(n q² / (ε₀ m)), рад/с: так быстро «звенит» плазма."""
    return np.sqrt(n * q * q / (EPS0 * m))


# =============================================================================
# 2. ТЕОРИЯ: ДИСПЕРСИОННОЕ УРАВНЕНИЕ [1]
#       1 − ω_p²/ω² − ω_b²/(ω − k v_b)² = 0
#    ω_p — частота плазмы, ω_b — частота пучка (ω_b² = ω_p²·n_b/n_p), k = 2π/λ.
#    Решение ω = ω_r + iγ: если γ > 0, волна растёт как e^(γt). γ — инкремент.
#    В безразмерных W = ω/ω_p, K = k v_b/ω_p, α = n_b/n_p уравнение — многочлен:
#       W⁴ − 2K W³ + (K² − 1 − α) W² + 2K W − K² = 0.
# =============================================================================
def beam_root(K, alpha):
    """Корень уравнения с наибольшей мнимой частью (самый быстрый рост), безразмерный."""
    r = np.roots([1.0, -2.0 * K, K * K - 1.0 - alpha, 2.0 * K, -K * K])
    return r[np.argmax(r.imag)]


def beam_theory(k, alpha, vb, n_p=N_P):
    """Инкремент γ(k) и частота ω(k) для массива k (рад/м). Возвращает (γ, ω) в 1/с."""
    wp = plasma_frequency(n_p)
    W = np.array([beam_root(K, alpha) for K in np.atleast_1d(k) * vb / wp])
    g = np.where(W.imag > 1e-7, W.imag, 0.0)
    return g * wp, W.real * wp


def fastest_wave(alpha, vb, n_p=N_P):
    """Самая быстро растущая волна: (k, γ, ω). Перебор K от 0.5 до 1.5."""
    wp = plasma_frequency(n_p)
    K = np.linspace(0.5, 1.5, 2001)
    g = np.array([beam_root(Ki, alpha).imag for Ki in K])
    i = int(np.argmax(g))
    W = beam_root(K[i], alpha)
    return K[i] * wp / vb, W.imag * wp, W.real * wp


# Теория захвата [2]: волна перестаёт расти, когда электрон пучка в её яме успевает
# качнуться: частота качания ω_B = √(e k E / m) становится ≈ 1.77·γ. Отсюда поле насыщения
#     E_нас = C·γ²·m/(e k),   C = 1.77² = 3.12   (число из одноволновой модели [2]).
C_TRAP = 3.12

GROW = np.exp(2.5)      # γ волны меряем, когда она выросла в e^2.5 ≈ 12 раз (см. measure_growth)


def saturation_theory(gamma, k):
    return C_TRAP * gamma ** 2 * M_E / (E_CHARGE * k)


# =============================================================================
# 3. РАСЧЁТ ЧАСТИЦ (метод «частиц в ячейках», PIC [4])
#    Кусок плазмы длиной L = 8 длин самой быстрой волны, концы склеены в кольцо.
#    Электроны плазмы и электроны пучка — по N слоёв; ионы стоят (ровный фон «+»).
#    Один шаг по времени Δt = 0.1/ω_p:
#      1) считаем, сколько электронов в каждой ячейке сетки (слой делится между двумя
#         соседними узлами долями 1−f и f);
#      2) заряд ρ = e·(n_ионов − n_электронов) → поле по теореме Гаусса dE/dx = ρ/ε₀
#         (через быстрое преобразование Фурье: E_k = ρ_k/(i k ε₀));
#      3) поле в месте каждого слоя (теми же долями);
#      4) закон Ньютона: v ← v − (e/m)·E·Δt,  x ← x + v·Δt  («чехарда»).
#    Затравка: в начале задаём очень слабую волну (поле ~0.2 В/м) для каждой
#    растущей волны кольца — как маленький толчок карандашу, стоящему на острие.
# =============================================================================
class BeamSim:
    def __init__(self, alpha=0.01, vb=1e7, n_p=N_P, N=65536, ng=512, n_waves=8,
                 dt_wp=0.1, seed=1e-5, rng_seed=1, ions=False):
        self.alpha, self.vb, self.n_p, self.N, self.ng = alpha, vb, n_p, N, ng
        self.ions = ions        # False: ионы — неподвижный фон; True: ионы H⁺ двигаются (третий сорт слоёв)
        self.wp = plasma_frequency(n_p)
        self.dt = dt_wp / self.wp
        # самая быстрая волна и длина куска
        self.k0, self.gamma, self.omega = fastest_wave(alpha, vb, n_p)
        self.L = 2 * np.pi * n_waves / self.k0
        self.dx = self.L / ng
        self.n_waves = n_waves
        # волны, которые помещаются на кольце: k_m = 2π m / L
        self.M = 3 * n_waves
        self.k_modes = 2 * np.pi * np.arange(1, self.M + 1) / self.L
        self.gamma_modes, self.omega_modes = beam_theory(self.k_modes, alpha, vb, n_p)
        self.m0 = n_waves - 1                       # номер главной волны в списке (k = k0)
        self.gamma0 = self.gamma_modes[self.m0]     # её инкремент (≈ γ самой быстрой)
        self.v_phase = self.omega_modes[self.m0] / self.k_modes[self.m0]
        self.E_sat_theory = saturation_theory(self.gamma0, self.k_modes[self.m0])
        self.A0 = seed * self.E_sat_theory          # поле затравки, В/м
        # фильтр сглаживания (дважды (1,2,1)/4, как в [4]) и множитель 1/(i k ε₀)
        kk = 2 * np.pi * np.arange(ng // 2 + 1) / self.L
        ks = kk.copy()
        ks[0] = 1.0
        self.green = np.cos(0.5 * kk * self.dx) ** 4 / (1j * ks * EPS0)
        self.green[0] = 0.0
        # слои: равномерно по x; пучок летит со скоростью v_b
        x0 = (np.arange(N) + 0.5) * self.L / N
        dens = np.array([n_p, alpha * n_p])
        drift = np.array([0.0, vb])
        self.w = dens * self.L / N / self.dx         # вклад одного слоя в концентрацию узла
        rng = np.random.default_rng(rng_seed)
        xs, vs = [], []
        for s in range(2):
            xs.append(x0.copy())
            vs.append(np.full(N, drift[s]))
        # затравка: точная растущая волна для каждой неустойчивой волны кольца
        # (смещение слоя ξ = eE/(m(ω − k v_s)²), добавка скорости δv = −i(ω − k v_s)ξ)
        for m in range(self.M):
            if self.gamma_modes[m] <= 0:
                continue
            k = self.k_modes[m]
            Wc = beam_root(k * vb / self.wp, alpha) * self.wp
            Ehat = self.A0 * np.exp(1j * rng.uniform(0, 2 * np.pi))
            for s in range(2):
                d = Wc - k * drift[s]
                xi = E_CHARGE * Ehat / (M_E * d * d)
                ph = np.exp(1j * k * x0)
                xs[s] += np.real(xi * ph)
                vs[s] += np.real(-1j * d * xi * ph)
        if ions:                                     # ионы: сначала стоят ровно, их столько,
            xs.append(x0.copy())                     # чтобы заряд всей плазмы был 0
            vs.append(np.zeros(N))
            self.w_i = (1 + alpha) * n_p * self.L / N / self.dx
        self.x = np.concatenate(xs) % self.L
        self.v = np.concatenate(vs)
        self.elec = slice(0, 2 * N)                  # все электроны (плазма + пучок)
        self.beam = slice(N, 2 * N)
        self.ion = slice(2 * N, 3 * N)
        self.smooth = np.cos(0.5 * kk * self.dx) ** 16          # только для рисования плотности ионов
        self.t = 0.0
        self.solve()
        g = self.gather()
        self.v[self.elec] -= 0.5 * E_CHARGE / M_E * g[self.elec] * self.dt   # «чехарда»: v на полшага назад
        if ions:
            self.v[self.ion] += 0.5 * E_CHARGE / M_P * g[self.ion] * self.dt
        self.K0_beam = 0.5 * M_E * alpha * n_p * vb * vb            # энергия пучка, Дж/м³
        self.hist_t, self.hist_Ek, self.hist_A, self.hist_Kb, self.hist_dni = [], [], [], [], []
        self.record()
        # что измеряем
        self.stage = 0
        self.gamma_meas = None      # γ главной волны по расчёту
        self.meas_modes = None      # (k, γ) для каждой уже измеренной волны по расчёту
        self.meas = {}              # номер волны → измеренный γ
        self.meas_cand = [m for m in range(self.M) if self.gamma_modes[m] >= 0.3 * self.gamma0]
        self.t_meas0 = 0.5 / self.gamma0        # с этого момента рост ровный, отсюда и меряем
        self._j0 = None
        self.sat = None             # момент, когда рост остановился: dict(t, A, j)
        self.t_cav = None           # когда появились каверны (только с подвижными ионами)

    # ---------------------------------------------------------------- шаг
    def solve(self):
        """Шаги 1–2: концентрации в узлах и поле E в узлах."""
        ng = self.ng
        xi = self.x / self.dx
        i = np.minimum(xi.astype(np.int64), ng - 1)
        f = xi - i
        self._i, self._f = i, f
        n_e = np.zeros(ng + 1)
        for s, sl in enumerate((slice(0, self.N), self.beam)):
            c = np.bincount(i[sl], 1 - f[sl], ng + 1) + np.bincount(i[sl] + 1, f[sl], ng + 1)
            c[0] += c[ng]
            n_e[:ng] += c[:ng] * self.w[s]
        if self.ions:                                  # ионы — такие же слои, только заряд «+»
            sl = self.ion
            c = np.bincount(i[sl], 1 - f[sl], ng + 1) + np.bincount(i[sl] + 1, f[sl], ng + 1)
            c[0] += c[ng]
            self.n_i = c[:ng] * self.w_i
        else:                                          # неподвижный ровный фон
            self.n_i = np.full(ng, (1 + self.alpha) * self.n_p)
        rho = E_CHARGE * (self.n_i - n_e[:ng])
        self.Ek = np.fft.rfft(rho) * self.green
        self.E = np.fft.irfft(self.Ek, ng)
        self._Ex = np.append(self.E, self.E[0])

    def gather(self):
        """Шаг 3: поле в месте каждого слоя."""
        return self._Ex[self._i] * (1 - self._f) + self._Ex[self._i + 1] * self._f

    def step(self, n=1):
        """Шаг 4: закон Ньютона, n раз."""
        for _ in range(n):
            g = self.gather()
            self.v[self.elec] -= (E_CHARGE / M_E * self.dt) * g[self.elec]     # электрон: заряд «−»
            if self.ions:
                self.v[self.ion] += (E_CHARGE / M_P * self.dt) * g[self.ion]   # ион H⁺: заряд «+»
            self.x += self.v * self.dt
            self.x %= self.L
            self.t += self.dt
            self.solve()
            self.record()
        self.update_stage()

    def record(self):
        self.hist_t.append(self.t)
        self.hist_Ek.append(2 * self.Ek[1:self.M + 1] / self.ng)   # амплитуды волн, В/м (комплексные)
        self.hist_A.append(abs(self.hist_Ek[-1][self.m0]))         # размах главной волны, В/м
        self.hist_Kb.append(0.5 * M_E * self.alpha * self.n_p * np.mean(self.v[self.beam] ** 2))
        if self.ions:
            d = self.ion_density()
            self.hist_dni.append((np.sqrt(np.mean(d * d)), d.min()))

    def ion_density(self):
        """δn_i/n_i вдоль x (сглажено от шума слоёв): −0.1 значит ионов на 10 % меньше среднего."""
        n0 = (1 + self.alpha) * self.n_p
        return np.fft.irfft(np.fft.rfft(self.n_i / n0 - 1.0) * self.smooth, self.ng)

    # ---------------------------------------------------------------- измерения
    def amplitude(self, m=None):
        """Амплитуда волны номер m (по умолчанию главной), В/м."""
        return abs(self.hist_Ek[-1][self.m0 if m is None else m])

    def spectrum(self):
        return np.abs(self.hist_Ek[-1])

    def beam_loss(self):
        """Какую долю энергии пучок отдал (0…1)."""
        return (self.K0_beam - self.hist_Kb[-1]) / self.K0_beam

    def update_stage(self):
        """Стадии: 0 начало, 1 рост, 2 захват (рост остановился), 3 вихри."""
        A = self.amplitude()
        if self.stage == 0 and A > 30 * self.A0:
            self.stage = 1
        if self.t >= self.t_meas0 and len(self.meas) < len(self.meas_cand):
            self.measure_growth(force=A > 0.05 * self.E_sat_theory)
        if self.stage >= 1 and self.sat is None:
            a = np.array(self.hist_A)
            j = int(np.argmax(a))
            if a[-1] < 0.85 * a[j] and a[j] > 0.3 * self.E_sat_theory:
                self.sat = dict(t=self.hist_t[j], A=a[j], j=j, loss=self.beam_loss())
                if len(self.meas) < len(self.meas_cand):
                    self.measure_growth(force=True)
                self.stage = 2
        if self.stage == 2 and self.sat is not None and self.t > self.sat["t"] + 4 / self.gamma0:
            self.stage = 3
        if self.stage == 3 and self.ions and self.hist_dni[-1][1] < -0.03:   # яма в плотности ионов > 3 %
            self.stage = 4
            self.t_cav = self.t

    def measure_growth(self, force=False):
        """γ из расчёта для каждой растущей волны: наклон прямой ln A(t), начиная с 0.5/γ.
        Каждую волну меряем в тот момент, когда она сама выросла в e^2.5 ≈ 12 раз: быстрые
        волны — раньше, медленные — позже, поэтому зелёные точки появляются по одной.
        force=True: главная волна уже близко к насыщению — меряем все оставшиеся."""
        if self._j0 is None:
            self._j0 = int(np.searchsorted(self.hist_t, self.t_meas0))
        j0, now = self._j0, self.hist_Ek[-1]
        todo = [m for m in self.meas_cand if m not in self.meas
                and (force or abs(now[m]) >= GROW * abs(self.hist_Ek[j0][m]))]
        if not todo:
            return
        t = np.array(self.hist_t[j0:])
        a = np.abs(np.array(self.hist_Ek[j0:]))
        for m in todo:
            self.meas[m] = np.polyfit(t, np.log(a[:, m]), 1)[0]
        self.meas_modes = np.array([(self.k_modes[m], self.meas[m]) for m in sorted(self.meas)])
        self.gamma_meas = self.meas.get(self.m0, self.gamma_meas)

    def run_to_saturation(self, extra=0.0, max_t=None):
        """Счёт без окна: до остановки роста (и ещё extra/γ после)."""
        max_t = max_t or 40 / self.gamma0
        while self.t < max_t and (self.sat is None or self.t < self.sat["t"] + extra / self.gamma0):
            self.step(10)
        return self


# =============================================================================
# 4. ВЫЧИСЛИТЕЛЬНЫЙ ЭКСПЕРИМЕНТ: ТАБЛИЦА НАСЫЩЕНИЯ
#    Для каждого n_b/n_p считаем до остановки роста и записываем поле насыщения.
#    Сравниваем с теорией захвата [2] и с квазилинейной теорией [3].
#    Квазилинейная теория: пучок расплывается по скоростям в ровное «плато» от 0 до v_b;
#    тогда он теряет 2/3 энергии, половина уходит в поле: W_поля = 1/3 энергии пучка.
# =============================================================================
def table_row(s):
    """Строка таблицы из расчёта, досчитанного до остановки роста."""
    E = s.sat["A"] if s.sat else float("nan")
    WE = EPS0 * E * E / 4                              # энергия волны, Дж/м³ (среднее по x)
    return dict(alpha=s.alpha, g_th=s.gamma0, g=s.gamma_meas, E=E, E_th=s.E_sat_theory,
                share=WE / s.K0_beam, t=s.sat["t"] if s.sat else float("nan"),
                loss=s.sat["loss"] if s.sat else float("nan"))


def saturation_table(vb=1e7, alphas=ALPHAS, N=32768, progress=None):
    rows = []
    for i, a in enumerate(alphas):
        if progress:
            progress(i, len(alphas))
        rows.append(table_row(BeamSim(alpha=a, vb=vb, N=N).run_to_saturation()))
    return rows


# =============================================================================
# 5. ПЫЛЕВАЯ ПЛАЗМА: ОПЫТ «ПЛАЗМЕННЫЙ КРИСТАЛЛ-4» НА МКС [5–8]
#    Та же неустойчивость:  пучок электронов  →  поток ионов неона сквозь облако;
#                           электроны плазмы  →  пылинки (заряд −2200e);
#                           волна поля        →  волна плотности пыли.
#    Новое: газ. Ионы сталкиваются с атомами неона, пыль трётся о газ (ν_d ≈ 100 1/с).
#    Поэтому волна растёт, только если поле разряда E больше порога.
#    Как считаем. Пылинки — слои, как в окне 1 (закон Ньютона + трение о газ).
#    Ионы и электроны в тысячи раз быстрее пыли и подстраиваются мгновенно: их действие
#    учтено формулой отклика ε(k) [5, 8]: поле E_k = ρ_k/(i k ε₀ ε(k)), ρ — заряд пыли.
#    Отклик ионов, текущих со скоростью u_i и сталкивающихся с газом, — формула BGK;
#    электроны — больцмановские. Частота волны: ω(ω + iν_d) = ω_pd²/ε(k).
#    Условия — как в статье [8]: неон 40 Па, поле 2.4 В/см, пылинки 3.38 мкм, 10¹¹ м⁻³.
# =============================================================================
M_NE = 20.1797 * AMU               # масса иона неона, кг
PK4 = dict(p=40.0, T_g=300.0, n_e=1.27e14, T_e=8.56 * 11604.5, T_i=0.025 * 11604.5,
           n_d=1.0e11, Z_d=2200.0, d=3.38e-6, m_d=3.1e-14)
ISS = dict(k=3.9e3, vph=(16e-3, 33e-3), nu=105.0, E_cr=152.0, E=240.0)   # измерено на МКС [8]
FIELDS = [150.0, 180.0, 200.0, 240.0, 300.0, 400.0]                     # поле разряда, В/м (ползунок; 1.5 — ниже порога)


def dust_plasma(E=240.0):
    """Все величины пылевой плазмы при поле разряда E (В/м)."""
    P = dict(PK4)
    n_g = P["p"] / (K_B * P["T_g"])                          # концентрация атомов газа
    mu = 43.2 / P["p"]                                       # подвижность иона неона, м²/(В·с)
    a = 0.5 * P["d"]
    v_g = np.sqrt(8 * K_B * P["T_g"] / (np.pi * M_NE))
    n_i = P["n_e"] + P["Z_d"] * P["n_d"]                     # ионов столько, чтобы заряд был 0
    return dict(P, E=E, n_i=n_i, u_i=mu * E,                 # скорость ионов u_i = μE
                nu_in=E_CHARGE / (M_NE * mu),                # столкновения ион–атом, 1/с
                nu_d=1.39 * 4 * np.pi / 3 * a * a * n_g * M_NE * v_g / P["m_d"],   # трение пыли
                w_pd=plasma_frequency(P["n_d"], P["m_d"], P["Z_d"] * E_CHARGE),
                lDe=np.sqrt(EPS0 * K_B * P["T_e"] / (P["n_e"] * E_CHARGE ** 2)),
                lDi=np.sqrt(EPS0 * K_B * P["T_i"] / (n_i * E_CHARGE ** 2)),
                vTi=np.sqrt(K_B * P["T_i"] / M_NE))


def dust_response(k, d):
    """ε(k): как электроны и текущие ионы экранируют заряд пыли (ω ≈ 0, ионы — BGK)."""
    from scipy.special import wofz
    k = np.asarray(k, dtype=float)
    s = np.sqrt(2.0) * k * d["vTi"]
    z = (-k * d["u_i"] + 1j * d["nu_in"]) / s
    Z = 1j * np.sqrt(np.pi) * wofz(z)
    chi_i = (1 + z * Z) / (1 + 1j * d["nu_in"] / s * Z) / (k * d["lDi"]) ** 2
    return 1 + 1 / (k * d["lDe"]) ** 2 + chi_i


def dust_omega(k, d):
    """ω = ω_r + iγ пылевой волны: корень ω(ω + iν_d) = ω_pd²/ε(k)."""
    nu = d["nu_d"]
    return -0.5j * nu + np.sqrt(d["w_pd"] ** 2 / dust_response(k, d) - 0.25 * nu * nu + 0j)


def dust_fastest(d):
    k = np.linspace(0.3, 25, 4000) * 1e3
    w = dust_omega(k, d)
    i = int(np.argmax(w.imag))
    return k[i], w[i].imag, w[i].real


def dust_threshold():
    """Порог по полю: самое слабое поле разряда, при котором волна растёт (В/м)."""
    lo, hi = 50.0, 400.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if dust_fastest(dust_plasma(mid))[1] > 0:
            hi = mid
        else:
            lo = mid
    return hi


class DustSim:
    def __init__(self, E=240.0, N=65536, ng=512, n_waves=8, dt_w=0.1, seed=1e-3, rng_seed=1):
        d = self.d = dust_plasma(E)
        self.N, self.ng = N, ng
        self.q, self.m = -d["Z_d"] * E_CHARGE, d["m_d"]
        self.dt = dt_w / d["w_pd"]
        self.k0, self.gamma, self.omega = dust_fastest(d)
        if self.gamma <= 0:                                    # ниже порога: длина куска как при 2.4 В/см
            self.k0 = dust_fastest(dust_plasma(240.0))[0]
        self.L = 2 * np.pi * n_waves / self.k0
        self.dx = self.L / ng
        self.M = 3 * n_waves
        self.k_modes = 2 * np.pi * np.arange(1, self.M + 1) / self.L
        w = dust_omega(self.k_modes, d)
        self.gamma_modes, self.omega_modes = w.imag, w.real
        self.m0 = n_waves - 1
        self.gamma0 = self.gamma_modes[self.m0]
        self.v_phase = self.omega_modes[self.m0] / self.k_modes[self.m0]
        kk = 2 * np.pi * np.arange(ng // 2 + 1) / self.L
        ks = kk.copy()
        ks[0] = 1.0
        self.green = np.cos(0.5 * kk * self.dx) ** 4 / (1j * ks * EPS0 * dust_response(ks, d))
        self.green[0] = 0.0
        self.smooth = np.cos(0.5 * kk * self.dx) ** 16            # только для рисования плотности
        rng = np.random.default_rng(rng_seed)
        x0 = (np.arange(N) + 0.5) * self.L / N
        x = x0.copy()
        for m in range(self.M):                                    # затравка: δn/n = 10⁻³
            x += seed / self.k_modes[m] * np.cos(self.k_modes[m] * x0 + rng.uniform(0, 2 * np.pi))
        self.x = x % self.L
        v_th = np.sqrt(K_B * d["T_g"] / self.m)                    # пылинки при температуре газа
        self.v = v_th * _quiet_gaussian(N)
        nu = d["nu_d"] * self.dt
        self._a = (1 - 0.5 * nu) / (1 + 0.5 * nu)                  # трение о газ
        self._b = self.q / self.m * self.dt / (1 + 0.5 * nu)
        self.t = 0.0
        self.solve()
        self.v -= 0.5 * self.q / self.m * self.dt * self.gather()
        self.hist_t, self.hist_a = [], []
        self.record()
        self.t_seed = 4.0 / max(d["nu_d"], 0.3 * d["w_pd"])        # время, пока «устаканится» затравка
        self.stage, self.gamma_meas, self.sat, self.meas_modes = 0, None, None, None
        self.meas = {}              # номер волны → измеренный γ
        # меряем волны, которые растут не медленнее 0.75·γ главной (у медленных рост за это время
        # мал и наклон неточный); близко к порогу — только главную
        self.meas_cand = ([m for m in range(self.M) if self.gamma_modes[m] >= 0.75 * self.gamma0]
                          if self.gamma0 > 3.0 else [self.m0])
        self._j0, self._tot_max = None, None
        self.crest_v, self._prof, self._vc = None, None, []

    def solve(self):
        ng = self.ng
        xi = self.x / self.dx
        i = np.minimum(xi.astype(np.int64), ng - 1)
        f = xi - i
        self._i, self._f = i, f
        c = np.bincount(i, 1 - f, ng + 1) + np.bincount(i + 1, f, ng + 1)
        c[0] += c[ng]
        self.dn = np.fft.rfft(c[:ng] * ng / self.N - 1.0)       # δn_d/n_d по волнам
        self.Ek = self.q * self.d["n_d"] * self.dn * self.green
        self.E = np.fft.irfft(self.Ek, ng)
        self._Ex = np.append(self.E, self.E[0])

    def gather(self):
        return self._Ex[self._i] * (1 - self._f) + self._Ex[self._i + 1] * self._f

    def step(self, n=1):
        for _ in range(n):
            self.v = self._a * self.v + self._b * self.gather()
            self.x += self.v * self.dt
            self.x %= self.L
            self.t += self.dt
            self.solve()
            self.record()
        self.update()

    def record(self):
        self.hist_t.append(self.t)
        self.hist_a.append(2 * np.abs(self.dn[1:self.M + 1]) / self.ng)

    def density(self):
        """n_d/n_d0 вдоль x (сглаженная)."""
        return 1 + np.fft.irfft(self.dn * self.smooth, self.ng)

    def amplitude(self):
        return self.hist_a[-1][self.m0]

    def update(self):
        """Стадии: 0 начало, 1 рост, 2 гребни, 3 рост остановился."""
        A = self.amplitude()
        if self.stage == 0 and self.t > self.t_seed:
            self.stage = 1
        if self.stage >= 1 and len(self.meas) < len(self.meas_cand):
            # каждая волна — когда выросла в 12 раз; все оставшиеся — когда главная дошла до
            # δn/n = 0.03 (рост ещё ровный), а ниже порога (волна не растёт) — через 0.6 с
            t_end = self.t_seed + 0.6 if self.gamma0 <= 0 else 4.0
            self.measure_growth(force=(self.gamma0 > 0 and A > 0.03) or self.t > t_end)
        # стадии 2–3 — по общей неровности облака (все волны вместе): δn/n_rms = √(Σ a²/2)
        tot = float(np.sqrt(0.5 * np.sum(self.hist_a[-1] ** 2)))
        if self.stage >= 1 and (self._tot_max is None or tot > self._tot_max[1]):
            self._tot_max = (self.t, tot)
        if self.stage == 1 and tot > 0.3:              # пыль собралась в плотные гребни
            self.stage = 2
        if self.stage == 2 and self.sat is None and tot < 0.85 * self._tot_max[1]:
            self.sat = dict(t=self._tot_max[0], A=self._tot_max[1])     # рост остановился
            self.stage = 3
        if self.stage >= 1:
            self.crest_speed()

    def measure_growth(self, force=False):
        """γ из расчёта: наклон прямой ln(δn/n) от t, начиная с конца затравки. Каждую волну
        меряем, когда она выросла в e^2.5 ≈ 12 раз (как в окне 1); force — все оставшиеся."""
        if self._j0 is None:
            self._j0 = int(np.searchsorted(self.hist_t, self.t_seed))
        j0, now = self._j0, self.hist_a[-1]
        todo = [m for m in self.meas_cand if m not in self.meas
                and (force or now[m] >= GROW * self.hist_a[j0][m])]
        if not todo:
            return
        t = np.array(self.hist_t[j0:])
        a = np.array(self.hist_a[j0:])
        for m in todo:
            self.meas[m] = np.polyfit(t, np.log(a[:, m]), 1)[0]
        self.meas_modes = np.array([(self.k_modes[m], self.meas[m]) for m in sorted(self.meas)])
        self.gamma_meas = self.meas.get(self.m0, self.gamma_meas)

    def crest_speed(self):
        """Скорость гребней относительно облака: на сколько сдвинулся профиль плотности
        за 10 мс (по максимуму корреляции). Как измеряют по видео на МКС [8]."""
        a = self.density() - 1
        if self._prof is None:
            self._prof = (self.t, a)
            return
        t0, a0 = self._prof
        if self.t - t0 < 0.01:
            return
        ng = self.ng
        cc = np.fft.irfft(np.conj(np.fft.rfft(a0)) * np.fft.rfft(a), ng)
        j = int(np.argmax(cc))
        cm, c0, cp = cc[j - 1], cc[j], cc[(j + 1) % ng]
        den = cm - 2 * c0 + cp
        frac = 0.5 * (cm - cp) / den if den != 0 else 0.0
        shift = ((j + frac + ng // 2) % ng - ng // 2) * self.dx
        self._vc.append((self.t, shift / (self.t - t0) - float(np.mean(self.v))))
        self._prof = (self.t, a)
        self.crest_v = float(np.median([v for t, v in self._vc if t > self.t - 0.3]))


def _quiet_gaussian(n):
    """«Тихий старт» [4]: n скоростей с точным нормальным распределением (σ = 1).
    Квантили (j + ½)/n переставлены в бит-обратном порядке, чтобы скорости не были
    связаны с координатами (иначе в облаке сразу появляется лишний шум)."""
    from scipy.special import ndtri
    bits = int(np.ceil(np.log2(n)))
    j = np.arange(n)
    r = np.zeros(n, dtype=np.int64)
    for _ in range(bits):
        r = (r << 1) | (j & 1)
        j >>= 1
    return ndtri((r + 0.5) / (1 << bits))


# =============================================================================
# 6. ОКНА
# =============================================================================
STAGES = [
    ("1. НАЧАЛО",
     "Пучок летит через плазму почти ровно. Мы задали очень слабую волну (поле {A0}) — "
     "как маленький толчок карандашу на острие. Дальше она растёт сама."),
    ("2. РОСТ",
     "Волна бежит чуть медленнее пучка. Там, где поле тормозит электроны пучка, они "
     "задерживаются и собираются в сгустки. Тормозясь, они отдают энергию волне, и волна "
     "растёт как e^(γt) — на графике 3 это прямая линия."),
    ("3. ЗАХВАТ: РОСТ ОСТАНОВИЛСЯ",
     "Волна стала такой сильной, что электроны пучка больше не обгоняют её, а застряли "
     "в её «ямах» и качаются там: на графике 1 оранжевые полосы закручиваются в петли. "
     "Рост остановился."),
    ("4. ВИХРИ",
     "Запертые электроны крутятся в ямах «вихрями»: полоборота отдают энергию волне, "
     "полоборота забирают. Волна больше не растёт, пучок расплылся по скоростям. "
     "На графике 5 появились новые волны — начинается турбулентность."),
    ("5. КАВЕРНЫ (СОЛИТОНЫ)",
     "Ионы пришли в движение. Поле собралось в отдельные сгустки и выдавливает плазму: в плотности "
     "ионов появились ямы (розовая линия на графике 2, сейчас до {dnmin}), а поле заперто в этих ямах. "
     "Это каверны, или ленгмюровские солитоны. Потом поле в них гаснет, отдав энергию электронам, "
     "а ямы остаются."),
]


def fmt_si(x, unit, digits=3):
    """Число с приставкой: 19600 В/м → «19.6 кВ/м»."""
    if not np.isfinite(x):
        return "—"
    for f, p in ((1e9, "Г"), (1e6, "М"), (1e3, "к"), (1, ""), (1e-3, "м"), (1e-6, "мк"), (1e-9, "н")):
        if abs(x) >= f or f == 1e-9:
            return f"{x / f:.{digits}g} {p}{unit}"


def sci(x, d=3):
    if x is None or not np.isfinite(x):
        return "—"
    e = int(np.floor(np.log10(abs(x))))
    sup = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")
    return f"{x / 10 ** e:.{d - 1}f}·10{str(e).translate(sup)}"


class ListSlider:
    """Ползунок по списку значений."""

    def __init__(self, fig, rect, label, values, init, fmt):
        from matplotlib.widgets import Slider
        self.values, self.fmt = list(values), fmt
        ax = fig.add_axes(rect)
        self.s = Slider(ax, label, 0, len(values) - 1, valinit=self.values.index(init), valstep=1,
                        color=COL["slider"], track_color=COL["track"])
        self.s.label.set_fontsize(10)
        if hasattr(self.s, "vline"):              # красная метка начального значения не нужна
            self.s.vline.set_visible(False)
        self.s.valtext.set_text(fmt(init))
        self.s.on_changed(lambda i: self.s.valtext.set_text(fmt(self.val)))

    @property
    def val(self):
        return self.values[int(round(self.s.val))]


def _style():
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9.5, "axes.titlesize": 10.5, "axes.titleweight": "bold",
                         "axes.edgecolor": COL["edge"], "axes.labelcolor": COL["text"],
                         "axes.titlecolor": COL["text"], "text.color": COL["text"],
                         "xtick.color": COL["text2"], "ytick.color": COL["text2"],
                         "axes.facecolor": COL["axes"], "figure.facecolor": COL["bg"],
                         "savefig.facecolor": COL["bg"], "legend.edgecolor": COL["edge"],
                         "axes.grid": True, "grid.color": COL["grid"], "grid.linewidth": 0.8,
                         "toolbar": "None"})
    return plt


def matplotlib_cmap(name, bad):
    """Палитра для «камеры»; ещё не снятые столбики (NaN) — цветом фона."""
    import matplotlib
    return matplotlib.colormaps[name].with_extremes(bad=bad)


def _rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], dtype=float)


USE_BLIT = True


class _Blitter:
    """Быстрая перерисовка (blit): неподвижную часть окна запоминаем один раз,
    а в каждом кадре рисуем заново только то, что меняется (точки, линии, текст)."""

    def __init__(self, fig, artists, regions=None):
        self.fig, self.artists, self.bg = fig, artists, None
        self.regions = regions      # какие области окна обновлять на экране (оси); None — всё окно
        self.ok = USE_BLIT and getattr(fig.canvas, "supports_blit", False)
        if self.ok:
            for a in artists:
                a.set_animated(True)
            fig.canvas.mpl_connect("draw_event", self._on_draw)

    def _on_draw(self, _event):
        if not hasattr(self.fig.canvas, "copy_from_bbox"):     # окно уже закрыто
            return
        self.bg = self.fig.canvas.copy_from_bbox(self.fig.bbox)
        for a in self.artists:
            self.fig.draw_artist(a)

    def full(self):
        """Полная перерисовка (после смены осей или параметров)."""
        self.bg = None
        self.fig.canvas.draw_idle()

    def frame(self):
        """Кадр: только меняющиеся части."""
        if not self.ok or self.bg is None or not hasattr(self.fig.canvas, "restore_region"):
            self.fig.canvas.draw_idle()
            return
        c = self.fig.canvas
        c.restore_region(self.bg)
        for a in self.artists:
            self.fig.draw_artist(a)
        if self.regions:                      # на экран копируем только графики, а не всё окно
            for r in self.regions:
                c.blit(r.bbox.expanded(1.02, 1.04))
        else:
            c.blit(self.fig.bbox)


class BeamWindow:
    """Окно 1: пучок электронов в плазме."""

    def __init__(self):
        from matplotlib.widgets import Button
        plt = self.plt = _style()
        self.fig = fig = plt.figure(figsize=(14.5, 8.4))
        try:
            fig.canvas.manager.set_window_title("Пучок электронов в плазме (И11)")
        except Exception:
            pass
        fig.text(0.012, 0.972, "Пучок электронов летит через плазму (вариант И11)", fontsize=14,
                 weight="bold", color=COL["text"])
        self.t_sub = fig.text(0.012, 0.942, "", fontsize=9.5, color=COL["text2"])
        # --- графики
        self.ax_ph = fig.add_axes([0.06, 0.525, 0.50, 0.345])
        self.ax_E = fig.add_axes([0.06, 0.37, 0.50, 0.115], sharex=self.ax_ph)
        self.ax_gr = fig.add_axes([0.64, 0.68, 0.345, 0.22])
        self.ax_gk = fig.add_axes([0.64, 0.375, 0.345, 0.22])
        self.ax_sp = fig.add_axes([0.64, 0.07, 0.345, 0.22], sharex=self.ax_gk)
        self.ax_ph.set_title("1. Фазовый портрет: где слой (x) и как быстро летит (v)", loc="left")
        self.ax_E.set_title("2. Поле волны E вдоль трубки", loc="left")
        self.ax_gr.set_title("3. Как растёт волна", loc="left")
        self.ax_gk.set_title("4. Инкремент γ(k): как быстро растёт волна каждой длины", loc="left")
        self.ax_sp.set_title("5. Спектр волн сейчас: какие волны есть и какой силы", loc="left")
        self.ax_ph.tick_params(labelbottom=False)
        self.ax_ph.grid(False)
        self.ax_E.set_xlabel("x — координата вдоль трубки, см")
        self.ax_gr.set_xlabel("время t, нс")
        self.ax_gr.set_ylabel("поле волны, В/м")
        self.ax_gr.set_yscale("log")
        self.ax_gk.set_ylabel("γ, 10⁸ 1/с")
        self.ax_gk.tick_params(labelbottom=False)
        self.ax_sp.set_xlabel("волновое число k = 2π/λ, 1/см")
        self.ax_sp.set_ylabel("поле волны, В/м")
        self.ax_sp.set_yscale("log")
        # подписи цветов над фазовым портретом
        for x, txt, c in ((0.06, "● электроны плазмы", COL["plasma"]), (0.19, "● электроны пучка", COL["beam"])):
            fig.text(x, 0.905, txt, color=c, fontsize=10, weight="bold")
        # художники
        self.im = self.ax_ph.imshow(np.zeros((2, 2, 3), np.uint8), origin="lower", aspect="auto",
                                    interpolation="bilinear")
        self.ln_vb = self.ax_ph.axhline(1, color=COL["beam"], ls="--", lw=0.8, alpha=0.7)
        self.ln_E, = self.ax_E.plot([], [], color=COL["field"], lw=1.8)
        self.ax_Ei = self.ax_E.twinx()               # правая шкала: плотность ионов (если ионы подвижны)
        self.ax_Ei.grid(False)
        self.ax_Ei.tick_params(axis="y", colors=COL["ion"], labelsize=8.5)
        self.ln_ni, = self.ax_Ei.plot([], [], color=COL["ion"], lw=1.6)
        self.ax_E.axhline(0, color=COL["zero"], lw=0.8)
        self.ln_gr, = self.ax_gr.plot([], [], color=COL["field"], lw=3.2, label="расчёт частиц")
        self.ln_gr_th, = self.ax_gr.plot([], [], "--", color=COL["theory"], lw=1.3, label="теория: рост как e^(γt)")
        self.ln_sat_th = self.ax_gr.axhline(1, color=COL["text2"], ls=":", lw=1.2,
                                            label="теория захвата: здесь рост остановится")
        self.pt_sat, = self.ax_gr.plot([], [], "o", color=COL["text"], ms=7)
        self.t_sat = self.ax_gr.text(0, 0, "", fontsize=9, color=COL["text"])
        self.ax_gr.legend(loc="lower right", fontsize=8.3, framealpha=0.9)
        self.ln_gk, = self.ax_gk.plot([], [], color=COL["theory"], lw=2, label="теория (уравнение из задания)")
        self.pt_gk, = self.ax_gk.plot([], [], "o", color=COL["field"], ms=7, label="расчёт частиц")
        self.t_gk = self.ax_gk.text(0.98, 0.06, "", transform=self.ax_gk.transAxes, ha="right",
                                    fontsize=8.5, color=COL["text2"])
        self.ax_gk.legend(loc="upper right", fontsize=8.3, framealpha=0.9)
        self.ln_sp = self.ax_sp.vlines([], [], [], color=COL["field"], lw=3)
        self.ln_sp0 = self.ax_sp.vlines([], [], [], color=COL["theory"], lw=4)
        # --- текст «что происходит сейчас» и числа
        box = fig.add_axes([0.012, 0.012, 0.565, 0.195], facecolor=COL["panel"])
        box.set_xticks([]), box.set_yticks([]), box.grid(False)
        for sp in box.spines.values():
            sp.set_visible(False)
        self.t_head = fig.text(0.022, 0.185, "", fontsize=11.5, weight="bold", color=COL["text"], va="top")
        self.t_body = fig.text(0.022, 0.155, "", fontsize=9.6, color=COL["text"], va="top", linespacing=1.4)
        self.t_num = fig.text(0.375, 0.188, "", fontsize=9.3, family="DejaVu Sans Mono", color=COL["text"],
                              va="top", linespacing=1.45)
        # --- управление
        self.s_a = ListSlider(fig, [0.07, 0.272, 0.11, 0.022], "n_b/n_p", ALPHAS, 0.01, lambda v: f"{v:g}")
        self.s_v = ListSlider(fig, [0.07, 0.236, 0.11, 0.022], "v_b", VBS, 1e7,
                              lambda v: f"{v / 1e6:g}·10⁶ м/с")
        self.s_sp = ListSlider(fig, [0.475, 0.272, 0.06, 0.022], "скорость", [2, 5, 10, 20, 40], 10,
                               lambda v: f"×{v}")
        self.s_a.s.on_changed(lambda _: self.reset())
        self.s_v.s.on_changed(lambda _: self.reset())
        self.buttons = []
        for rect, label, fn in (([0.27, 0.266, 0.075, 0.032], "Пуск / пауза", self.toggle),
                                ([0.35, 0.266, 0.06, 0.032], "Заново", self.reset),
                                ([0.27, 0.228, 0.11, 0.032], "Таблица насыщения", self.table),
                                ([0.385, 0.228, 0.095, 0.032], "Ионы подвижны: нет", self.toggle_ions),
                                ([0.485, 0.228, 0.087, 0.032], "Как на МКС →", self.open_dust)):
            b = Button(fig.add_axes(rect), label, color=COL["button"], hovercolor=COL["button_hover"])
            b.label.set_fontsize(9.5)
            b.on_clicked(lambda _e, f=fn: f())
            self.buttons.append(b)
        self.blit = _Blitter(fig, [self.im, self.ln_E, self.ln_ni, self.ln_gr, self.pt_sat, self.t_sat,
                                   self.pt_gk, self.t_gk, self.ln_sp, self.ln_sp0,
                                   self.t_head, self.t_body, self.t_num],
                             regions=[self.ax_ph, self.ax_E, self.ax_Ei, self.ax_gr, self.ax_gk, self.ax_sp, box])
        self.E_lim = None
        self.running = False
        self.ions = False           # ионы: False — стоят (основной режим), True — подвижные H⁺ (каверны)
        self.reset()
        self.timer = fig.canvas.new_timer(interval=40)
        self.timer.add_callback(self.tick)
        self.timer.start()

    # ---------------------------------------------------------------- управление
    def toggle(self):
        self.running = not self.running

    def toggle_ions(self):
        """Ионы стоят ↔ ионы H⁺ подвижны (тогда счёт дольше: видно каверны)."""
        self.ions = not self.ions
        self.buttons[3].label.set_text("Ионы подвижны: да" if self.ions else "Ионы подвижны: нет")
        self.s_sp.s.set_val(self.s_sp.values.index(40 if self.ions else 10))
        self.reset()

    def reset(self):
        # с подвижными ионами слоёв 3 × 32768 (а не 2 × 65536), чтобы долгий счёт шёл быстрее
        self.sim = s = BeamSim(alpha=self.s_a.val, vb=self.s_v.val, ions=self.ions,
                               N=32768 if self.ions else 65536)
        self.running = False
        X = 100 * s.L
        vb = s.vb
        self.vmin, self.vmax = -0.45 * vb, 1.65 * vb
        self.im.set_extent([0, X, self.vmin / 1e6, self.vmax / 1e6])
        self.ax_ph.set_xlim(0, X)
        self.ax_ph.set_ylim(self.vmin / 1e6, self.vmax / 1e6)
        self.ax_ph.set_ylabel("скорость v, 10⁶ м/с")
        self.ln_vb.set_ydata([vb / 1e6] * 2)
        self.xg = np.arange(s.ng) * s.dx * 100
        # рост: оси и теория
        T = 2.4 * np.log(s.E_sat_theory / s.A0) / s.gamma0
        if self.ions:                                # ионы медленные: каверны появляются позже
            T *= 4
        self.T_view = T
        self.ax_gr.set_xlim(0, T * 1e9)
        self.ax_gr.set_ylim(s.A0 / 3, s.E_sat_theory * 4)
        tt = np.linspace(0, np.log(s.E_sat_theory / s.A0) / s.gamma0 * 1.15, 50)
        self.ln_gr_th.set_data(tt * 1e9, s.A0 * np.exp(s.gamma0 * tt))
        self.ln_sat_th.set_ydata([s.E_sat_theory] * 2)
        self.pt_sat.set_data([], [])
        self.t_sat.set_text("")
        # γ(k): теория
        kk = np.linspace(0.02, 2.2, 400) * s.k0
        g, _ = beam_theory(kk, s.alpha, s.vb)
        self.ln_gk.set_data(kk / 100, g / 1e8)
        self.ax_gk.set_xlim(0, 2.2 * s.k0 / 100)
        self.ax_gk.set_ylim(0, 1.3 * g.max() / 1e8)
        self.pt_gk.set_data([], [])
        self.ax_sp.set_ylim(s.A0 / 10, s.E_sat_theory * 4)
        self.ax_E.set_title("2. Поле волны E (зелёная) и плотность ионов δn_i/n_i, % (розовая, шкала справа)"
                            if self.ions else "2. Поле волны E вдоль трубки", loc="left")
        self.ln_ni.set_visible(self.ions)
        self.ax_Ei.set_visible(self.ions)
        self.ni_lim = None
        self.t_sub.set_text(
            f"Плазма: n_p = 10¹⁶ м⁻³, ионы {'H⁺ подвижны' if self.ions else 'стоят'}.  Пучок: n_b/n_p = {s.alpha:g}, v_b = {s.vb / 1e6:g}·10⁶ м/с.  "
            f"Кусок плазмы L = {100 * s.L:.2f} см = 8 длин самой быстрой волны (λ = {200 * np.pi / s.k0:.2f} см), "
            f"концы склеены в кольцо.  Слоёв: {3 if self.ions else 2} × {s.N}.")
        self.E_lim = None
        self.update()
        self.blit.full()

    def tick(self):
        if not self.plt.fignum_exists(self.fig.number):     # окно закрыли — останавливаем таймер
            self.timer.stop()
            return
        if not self.running:
            return
        s = self.sim
        s.step(self.s_sp.val)
        longer = s.t > self.T_view
        if longer:                               # ось времени кончилась — растягиваем в 1.5 раза
            self.T_view *= 1.5
            self.ax_gr.set_xlim(0, self.T_view * 1e9)
        if self.update() or longer:
            self.blit.full()
        else:
            self.blit.frame()

    # ---------------------------------------------------------------- рисование
    def phase_image(self, nx=560, nv=300):
        s = self.sim
        img = np.empty((nv, nx, 3))
        img[:] = _rgb(COL["panel"])
        for sl, c, full in ((slice(0, s.N), COL["plasma"], 40.0), (s.beam, COL["beam"], 8.0)):
            ix = (s.x[sl] / s.L * nx).astype(int)
            iv = ((s.v[sl] - self.vmin) / (self.vmax - self.vmin) * nv).astype(int)
            ok = (iv >= 0) & (iv < nv) & (ix >= 0) & (ix < nx)
            cnt = np.bincount(iv[ok] * nx + ix[ok], minlength=nx * nv).reshape(nv, nx)
            a = np.sqrt(np.minimum(cnt / (s.N / (nx * nv) * full), 1.0))[..., None] * 0.95
            img += a * (_rgb(c) - img)
        return img.astype(np.uint8)

    def update(self):
        s = self.sim
        self.im.set_data(self.phase_image())
        # поле
        Em = max(np.abs(s.E).max(), 1e-12)
        rescale = self.E_lim is None or Em > self.E_lim or Em < self.E_lim / 5
        if rescale:                                  # ось поля меняем, только когда волна сильно выросла
            self.E_lim = 1.6 * Em
            unit, self.E_f = ("кВ/м", 1e3) if self.E_lim > 300 else ("В/м", 1.0)
            self.ax_E.set_ylim(-self.E_lim / self.E_f, self.E_lim / self.E_f)
            self.ax_E.set_ylabel(f"E, {unit}")
        self.ln_E.set_data(self.xg, s.E / self.E_f)
        if s.ions:                                   # плотность ионов, %
            d = 100 * s.ion_density()
            dm = max(np.abs(d).max(), 1e-9)
            if self.ni_lim is None or dm > self.ni_lim or (dm < self.ni_lim / 5 and self.ni_lim > 2):
                self.ni_lim = max(1.4 * dm, 2.0)
                self.ax_Ei.set_ylim(-self.ni_lim, self.ni_lim)
                rescale = True
            self.ln_ni.set_data(self.xg, d)
        # рост
        t = np.array(s.hist_t)
        a = np.array(s.hist_A)
        if len(t) > 4000:                        # для рисования хватит 4000 точек
            j = len(t) // 4000 + 1
            t, a = t[::j], a[::j]
        self.ln_gr.set_data(t * 1e9, a)
        if s.sat:
            self.pt_sat.set_data([s.sat["t"] * 1e9], [s.sat["A"]])
            self.t_sat.set_position((s.sat["t"] * 1e9, s.sat["A"] * 1.6))
            self.t_sat.set_text(f"  рост остановился: {fmt_si(s.sat['A'], 'В/м')}")
        # γ(k): точки расчёта
        if s.meas_modes is not None:
            self.pt_gk.set_data(s.meas_modes[:, 0] / 100, s.meas_modes[:, 1] / 1e8)
        else:
            self.pt_gk.set_data([], [])
        self.t_gk.set_text("" if len(s.meas) == len(s.meas_cand)
                           else "точка появляется, когда волна выросла в 12 раз")
        # спектр
        A = s.spectrum()
        lo = s.A0 / 10
        k = s.k_modes / 100
        self.ln_sp.set_segments([[(ki, lo), (ki, max(ai, lo))] for ki, ai in zip(k, A)])
        self.ln_sp0.set_segments([[(k[s.m0], lo), (k[s.m0], max(A[s.m0], lo))]])
        # текст
        head, body = STAGES[s.stage]
        self.t_head.set_text(head)
        dnmin = f"{100 * s.hist_dni[-1][1]:.0f} %" if s.ions else ""
        self.t_body.set_text(_wrap(body.format(A0=fmt_si(s.A0, "В/м"), dnmin=dnmin), 62))
        gm = s.gamma_meas
        L = [f"время t            {s.t * 1e9:6.1f} нс",
             f"поле волны         {fmt_si(s.amplitude(), 'В/м')}",
             f"γ теория           {sci(s.gamma0)} 1/с",
             f"γ расчёт           " + (f"{sci(gm)} 1/с ({(gm / s.gamma0 - 1) * 100:+.1f} %)" if gm else "измеряется…"),
             f"поле насыщения     теория {fmt_si(s.E_sat_theory, 'В/м')}",
             f"                   расчёт " + (fmt_si(s.sat['A'], 'В/м') if s.sat else "—"),
             f"пучок отдал        {max(s.beam_loss(), 0) * 100:.1f} % энергии",
             (f"ионы: самая глубокая яма {100 * s.hist_dni[-1][1]:+.0f} %" if s.ions else "ионы стоят")]
        self.t_num.set_text("\n".join(L))
        return rescale

    # ---------------------------------------------------------------- кнопки
    def table(self):
        self.running = False
        self.table_win = TableWindow(self.s_v.val)     # ссылку храним, иначе окно остановится

    def open_dust(self):
        self.running = False
        self.dust = DustWindow()


def _wrap(text, n):
    import textwrap
    return "\n".join(textwrap.wrap(text, n))


class TableWindow:
    """Вычислительный эксперимент: поле насыщения при разных n_b/n_p.
    В окне расчёты идут по кусочкам (по таймеру), строки таблицы появляются по одной,
    и окна программы при этом не зависают."""

    COLS = ["n_b/n_p", "γ теория,\n10⁸ 1/с", "γ расчёт,\n10⁸ 1/с", "E_нас расчёт,\nкВ/м",
            "E_нас теория\nзахвата, кВ/м", "отличие", "доля энергии\nпучка в поле"]

    def __init__(self, vb=1e7, rows=None, show=True, alphas=ALPHAS, N=32768):
        plt = self.plt = _style()
        self.vb, self.alphas, self.N = vb, list(alphas), N
        self.fig = fig = plt.figure(figsize=(12.5, 6.4))
        try:
            fig.canvas.manager.set_window_title("Таблица насыщения")
        except Exception:
            pass
        fig.text(0.015, 0.95, f"Вычислительный эксперимент: поле насыщения при разных n_b/n_p  "
                              f"(v_b = {vb / 1e6:g}·10⁶ м/с)", fontsize=13, weight="bold")
        self.msg = fig.text(0.015, 0.90, "", fontsize=10, color=COL["text2"])
        # теория известна сразу: γ и поле захвата для самой быстрой волны
        self.theory = []
        for a in self.alphas:
            k0, g0, _ = fastest_wave(a, vb)
            self.theory.append((g0, saturation_theory(g0, k0)))
        ax = fig.add_axes([0.015, 0.05, 0.60, 0.80])
        ax.axis("off")
        cells = [[f"{a:g}", f"{g / 1e8:.2f}", "…", "…", f"{E / 1e3:.2f}", "…", "…"]
                 for a, (g, E) in zip(self.alphas, self.theory)]
        self.tb = tb = ax.table(cellText=cells, colLabels=self.COLS, loc="upper center", cellLoc="center")
        tb.auto_set_font_size(False)
        tb.set_fontsize(10)
        tb.scale(1, 2.3)
        for (i, j), c in tb.get_celld().items():
            c.set_edgecolor(COL["cell_edge"])
            c.set_facecolor(COL["cell"])
            if i == 0:
                c.set_facecolor(COL["cell_head"])
                c.set_text_props(weight="bold")
        ax.text(0.0, 0.40, _wrap(
            "Теория захвата [2]: рост останавливается, когда электрон пучка в яме волны успевает "
            "качнуться (частота качания ≈ 1.77γ). Отсюда E_нас = 3.12·γ²m/(ek): поле насыщения растёт "
            "как γ², то есть как (n_b/n_p)^(2/3). Теория выведена для слабого пучка (n_b/n_p ≪ 1), поэтому "
            "при 0.02 и 0.05 расчёт уходит ниже неё.", 95), transform=ax.transAxes, fontsize=9.5, va="top")
        ax.text(0.0, 0.20, _wrap(
            "Квазилинейная теория [3] (пучок расплывается в ровное «плато» скоростей от 0 до v_b) даёт "
            "долю энергии пучка в поле 1/3 = 33 %. У нас в момент насыщения меньше: холодный пучок "
            "останавливает захват в одну волну раньше, чем пучок успевает расплыться.", 95),
            transform=ax.transAxes, fontsize=9.5, va="top")
        ax2 = self.ax2 = fig.add_axes([0.70, 0.13, 0.28, 0.70])
        a = np.array(self.alphas)
        aa = np.geomspace(a.min() * 0.8, a.max() * 1.25, 50)
        Et0 = self.theory[0][1]
        ax2.loglog(aa, Et0 * (aa / a[0]) ** (2 / 3) / 1e3, "--", color=COL["theory"],
                   label="теория захвата: ∝ (n_b/n_p)^(2/3)")
        self.pts, = ax2.loglog([], [], "o", color=COL["field"], ms=8, label="расчёт частиц")
        ax2.set_ylim(Et0 / 1e3 * 0.5, self.theory[-1][1] / 1e3 * 1.6)
        from matplotlib.ticker import FuncFormatter
        for axis in (ax2.xaxis, ax2.yaxis):
            axis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
            axis.set_minor_formatter(FuncFormatter(lambda v, _: f"{v:g}" if str(f"{v:g}")[0] in "25" else ""))
        ax2.set_xlabel("n_b/n_p")
        ax2.set_ylabel("поле насыщения, кВ/м")
        ax2.set_title("Поле насыщения", loc="left")
        ax2.legend(fontsize=9)
        self.rows, self.sim = [], None
        if rows is not None:                      # готовые строки (для проверок)
            for r in rows:
                self._add_row(r)
            self._done()
        elif not show:                            # без окна — считаем сразу
            for r in saturation_table(vb, self.alphas, N):
                self._add_row(r)
            self._done()
        else:                                     # в окне — по кусочкам по таймеру
            self.msg.set_text(f"Считаю расчёт 1 из {len(self.alphas)}… Строки появляются по одной.")
            self.timer = fig.canvas.new_timer(interval=30)
            self.timer.add_callback(self._work)
            self.timer.start()
            try:
                fig.show()
            except Exception:
                pass
            fig.canvas.draw_idle()

    def _work(self):
        """Один кусочек счёта (не дольше ~0.15 с), чтобы окна оставались живыми."""
        import time
        if not self.plt.fignum_exists(self.fig.number):
            self.timer.stop()
            return
        i = len(self.rows)
        if i >= len(self.alphas):
            self.timer.stop()
            return
        if self.sim is None:
            self.sim = BeamSim(alpha=self.alphas[i], vb=self.vb, N=self.N)
        s, t0 = self.sim, time.perf_counter()
        max_t = 40 / s.gamma0
        while time.perf_counter() - t0 < 0.15:
            s.step(10)
            if s.sat is not None or s.t >= max_t:
                self._add_row(table_row(s))
                self.sim = None
                if len(self.rows) < len(self.alphas):
                    self.msg.set_text(f"Считаю расчёт {len(self.rows) + 1} из {len(self.alphas)}… "
                                      "Строки появляются по одной.")
                else:
                    self._done()
                    self.timer.stop()
                self.fig.canvas.draw_idle()
                break

    def _add_row(self, r):
        i = len(self.rows) + 1
        self.rows.append(r)
        vals = {2: f"{r['g'] / 1e8:.2f}", 3: f"{r['E'] / 1e3:.2f}",
                5: f"{(r['E'] / r['E_th'] - 1) * 100:+.0f} %", 6: f"{r['share'] * 100:.1f} %"}
        for j, v in vals.items():
            self.tb[(i, j)].get_text().set_text(v)
        self.pts.set_data([q["alpha"] for q in self.rows], [q["E"] / 1e3 for q in self.rows])

    def _done(self):
        self.msg.set_text("Каждая строка — отдельный расчёт частиц до момента, когда рост остановился.")


class DustWindow:
    """Окно 2: поток ионов сквозь облако пыли, как в опыте PK-4 на МКС."""

    # кусок облака: 24 длины волны ≈ 23.5 мм (поле зрения камеры на МКС — около 45 мм [8])
    SIM = dict(N=98304, ng=1536, n_waves=24)
    CLOUD_PTS = 14000          # сколько слоёв рисовать точками на графике 1
    T_PAGE = 1.6               # «камера»: одна страница — 1.6 с, потом начинается следующая

    def __init__(self, E=240.0):
        from matplotlib.widgets import Button
        plt = self.plt = _style()
        self.fig = fig = plt.figure(figsize=(14.5, 8.4))
        try:
            fig.canvas.manager.set_window_title("Как на МКС: волны в облаке пыли")
        except Exception:
            pass
        fig.text(0.012, 0.975, "Та же неустойчивость на МКС: поток ионов летит сквозь облако пыли",
                 fontsize=14, weight="bold")
        fig.text(0.012, 0.955,
                 "Опыт «Плазменный кристалл-4» на МКС (статья Jaiswal, …, Фортов, 2018): неон 40 Па, поле 2.4 В/см, "
                 "пылинки 3.38 мкм с зарядом −2200e.\nЧто чему соответствует:  пучок электронов → поток ионов неона Ne⁺ (заряд +e);  "
                 "электроны плазмы → пылинки;  волна поля → волна плотности пыли.  Новое: газ тормозит пыль.",
                 fontsize=9.3, color=COL["text2"], va="top")
        self.ax_cl = fig.add_axes([0.05, 0.665, 0.53, 0.225])
        self.ax_st = fig.add_axes([0.05, 0.285, 0.53, 0.27])
        self.ax_gr = fig.add_axes([0.66, 0.66, 0.325, 0.23])
        self.ax_gk = fig.add_axes([0.66, 0.35, 0.325, 0.22])
        self.ax_cl.set_title("1. Облако пыли сбоку, как на фото (каждая точка — слой пылинок)", loc="left")
        self.ax_st.set_title("2. Как видит камера: плотность пыли вдоль облака во времени", loc="left")
        self.ax_gr.set_title("3. Как растёт волна плотности", loc="left")
        self.ax_gk.set_title("4. Инкремент γ(k)", loc="left")
        self.ax_cl.set_facecolor(COL["cloud"])
        self.ax_cl.grid(False)
        self.ax_cl.set_yticks([])
        self.ax_cl.set_xlabel("x — координата вдоль трубки, мм  (ионы летят слева направо →)")
        self.ax_st.set_xlabel("время t, с")
        self.ax_st.set_ylabel("x, мм")
        self.ax_st.grid(False)
        self.ax_gr.set_xlabel("время t, с")
        self.ax_gr.set_ylabel("δn/n — размах волны плотности")
        self.ax_gr.set_yscale("log")
        self.ax_gk.set_xlabel("волновое число k = 2π/λ, рад/мм")
        self.ax_gk.set_ylabel("γ, 1/с")
        self.sc = self.ax_cl.scatter([], [], s=2.0, c="#e9f3ff", linewidths=0)
        self.im_st = self.ax_st.imshow(np.zeros((2, 2)), origin="lower", aspect="auto", cmap=matplotlib_cmap("jet", COL["axes"]),
                                       vmin=0.7, vmax=3.0, interpolation="nearest")   # как в статье: фон синий, гребни яркие
        self.ax_st.text(0.01, 0.97, "каждый столбик — снимок облака в момент t;\nнаклонная полоса — гребень пыли бежит вдоль x",
                        transform=self.ax_st.transAxes, va="top", fontsize=8.8, color=COL["text"],
                        bbox=dict(boxstyle="round,pad=0.3", fc=COL["panel"], ec=COL["edge"], alpha=0.85))
        cb = fig.colorbar(self.im_st, ax=self.ax_st, pad=0.01, fraction=0.04)
        cb.set_label("n/n₀")
        self.ln_gr, = self.ax_gr.plot([], [], color=COL["field"], lw=2, label="расчёт частиц")
        self.ln_gr_th, = self.ax_gr.plot([], [], "--", color=COL["theory"], lw=1.4, label="теория: e^(γt)")
        self.ax_gr.legend(loc="lower right", fontsize=8.3)
        self.ln_gk, = self.ax_gk.plot([], [], color=COL["theory"], lw=2, label="теория (с газом)")
        self.pt_gk, = self.ax_gk.plot([], [], "o", color=COL["field"], ms=7, label="расчёт частиц")
        self.ln_iss = self.ax_gk.axvline(ISS["k"] / 1e3, color=COL["beam"], lw=2,
                                         label="длина волны на МКС: 1.6 мм (k = 3.9)")
        self.t_gk = self.ax_gk.text(0.55, 0.04, "", transform=self.ax_gk.transAxes, ha="center",
                                    fontsize=8.5, color=COL["text2"])
        self.ax_gk.axhline(0, color=COL["zero"], lw=0.8)
        self.ax_gk.legend(loc="upper right", fontsize=8.3)
        box = fig.add_axes([0.012, 0.012, 0.976, 0.20], facecolor=COL["panel"])
        box.set_xticks([]), box.set_yticks([]), box.grid(False)
        for sp in box.spines.values():
            sp.set_visible(False)
        self.t_head = fig.text(0.022, 0.195, "", fontsize=11.5, weight="bold", va="top")
        self.t_body = fig.text(0.022, 0.165, "", fontsize=9.6, va="top", linespacing=1.4)
        self.t_num = fig.text(0.55, 0.2, "", fontsize=9.3, family="DejaVu Sans Mono", va="top", linespacing=1.45)
        self.s_E = ListSlider(fig, [0.71, 0.232, 0.10, 0.022], "поле разряда E", FIELDS, E,
                              lambda v: f"{v / 100:g} В/см")
        self.s_E.s.on_changed(lambda _: self.reset())
        self.buttons = []
        for rect, label, fn in (([0.865, 0.226, 0.065, 0.032], "Пуск / пауза", self.toggle),
                                ([0.935, 0.226, 0.05, 0.032], "Заново", self.reset)):
            b = Button(fig.add_axes(rect), label, color=COL["button"], hovercolor=COL["button_hover"])
            b.on_clicked(lambda _e, f=fn: f())
            self.buttons.append(b)
        self.E_thr = dust_threshold()
        self.rnd = np.random.default_rng(3).random(self.CLOUD_PTS)
        self.blit = _Blitter(fig, [self.sc, self.im_st, self.ln_gr, self.ln_gr_th, self.pt_gk, self.t_gk,
                                   self.t_head, self.t_body, self.t_num],
                             regions=[self.ax_cl, self.ax_st, self.ax_gr, self.ax_gk, box])
        self.running = False
        self.reset()
        self.timer = fig.canvas.new_timer(interval=40)
        self.timer.add_callback(self.tick)
        self.timer.start()
        try:
            fig.show()
        except Exception:
            pass

    def toggle(self):
        self.running = not self.running

    def reset(self):
        self.sim = s = DustSim(E=self.s_E.val, **self.SIM)
        self.running = False
        X = s.L * 1e3
        self.ax_cl.set_xlim(0, X)
        self.ax_cl.set_ylim(0, 1)
        self.T_view = 1.6                         # ось времени графика 3
        self.NT = 320                             # столбиков на странице «камеры» (снимок каждые 5 мс)
        self.page_t0 = 0.0                        # с какого момента идёт текущая страница
        self.st = np.full((s.ng // 2, self.NT), np.nan)     # ещё не снятые столбики — пустые
        self._col = 0
        self.im_st.set_extent([0, self.T_PAGE, 0, X])
        self.ax_st.set_xlim(0, self.T_PAGE)
        self.ax_gr.set_xlim(0, self.T_view)
        self.ax_gr.set_ylim(3e-4 if s.gamma0 > 0 else 1e-6, 3)
        self.th_anchor = None
        self.ln_gr_th.set_data([], [])
        kk = np.linspace(0.3, 2.6 * s.k0 / 1e3, 400) * 1e3
        g = dust_omega(kk, s.d).imag
        self.ln_gk.set_data(kk / 1e3, g)
        self.ax_gk.set_xlim(0, kk[-1] / 1e3)
        self.ax_gk.set_ylim(min(g.min(), -5) * 1.1, max(g.max(), 5) * 2.3)     # сверху место для легенды
        self.pt_gk.set_data([], [])
        self.update()
        self.blit.full()

    def tick(self):
        if not self.plt.fignum_exists(self.fig.number):     # окно закрыли — останавливаем таймер
            self.timer.stop()
            return
        if not self.running:
            return
        s = self.sim
        s.step(30)
        longer = False
        if s.t >= self.T_view:                   # ось графика 3 кончилась — растягиваем в 1.5 раза
            self.T_view *= 1.5
            self.ax_gr.set_xlim(0, self.T_view)
            longer = True
        if s.t >= self.page_t0 + self.T_PAGE:    # «камера» заполнилась — сдвигаем на полстраницы:
            h = self.NT // 2                     # последние 0.8 с остаются, справа пусто
            self.page_t0 += self.T_PAGE / 2      # (не сжимаем: наклон полос = скорость гребней)
            self.st[:, :h] = self.st[:, h:]
            self.st[:, h:] = np.nan
            self._col = h
            self.im_st.set_extent([self.page_t0, self.page_t0 + self.T_PAGE, 0, s.L * 1e3])
            self.ax_st.set_xlim(self.page_t0, self.page_t0 + self.T_PAGE)
            longer = True
        self.update()
        if longer:
            self.blit.full()
        else:
            self.blit.frame()

    def update(self):
        s = self.sim
        n = self.CLOUD_PTS
        idx = np.linspace(0, s.N - 1, n).astype(int)
        self.sc.set_offsets(np.c_[s.x[idx] * 1e3, 0.05 + 0.9 * self.rnd[:n]])
        col = min(int((s.t - self.page_t0) / self.T_PAGE * self.NT), self.NT - 1)
        prof = s.density()
        self.st[:, self._col:col + 1] = prof.reshape(-1, 2).mean(axis=1)[:, None]
        self._col = col + 1
        self.im_st.set_data(self.st)
        t = np.array(s.hist_t)
        a = np.array([h[s.m0] for h in s.hist_a])
        if len(t) > 4000:
            j = len(t) // 4000 + 1
            t, a = t[::j], a[::j]
        self.ln_gr.set_data(t, a)
        if s.stage >= 1 and self.th_anchor is None:
            self.th_anchor = (s.t, s.amplitude())
        if self.th_anchor is not None:                      # ниже порога γ < 0: теория — спад
            t0, a0 = self.th_anchor
            tt = np.linspace(0, self.T_view, 60)
            yy = a0 * np.exp(s.gamma0 * (tt - t0))
            ok = (yy < 1.5) & (yy > 1e-6)
            self.ln_gr_th.set_data(tt[ok], yy[ok])
        if s.meas_modes is not None:
            self.pt_gk.set_data(s.meas_modes[:, 0] / 1e3, s.meas_modes[:, 1])
        else:
            self.pt_gk.set_data([], [])
        self.t_gk.set_text("" if len(s.meas) == len(s.meas_cand)
                           else ("точка появляется, когда волна выросла в 12 раз" if s.gamma0 > 0
                                 else "волна не растёт: γ измерим через 0.6 с"))
        d = s.d
        stage = DUST_STAGES[s.stage] if s.gamma0 > 0 else DUST_BELOW
        self.t_head.set_text(stage[0])
        self.t_body.set_text(_wrap(stage[1], 88))
        lam = 2 * np.pi / s.k_modes[s.m0] * 1e3
        L = ["                     расчёт         МКС (статья 2018)",
             f"длина волны          {lam:5.2f} мм       {2 * np.pi / ISS['k'] * 1e3:.2f} мм",
             f"скорость гребней     " + (f"{abs(s.crest_v) * 1e3:5.1f} мм/с" if s.crest_v and s.gamma0 > 0 and s.stage >= 2 else "  —      ")
             + "     16–33 мм/с",
             f"трение пыли о газ    {d['nu_d']:5.0f} 1/с      {ISS['nu']:.0f} 1/с",
             f"порог по полю        {self.E_thr / 100:5.2f} В/см     {ISS['E_cr'] / 100:.2f} В/см (оценка)",
             f"скорость ионов       {d['u_i']:5.0f} м/с",
             f"γ теория / расчёт    {s.gamma0:5.1f} / " + (f"{s.gamma_meas:.1f} 1/с" if s.gamma_meas else "…"),
             f"время t              {s.t:5.2f} с"]
        self.t_num.set_text("\n".join(L))


DUST_STAGES = [
    ("1. НАЧАЛО", "Облако пыли почти однородное (неровность меньше 1 %). Поле разряда гонит положительные ионы неона сквозь "
                  "облако со скоростью около 260 м/с — это наш «пучок». Пыль в среднем стоит."),
    ("2. РОСТ", "Ионы обгоняют волну плотности пыли и отдают ей энергию, как электроны пучка в окне 1. "
                "Газ тормозит пыль и отнимает энергию. Поле разряда выше порога, поэтому волна растёт "
                "как e^(γt): на графике 3 — прямая."),
    ("3. ГРЕБНИ", "Пыль собралась в плотные гребни, между ними облако почти пустое — как полосы на фото "
                  "с МКС. Гребни бегут вдоль потока ионов: на графике 2 это наклонные полосы."),
    ("4. РОСТ ОСТАНОВИЛСЯ", "Волна больше не растёт: энергия, которую приносят ионы, уходит в трение пыли о газ. "
                            "Гребни бегут дальше; сравни их скорость с измеренной на МКС (таблица справа)."),
]
DUST_BELOW = ("ПОЛЕ НИЖЕ ПОРОГА (порог 1.68 В/см)",
              "Ионы текут слишком медленно: трение пыли о газ отнимает больше энергии, чем приносят ионы. "
              "Волна не растёт, а затухает (график 3 идёт вниз, γ < 0), облако остаётся ровным. "
              "Поставь поле 2.4 В/см — волны появятся.")


def main():
    if "--table" in sys.argv:
        for r in saturation_table():
            print(r)
        return
    set_theme(dark="--light" not in sys.argv)
    plt = _style()
    win = BeamWindow()      # noqa: F841  (окно должно жить, пока открыто)
    plt.show()


if __name__ == "__main__":
    main()
