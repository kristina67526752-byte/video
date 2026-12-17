#!/usr/bin/env python3
"""
ПУЧКОВО-ПЛАЗМЕННАЯ НЕУСТОЙЧИВОСТЬ: простая модель. Все величины в СИ.

Запуск (нужны numpy и matplotlib):
    python3 beam_plasma_simple.py           окно 1: пучок электронов в плазме
    python3 beam_plasma_simple.py --dust    окно 2: пылевая плазма (опыт PK-4 на МКС)
    python3 beam_plasma_simple.py --test    8 автоматических проверок (--table: таблица насыщения)

ЧТО МОДЕЛИРУЕМ
    Окно 1. Кусок плазмы длиной 8,55 см. В нём неподвижные ионы, электроны плазмы
    (сначала стоят) и редкий пучок быстрых электронов (летит со скоростью 10⁷ м/с).
    Модель одномерная (1D): всё зависит только от одной координаты x, вдоль пучка.
    Поперёк пучка всё одинаково. Концы куска склеены в кольцо.
    Вопрос: почему в плазме сама вырастает волна и почему она перестаёт расти.
    Окно 2. То же явление в пылевой плазме: поток ионов раскачивает волны в облаке
    заряженных пылинок (опыт PK-4 на Международной космической станции).

КАК СЧИТАЕМ (в каждом окне двумя способами)
    Теория: одно уравнение даёт скорость роста волны γ.
    Расчёт частиц (метод PIC): двигаем частицы в их общем электрическом поле.
    Если γ совпадает, расчёту можно верить и дальше, где теории уже нет.

РАЗДЕЛЫ ФАЙЛА
    1. Постоянные
    2. Пучок: теория
    3. Пучок: расчёт частиц; солитоны (огибающая волны после остановки роста)
    4. Пылевая плазма: теория и расчёт частиц
    5. Окна с графиками
    6. Проверки и запуск

ЛИТЕРАТУРА
    [1] Ахиезер А. И., Файнберг Я. Б. ДАН СССР. 1949. Т. 69. С. 555: уравнение для пучка.
    [2] Александров А. Ф., Богданкевич Л. С., Рухадзе А. А. Основы электродинамики плазмы.
        М.: Высшая школа, 1988: вывод уравнения, яма волны.
    [3] O'Neil T. M., Winfrey J. H., Malmberg J. H. Phys. Fluids. 1971. V. 14. P. 1204:
        захват электронов волной и остановка роста.
    [4] Birdsall C. K., Langdon A. B. Plasma Physics via Computer Simulation. 1991:
        метод частиц в ячейках; пучок в плазме: разделы 5-10, 5-11, 5-12.
    [5] Фортов В. Е. и др. Пылевая плазма. УФН. 2004. Т. 174. С. 495: пылевая плазма и её волны.
    [6] D'Angelo N., Merlino R. L. Planet. Space Sci. 1996. V. 44. P. 1593:
        поток ионов раскачивает волны пыли; ионы как жидкость, с трением о газ.
    [7] Jaiswal S. и др. Phys. Plasmas. 2018. V. 25. 083705: условия и измерения PK-4 на МКС.
    [8] Epstein P. S. Phys. Rev. 1924. V. 23. P. 710: трение пылинки о газ.
    [9] Matthews L. S. и др. J. Plasma Phys. 2021. V. 87. 905870618: скорость ионов неона.
"""
import argparse
import sys
import textwrap

import numpy as np

# =============================================================================
# 1. ПОСТОЯННЫЕ
# =============================================================================
E_CHARGE = 1.602176634e-19    # заряд электрона (по модулю), Кл
M_E = 9.1093837015e-31        # масса электрона, кг
EPS0 = 8.8541878128e-12       # электрическая постоянная ε₀, Ф/м
K_B = 1.380649e-23            # постоянная Больцмана, Дж/К
AMU = 1.66053906660e-27       # атомная единица массы, кг


def plasma_frequency(n, m=M_E, q=E_CHARGE):
    """Плазменная частота ω_p = √(n·q²/(ε₀·m)), рад/с.
    С этой частотой качаются заряженные частицы (концентрация n, заряд q, масса m),
    если их сдвинуть: их тянет назад поле, которое они сами создали."""
    return np.sqrt(n * q * q / (EPS0 * m))


def smooth(a, passes):
    """Сглаживание: каждое число заменяем на (сосед слева + 2·само + сосед справа)/4,
    и так passes раз. Концы склеены в кольцо (np.roll). Убирает шум размером в ячейку."""
    for _ in range(passes):
        a = 0.25 * (np.roll(a, 1) + 2 * a + np.roll(a, -1))
    return a


# =============================================================================
# 2. ПУЧОК: ТЕОРИЯ [1, 2]
#
#    Дисперсионное уравнение: связь частоты волны ω и волнового числа k = 2π/λ:
#        1 - ω_p²/ω² - ω_b²/(ω - k·v_b)² = 0,      ω_b² = (n_b/n_p)·ω_p²
#    Дробь ω_p²/ω² описывает электроны плазмы (они стоят). Дробь с (ω - k·v_b)
#    описывает электроны пучка: они летят со скоростью v_b и поэтому чувствуют
#    волну с частотой ω - k·v_b.
#    Обозначим W = ω/ω_p, K = k·v_b/ω_p, α = n_b/n_p и умножим на W²·(W - K)²:
#        W⁴ - 2K·W³ + (K² - 1 - α)·W² + 2K·W - K² = 0
#    Это многочлен 4-й степени, у него 4 корня. Если корень комплексный,
#    W = W_r + i·Γ, то волна меняется во времени как e^(-iωt) = e^(-iω_r·t)·e^(γt),
#    то есть растёт. γ = Γ·ω_p называется инкремент: это скорость роста волны.
# =============================================================================
def growth_rate(k, n_p, alpha, vb):
    """Теория. Для каждого волнового числа k решает уравнение и возвращает
    (γ, ω_r): скорость роста (1/с, 0 если волна не растёт) и частоту (рад/с)."""
    wp = plasma_frequency(n_p)
    gam, wr = [], []
    for K in np.atleast_1d(k) * vb / wp:
        roots = np.roots([1.0, -2 * K, K * K - 1 - alpha, 2 * K, -K * K])   # 4 корня W
        r = roots[np.argmax(roots.imag)]                 # корень с самой большой мнимой частью
        gam.append(max(r.imag, 0.0) * wp)
        wr.append(r.real * wp)
    return np.array(gam), np.array(wr)


def fastest_wave(n_p, alpha, vb):
    """Самая быстро растущая волна. Перебираем 2001 значение k около k = ω_p/v_b
    (волна, которая бежит со скоростью пучка) и берём то, где γ больше всего.
    Возвращает (k, γ, ω_r)."""
    wp = plasma_frequency(n_p)
    k = np.linspace(0.5, 1.5, 2001) * wp / vb
    g, w = growth_rate(k, n_p, alpha, vb)
    i = int(np.argmax(g))
    return k[i], g[i], w[i]


# =============================================================================
# 3. ПУЧОК: РАСЧЁТ ЧАСТИЦ, метод «частицы в ячейках» (PIC) [4]
#
#    Кусок плазмы длиной L = 8 длин самой быстрой волны. Модель 1D: всё зависит только
#    от x. Поэтому одна «частица» расчёта это тонкий плоский слой электронов поперёк
#    пучка. Слой двигается только вдоль x. Концы куска склеены в кольцо: слой,
#    ушедший за правый край, появляется у левого.
#    В куске: 65 536 слоёв электронов плазмы (сначала стоят), 65 536 слоёв электронов
#    пучка (сначала летят со скоростью v_b) и ионы (неподвижный ровный фон «+»).
#    Поле считаем на сетке из 1024 ячеек. Один шаг по времени Δt = 0,1/ω_p:
#      1) заряд слоёв раскладываем по узлам сетки;
#      2) по заряду находим поле E (теорема Гаусса);
#      3) находим поле там, где стоит каждый слой;
#      4) поле меняет скорость слоя, скорость меняет его место («чехарда»).
# =============================================================================
class BeamPIC:
    def __init__(self, n_p=1.0e16, alpha=0.01, vb=1.0e7, ng=1024, npart=65536, n_waves=8,
                 seed=1e-4):
        # --- что задано
        self.n_p, self.alpha, self.vb = n_p, alpha, vb        # плазма м⁻³, доля пучка, скорость пучка м/с
        self.n_b = alpha * n_p                                # концентрация пучка, м⁻³
        self.wp = float(plasma_frequency(n_p))                # плазменная частота, рад/с
        # --- теория: какая волна растёт быстрее всего (её и ждём в расчёте)
        self.k_main, self.gamma_th, self.omega_th = fastest_wave(n_p, alpha, vb)
        self.v_phase = self.omega_th / self.k_main            # скорость этой волны, м/с
        # --- расчётный кусок, сетка, шаг по времени
        self.m = n_waves                                      # главная волна: 8 горбов на куске
        self.L = 2 * np.pi * n_waves / self.k_main            # длина куска, м
        self.ng = ng                                          # число ячеек сетки
        self.dx = self.L / ng                                 # размер ячейки, м
        self.dt = 0.1 / self.wp                               # шаг по времени, с
        k = 2 * np.pi * np.arange(ng // 2 + 1) / self.L       # волновые числа синусоид, которые
        k[0] = 1.0                                            # помещаются на куске (k[0]: чтобы не делить на 0)
        self.gauss = 1.0 / (1j * k * EPS0)                    # теорема Гаусса для синусоиды: E_k = ρ_k/(i·k·ε₀)
        self.gauss[0] = 0.0                                   # средний заряд равен 0, поля от него нет
        # --- слои: ровно по куску; слои пучка чуть сдвинуты (затравка волны)
        N = self.N = npart
        x0 = (np.arange(N) + 0.5) * self.L / N
        xb = x0 + seed / self.k_main * np.cos(self.k_main * x0)
        self.x = np.concatenate([x0, xb % self.L])            # где слои, м (сначала плазма, потом пучок)
        self.v = np.concatenate([np.zeros(N), np.full(N, vb)])   # скорости слоёв, м/с
        self.weight = np.array([n_p, self.n_b]) * self.L / N  # электронов в слое на 1 м² сечения
        # --- запись истории для графиков и проверок
        self.t = 0.0
        self.hist_t, self.hist_A, self.hist_W = [], [], []
        self.field_from_charge()
        self.v -= 0.5 * (-E_CHARGE / M_E) * self.field_at_particles() * self.dt   # «чехарда»: скорость на полшага раньше
        self.K0 = self.kinetic().sum()                        # энергия движения в начале, Дж/м³
        self._record()

    def field_from_charge(self):
        """Действия 1 и 2: заряд слоёв на узлы сетки, потом поле по заряду."""
        xi = self.x / self.dx                                 # где слой, в ячейках (например 5,3)
        i = np.minimum(xi.astype(np.int64), self.ng - 1)      # узел слева (5)
        f = xi - i                                            # доля пути до узла справа (0,3)
        self._i, self._f = i, f
        dens = []
        for s in range(2):                                    # 0: плазма, 1: пучок
            part = slice(s * self.N, (s + 1) * self.N)
            c = np.bincount(i[part], weights=1 - f[part], minlength=self.ng + 1)   # узлу слева 0,7 слоя
            c += np.bincount(i[part] + 1, weights=f[part], minlength=self.ng + 1)  # узлу справа 0,3 слоя
            c[0] += c[self.ng]                                # узел за правым краем это узел 0 (кольцо)
            dens.append(c[:self.ng] * self.weight[s] / self.dx)   # концентрация в узлах, м⁻³
        self.n_plasma, self.n_beam = dens
        rho = E_CHARGE * (self.n_p + self.n_b - self.n_plasma - self.n_beam)   # заряд: ионы минус электроны, Кл/м³
        rho = smooth(rho, 2)                                  # убираем шум размером в ячейку [4]
        self.Ek = np.fft.rfft(rho) * self.gauss               # поле каждой синусоиды
        self.E = np.fft.irfft(self.Ek, self.ng)               # поле в узлах, В/м

    def field_at_particles(self):
        """Действие 3: поле там, где стоит слой, с теми же долями (0,7 и 0,3)."""
        Ee = np.append(self.E, self.E[0])                     # узел за правым краем = узел 0
        return Ee[self._i] * (1 - self._f) + Ee[self._i + 1] * self._f

    def kinetic(self):
        """Энергия движения электронов плазмы и пучка в 1 м³, Дж/м³."""
        return np.array([0.5 * M_E * self.weight[s] / self.L * np.sum(self.v[s * self.N:(s + 1) * self.N] ** 2)
                         for s in range(2)])

    def step(self, n=1):
        """n шагов по времени. Действие 4, «чехарда» [4]: новая скорость, потом новое место."""
        for _ in range(n):
            W_field = 0.5 * EPS0 * np.mean(self.E ** 2)       # энергия поля в 1 м³, Дж/м³
            K_before = self.kinetic()
            self.v += (-E_CHARGE / M_E) * self.field_at_particles() * self.dt   # Ньютон: Δv = (q/m)·E·Δt
            K_now = 0.5 * (K_before + self.kinetic())         # энергия частиц в тот же момент, что и поле
            self.hist_W.append(W_field + K_now.sum())         # полная энергия: должна не меняться
            self.x = (self.x + self.v * self.dt) % self.L     # Δx = v·Δt; «% L» склеивает концы
            self.t += self.dt
            self.field_from_charge()
            self._record()

    def _record(self):
        self.hist_t.append(self.t)
        self.hist_A.append(self.amplitude())

    def amplitude(self):
        """Высота горба главной волны (8 горбов на куске), В/м."""
        return 2 * abs(self.Ek[self.m]) / self.ng

    # ------------------------------------------------------------------ что измеряем
    def saturation(self):
        """Когда рост остановился: номер записи, где амплитуда была наибольшей перед тем,
        как упасть ниже 85 % от наибольшей (и волна уже выросла хотя бы в 1000 раз).
        None, если волна ещё растёт."""
        A = np.array(self.hist_A)
        top = np.maximum.accumulate(A)                        # наибольшая амплитуда к каждому моменту
        drop = np.nonzero((A < 0.85 * top) & (top > 1000 * A[0]))[0]
        return int(np.argmax(A[:drop[0]])) if drop.size else None

    def gamma_measured(self):
        """γ из расчёта. Рост e^(γt) на графике ln A(t) это прямая с наклоном γ.
        Берём точки от t = 4/γ (лишние колебания от затравки уже малы) до момента, когда
        волна ещё мала (5 % от наибольшей), и проводим через них прямую (np.polyfit)."""
        j = self.saturation()
        if j is None:
            return None
        t, A = np.array(self.hist_t), np.array(self.hist_A)
        use = (t >= 4 / self.gamma_th) & (t <= t[j]) & (A < 0.05 * A[j])
        return float(np.polyfit(t[use], np.log(A[use]), 1)[0])

    def energy_error(self):
        """На сколько изменилась полная энергия (поле + частицы), в долях начальной энергии."""
        W = np.array(self.hist_W)
        return float(np.abs(W - W[0]).max() / self.K0) if W.size else 0.0

    def bounce_frequency(self, A):
        """Частота качания электрона в яме волны с амплитудой поля A: ω_B = √(e·k·A/m) [3]."""
        return np.sqrt(E_CHARGE * self.k_main * A / M_E)

    def separatrix(self, x):
        """Граница ямы волны на графике 1 (белая линия) [2, 3]:
        (v - v_ф)² = (2eA/(m·k))·(1 - sin(kx + φ)). Электрон внутри неё заперт в яме."""
        A, phase = self.amplitude(), np.angle(self.Ek[self.m])
        dv = np.sqrt(2 * E_CHARGE * A / (M_E * self.k_main) * (1 - np.sin(self.k_main * x + phase)))
        return self.v_phase + dv, self.v_phase - dv

# =============================================================================
# 3б. СОЛИТОНЫ: что происходит с волной после остановки роста [10, 11]
#
#    После остановки роста поле это почти ровная синусоида (8 горбов) с амплитудой A.
#    Дальше медленно меняется только её огибающая a(x, t): высота горбов в месте x.
#    Уравнение для огибающей с нелинейным сдвигом частоты (подсказка из задания) [10]:
#        i·∂a/∂t + P·∂²a/∂x² + Q·|a|²·a = 0
#      P·∂²a/∂x²: дисперсия, P = (3/2)·ω_p·λ_D²: волны разной длины бегут по-разному;
#      Q·|a|²·a: нелинейный сдвиг частоты, Q = ω_p·ε₀ / (8·n·T). Сильное поле выталкивает
#      плазму, там частота волны ниже, и волна стягивается туда ещё сильнее.
#    Ровная волна неустойчива (модуляционная неустойчивость): быстрее всего растёт
#    модуляция с волновым числом K = A·√(Q/P), со скоростью Q·A². Волна распадается на
#    отдельные горбы, солитоны: a = a_max / ch(x / w), ширина w = √(2P/Q) / a_max.
#    Солитоны бегут и сталкиваются, спектр волн расширяется: переход к турбулентности.
#    В опыте такие горбы поля, рождённые пучком, видели Вонг и Куон [11].
#    Решаем «расщеплением»: полшага дисперсии через Фурье, шаг сдвига частоты, полшага дисперсии.
#
#    [10] Захаров В. Е. Коллапс ленгмюровских волн. ЖЭТФ. 1972. Т. 62. С. 1745.
#    [11] Wong A. Y., Quon B. H. Phys. Rev. Lett. 1975. V. 34. P. 1499.
#    [12] Веденов А. А., Велихов Е. П., Сагдеев Р. З.: квазилинейная теория (1961).
# =============================================================================
T_E = 2.5     # температура электронов плазмы для этой части, эВ (обычная для газового разряда)


class Envelope:
    """Огибающая волны a(x, t), В/м. Время t отсчитываем от остановки роста."""

    def __init__(self, n_p, A0, L, ng=4096, noise=0.01, seed=1):
        wp = float(plasma_frequency(n_p))
        T = T_E * E_CHARGE                                    # температура, Дж
        self.lambda_D = np.sqrt(EPS0 * T / (n_p * E_CHARGE ** 2))   # дебаевский радиус, м
        self.P = 1.5 * wp * self.lambda_D ** 2                # дисперсия, м²/с
        self.Q = wp * EPS0 / (8 * n_p * T)                    # нелинейный сдвиг частоты
        self.A0, self.L, self.ng = A0, L, ng
        self.x = np.arange(ng) * L / ng
        self.K = 2 * np.pi * np.fft.fftfreq(ng, L / ng)       # волновые числа огибающей, 1/м
        self.K_mi = A0 * np.sqrt(self.Q / self.P)             # самая быстрая модуляция, 1/м
        self.rate_mi = self.Q * A0 ** 2                       # её скорость роста, 1/с
        # затравка: плавные неровности высотой 1 % (в настоящей плазме это шум)
        rng = np.random.default_rng(seed)
        bump = np.fft.fft(rng.standard_normal(ng) + 1j * rng.standard_normal(ng))
        bump[np.abs(self.K) > 4 * self.K_mi] = 0
        bump = np.fft.ifft(bump)
        self.a = A0 * (1 + noise * bump / bump.std())
        self.t = 0.0
        self.N0 = self.norm()
        self.spec0 = self.spectrum()

    def step_to(self, t_end):
        """Решаем уравнение до момента t_end."""
        while self.t < t_end:
            dt = min(0.02 / (self.Q * np.abs(self.a).max() ** 2), t_end - self.t)
            half = np.exp(-0.5j * self.P * self.K ** 2 * dt)  # полшага дисперсии
            a = np.fft.ifft(half * np.fft.fft(self.a))
            a *= np.exp(1j * self.Q * np.abs(a) ** 2 * dt)    # шаг сдвига частоты (точно)
            self.a = np.fft.ifft(half * np.fft.fft(a))
            self.t += dt

    def norm(self):
        """Средний квадрат огибающей: по уравнению он не меняется (проверка точности)."""
        return float(np.mean(np.abs(self.a) ** 2))

    def spectrum(self):
        """Спектр волн: доля энергии в каждом волновом числе K."""
        S = np.abs(np.fft.fft(self.a)) ** 2
        return S / S.sum()

    def solitons(self, level=1.5):
        """Горбы выше level·A0: сколько их; высота самого высокого; его ширина w из расчёта
        (по кривизне вершины: у a/ch(x/w) вершина a·(1 - x²/(2w²))) и по теории √(2P/Q)/a_max."""
        m = np.abs(self.a)
        peaks = (m > np.roll(m, 1)) & (m >= np.roll(m, -1)) & (m > level * self.A0)
        i = int(m.argmax())
        d2 = np.real(np.fft.ifft(-self.K ** 2 * np.fft.fft(m)))[i]
        w_calc = np.sqrt(-m[i] / d2) if d2 < 0 else float("nan")
        return int(peaks.sum()), m[i], w_calc, np.sqrt(2 * self.P / self.Q) / m[i]


def saturation_table(cases=((0.001, 1e7), (0.002, 1e7), (0.005, 1e7), (0.01, 1e7), (0.02, 1e7),
                            (0.05, 1e7), (0.01, 5e6), (0.01, 2e7))):
    """Вычислительный эксперимент: амплитуда насыщения при разных n_b/n_p и v_b.
    Три числа: расчёт частиц; захват (ω_B = 1,77γ [3]): A = 3,12·γ²·m/(e·k);
    квазилинейная теория [12]: пучок расплывается в «плато» скоростей от 0 до v_b. Его энергия
    падает с n_b·m·v_b²/2 до n_b·m·v_b²/6, то есть волнам уходит 2/3. Половина энергии волны
    это поле: ε₀·A²/4 = n_b·m·v_b²/6, отсюда A = √(2·n_b·m·v_b² / (3·ε₀))."""
    rows = []
    for alpha, vb in cases:
        s = BeamPIC(alpha=alpha, vb=vb)
        while s.saturation() is None and s.t < 40 / s.gamma_th:
            s.step(20)
        A = s.hist_A[s.saturation()]
        A_trap = 3.12 * s.gamma_th ** 2 * M_E / (E_CHARGE * s.k_main)
        A_ql = np.sqrt(2 * s.n_b * M_E * vb ** 2 / (3 * EPS0))
        rows.append((alpha, vb, A, A_trap, A_ql))
    return rows


# =============================================================================
# 4. ПЫЛЕВАЯ ПЛАЗМА (опыт PK-4 на МКС [7])
#
#    В трубке с неоном горит разряд. В трубке висит облако пластиковых шариков
#    (диаметр 3,38 мкм, заряд -2200e). Поле разряда гонит сквозь облако ионы неона.
#    Это та же неустойчивость, что в разделах 2 и 3:
#        пучок электронов  →  поток ионов;    электроны плазмы  →  пылинки;
#        волна поля        →  волна плотности пыли.
#    Новое: газ. Пылинки трутся о газ, это гасит волну. Поэтому есть порог: волна
#    растёт, только если поле разряда больше порогового.
#    Тоже 1D: всё зависит только от x вдоль трубки. Кусок облака = 8 длин волны,
#    концы склеены в кольцо. Пылинки (точнее, слои пыли) двигаем как частицы.
#    Ионы и электроны в тысячи раз быстрее пыли и подстраиваются под неё мгновенно,
#    поэтому их учитываем формулой ε(k).
#
#    Теория [5, 6]:   ω·(ω + i·ν_d) = ω_pd² / ε(k)
#      ω_pd: плазменная частота пыли; ν_d: трение пыли о газ (формула Эпштейна [8]);
#      ε(k): во сколько раз ионы и электроны ослабляют поле пыли (экранировка):
#          ε(k) = 1 + 1/(k·λ_De)² - ω_pi² / (k²·(u² - V²) - i·ν_i·k·u)
#      1/(k·λ_De)²: электроны;  последняя дробь: ионы как жидкость, которая течёт со
#      скоростью u, трётся о газ (ν_i) и имеет давление (V² = T_i/M).
# =============================================================================
M_NE = 20.1797 * AMU          # масса иона неона, кг
PK4 = dict(p=40.0,            # давление неона, Па
           T_g=300.0,         # температура газа, К
           n_e=1.27e14,       # концентрация электронов, м⁻³
           T_e=8.56,          # температура электронов, эВ
           T_i=0.025,         # температура ионов, эВ (как у газа)
           E=240.0,           # поле разряда 2,4 В/см, в В/м
           n_d=1.0e11,        # концентрация пылинок, м⁻³
           Z_d=2200.0,        # заряд пылинки в зарядах электрона (знак минус)
           d=3.38e-6,         # диаметр пылинки, м
           m_d=3.1e-14)       # масса пылинки, кг
ISS = dict(wavelength=1.61e-3, v_wave=(16e-3, 33e-3), nu_d=105.0, E_thr=152.0)   # из статьи об опыте на МКС [7]:
#   длину волны и скорость гребней измерили, трение и порог авторы оценили расчётом


def dust_plasma(E=240.0, friction=True):
    """Все величины пылевой плазмы при поле разряда E (В/м). friction=False: без трения пыли."""
    P = PK4
    n_g = P["p"] / (K_B * P["T_g"])                       # концентрация атомов газа, м⁻³ (p = n·k_B·T)
    v_g = np.sqrt(8 * K_B * P["T_g"] / (np.pi * M_NE))    # средняя скорость атома газа, м/с
    a = P["d"] / 2                                        # радиус пылинки, м
    mu = 43.2 / P["p"]                                    # подвижность иона, м²/(В·с): 190 м/с при 50 Па и 2,2 В/см [9]
    n_i = P["n_e"] + P["Z_d"] * P["n_d"]                  # ионов столько, чтобы общий заряд был 0
    return dict(
        E=E, friction=friction, n_d=P["n_d"], m_d=P["m_d"], q_d=-P["Z_d"] * E_CHARGE,
        u_i=mu * E,                                       # скорость потока ионов u = μ·E, м/с
        nu_i=E_CHARGE / (M_NE * mu),                      # как часто ион сталкивается с атомом газа, 1/с
        nu_d=(1.39 * 4 * np.pi / 3 * a * a * n_g * M_NE * v_g / P["m_d"]) if friction else 0.0,  # трение пыли [8], 1/с
        w_pd=float(plasma_frequency(P["n_d"], P["m_d"], P["Z_d"] * E_CHARGE)),   # плазменная частота пыли
        w_pi=float(plasma_frequency(n_i, M_NE)),          # плазменная частота ионов
        V_i=np.sqrt(P["T_i"] * E_CHARGE / M_NE),          # тепловая скорость ионов, м/с
        lambda_De=np.sqrt(EPS0 * P["T_e"] / (P["n_e"] * E_CHARGE)))   # дебаевский радиус электронов, м


def screening(k, d):
    """ε(k): во сколько раз электроны и ионы ослабляют поле пыли для волны с числом k [5, 6].
    Частоту пылевой волны в ионной дроби не пишем: она в 20 000 раз меньше k·u."""
    k = np.asarray(k, dtype=float)
    electrons = 1 / (k * d["lambda_De"]) ** 2
    ions = -d["w_pi"] ** 2 / (k * k * (d["u_i"] ** 2 - d["V_i"] ** 2) - 1j * d["nu_i"] * k * d["u_i"])
    return 1 + electrons + ions


def dust_omega(k, d):
    """Корень квадратного уравнения ω² + i·ν_d·ω - ω_pd²/ε(k) = 0: ω = ω_r + iγ, рад/с."""
    nu = d["nu_d"]
    return -0.5j * nu + np.sqrt(d["w_pd"] ** 2 / screening(k, d) - 0.25 * nu * nu + 0j)


def dust_fastest_wave(d):
    """Самая быстро растущая пылевая волна: перебираем длины волн от 0,13 до 63 мм
    и берём ту, где γ больше всего. Возвращает (k, γ, ω_r)."""
    k = np.linspace(100.0, 50000.0, 5000)                 # волновые числа, рад/м
    w = dust_omega(k, d)
    i = int(np.argmax(w.imag))
    return k[i], w[i].imag, w[i].real


def dust_threshold(friction=True):
    """Порог: самое слабое поле разряда (В/м), при котором волна растёт (γ > 0).
    Считаем γ для полей от 0,5 до 6 В/см через 0,01 В/см и ищем, где γ переходит через 0."""
    E = np.arange(50.0, 600.0, 1.0)
    g = np.array([dust_fastest_wave(dust_plasma(e, friction))[1] for e in E])
    if g[0] > 0:
        return 0.0                                        # растёт при любом поле: порога нет
    i = int(np.nonzero(g > 0)[0][0])                      # первое поле, где γ > 0
    return float(np.interp(0.0, [g[i - 1], g[i]], [E[i - 1], E[i]]))


class DustPIC:
    """Расчёт частиц для пыли. Устроен как BeamPIC, но:
    частицы это слои пыли (электронов и ионов среди частиц нет);
    поле делим на ε(k): ионы и электроны ослабляют поле пыли;
    добавлено трение пыли о газ."""

    def __init__(self, E=240.0, friction=True, ng=512, npart=65536, n_waves=8, seed=1e-3):
        d = self.d = dust_plasma(E, friction)
        # --- теория: какая волна растёт быстрее всего
        self.k_main, self.gamma_th, self.omega_th = dust_fastest_wave(d)
        if self.gamma_th <= 0:                            # ниже порога: длину волны берём как без трения
            self.k_main = dust_fastest_wave(dust_plasma(E, False))[0]
            w = dust_omega(self.k_main, d)
            self.omega_th, self.gamma_th = float(w.real), float(w.imag)
        self.v_phase = self.omega_th / self.k_main        # скорость маленькой волны, м/с
        # --- кусок облака, сетка, шаг по времени
        self.m = n_waves
        self.L = 2 * np.pi * n_waves / self.k_main        # длина куска, м
        self.ng = ng
        self.dx = self.L / ng
        self.dt = 0.1 / d["w_pd"]                         # шаг по времени, с
        k = 2 * np.pi * np.arange(ng // 2 + 1) / self.L
        k[0] = 1.0
        self.gauss = 1.0 / (1j * k * EPS0 * screening(k, d))   # Гаусс с ослаблением: E_k = ρ_k/(i·k·ε₀·ε(k))
        self.gauss[0] = 0.0
        # --- слои пыли: ровно по куску, чуть сдвинуты (затравка); пыль холодная (v = 0)
        N = self.N = npart
        x0 = (np.arange(N) + 0.5) * self.L / N
        self.x = (x0 + seed / self.k_main * np.cos(self.k_main * x0)) % self.L
        self.v = np.zeros(N)
        # --- трение: Δv = (q/m)·E·Δt - ν·(средняя скорость за шаг)·Δt
        nu = d["nu_d"] * self.dt
        self._keep = (1 - 0.5 * nu) / (1 + 0.5 * nu)      # доля скорости, которая остаётся за шаг
        self._kick = d["q_d"] / d["m_d"] * self.dt / (1 + 0.5 * nu)   # толчок полем за шаг
        self.t = 0.0
        self.hist_t, self.hist_z = [], []
        self.field_from_charge()
        self.v -= 0.5 * d["q_d"] / d["m_d"] * self.dt * self.field_at_particles()
        self._record()

    def field_from_charge(self):
        """Заряд слоёв пыли на узлы (как в BeamPIC), потом поле с учётом ε(k)."""
        xi = self.x / self.dx
        i = np.minimum(xi.astype(np.int64), self.ng - 1)
        f = xi - i
        self._i, self._f = i, f
        c = np.bincount(i, weights=1 - f, minlength=self.ng + 1)
        c += np.bincount(i + 1, weights=f, minlength=self.ng + 1)
        c[0] += c[self.ng]
        self.n = c[:self.ng] * self.L / (self.N * self.dx)       # плотность пыли / средняя
        self.dn_k = np.fft.rfft(self.n - 1.0)                     # отклонение плотности по синусоидам
        rho = self.d["q_d"] * self.d["n_d"] * smooth(self.n - 1.0, 2)   # заряд пыли сверх среднего, Кл/м³
        self.E = np.fft.irfft(np.fft.rfft(rho) * self.gauss, self.ng)  # поле в узлах, В/м

    def field_at_particles(self):
        Ee = np.append(self.E, self.E[0])
        return Ee[self._i] * (1 - self._f) + Ee[self._i + 1] * self._f

    def step(self, n=1):
        for _ in range(n):
            self.v = self._keep * self.v + self._kick * self.field_at_particles()
            self.x = (self.x + self.v * self.dt) % self.L
            self.t += self.dt
            self.field_from_charge()
            self._record()

    def _record(self):
        self.hist_t.append(self.t)
        self.hist_z.append(2 * self.dn_k[self.m] / self.ng)      # главная волна: амплитуда и фаза

    def amplitude(self):
        """Амплитуда главной волны плотности: на сколько плотность в горбе больше средней (в долях)."""
        return 2 * abs(self.dn_k[self.m]) / self.ng

    def density(self):
        """Плотность пыли / средняя вдоль куска, слегка сглаженная, как на снимке камеры."""
        return smooth(self.n, 8)

    def gamma_measured(self):
        """γ из расчёта: наклон прямой ln A(t) от t = 0,05 с + 1/γ (лишние колебания от затравки
        уже малы) до момента, когда волна выросла до 0,1 (ещё маленькая). Считаем один раз."""
        if getattr(self, "_gamma_m", None) is None and self.amplitude() > 0.1:
            t, A = np.array(self.hist_t), np.abs(np.array(self.hist_z))
            big = int(np.nonzero(A > 0.1)[0][0])
            use = (t > 0.05 + 1 / self.gamma_th) & (t < t[big])
            if use.sum() >= 20:
                self._gamma_m = float(np.polyfit(t[use], np.log(A[use]), 1)[0])
        return getattr(self, "_gamma_m", None)

    def wave_speed(self, over=0.5):
        """Скорость волны в расчёте за последние over секунд: как быстро сдвигается главная
        волна. Сдвиг находим по её фазе φ: горб стоит там, где kx + φ = 0, значит x = -φ/k."""
        n = int(over / self.dt)                                   # сколько последних записей берём
        if len(self.hist_t) < n:
            return None
        t, z = np.array(self.hist_t[-n:]), np.array(self.hist_z[-n:])
        phase = np.unwrap(np.angle(z))                            # фаза без скачков на 2π
        return float(-np.polyfit(t, phase, 1)[0] / self.k_main)


# =============================================================================
# 5. ОКНА С ГРАФИКАМИ
# =============================================================================
STYLE = {"figure.facecolor": "#1a1a19", "axes.facecolor": "#232322", "axes.edgecolor": "#6a6a66",
         "axes.labelcolor": "#f0efec", "text.color": "#f0efec", "xtick.color": "#bdbcb3",
         "ytick.color": "#bdbcb3", "axes.grid": True, "grid.color": "#3a3a37", "font.size": 9,
         "axes.titlesize": 10, "axes.titleweight": "bold", "axes.titlelocation": "left",
         "legend.facecolor": "#232322", "legend.edgecolor": "#6a6a66", "legend.fontsize": 8, "axes.unicode_minus": False}
BLUE, ORANGE, GREEN, VIOLET, GREY = "#4b93e8", "#f07a3a", "#22b07d", "#9a8ff0", "#bdbcb3"


def wrap(text, width=100):
    return "\n".join(textwrap.wrap(text, width))


class ChoiceSlider:
    """Ползунок, который выбирает значение из списка."""

    def __init__(self, fig, rect, label, values, start, fmt):
        from matplotlib.widgets import Slider
        self.values = list(values)
        self.s = Slider(fig.add_axes(rect), label, 0, len(values) - 1, valinit=start, valstep=1,
                        color=VIOLET)
        self.s.valtext.set_text(fmt(self.value))
        self.s.on_changed(lambda _: self.s.valtext.set_text(fmt(self.value)))

    @property
    def value(self):
        return self.values[int(self.s.val)]


class Smooth:
    """Плавная анимация. Неподвижную часть окна (оси, подписи, легенды) рисуем один раз и
    запоминаем как фон. В каждом кадре кладём этот фон и рисуем поверх только то, что
    меняется (список self.moving). Это во много раз быстрее, чем рисовать всё окно заново."""

    def set_moving(self, artists):
        self.moving = [a for a in artists if a is not None]
        for a in self.moving:
            a.set_animated(True)                              # в фон не попадают
        if not hasattr(self, "bg"):
            self.fig.canvas.mpl_connect("draw_event", self.on_draw)
        self.bg = None
        self.fig.canvas.draw_idle()                           # новый фон нарисуется целиком

    def on_draw(self, event):
        """Окно нарисовано целиком (запуск, ползунок, новый размер): запоминаем фон."""
        c = self.fig.canvas
        self.bg = c.copy_from_bbox(self.fig.bbox) if c.supports_blit else None
        for a in self.moving:
            self.fig.draw_artist(a)

    def redraw(self):
        """Один кадр: фон плюс то, что меняется."""
        c = self.fig.canvas
        if self.bg is None or getattr(self, "dirty", False):  # фон изменился: рисуем всё заново
            self.dirty = False
            c.draw_idle()
            return
        c.restore_region(self.bg)
        for a in self.moving:
            self.fig.draw_artist(a)
        c.blit(self.fig.bbox)


class BeamWindow(Smooth):
    """Окно 1 «Пучок в плазме». Слева: частицы (график 1, справа от него скорости пучка) и
    поле (график 2). Справа: рост волны (3), теория γ(k) (4), спектрограмма (5), солитоны (6).
    Внизу: ползунки, кнопки, таблица чисел и текст «что происходит сейчас»."""

    def __init__(self):
        import matplotlib.pyplot as plt
        from matplotlib.widgets import Button
        plt.rcParams.update(STYLE)
        self.plt = plt
        fig = self.fig = plt.figure(figsize=(14, 8.2))
        fig.canvas.manager.set_window_title("Пучок в плазме")
        fig.text(0.015, 0.972, "Пучок электронов в плазме: волна растёт, захватывает электроны пучка, "
                 "перестаёт расти и распадается", fontsize=13, weight="bold", va="center")
        self.model = fig.text(0.015, 0.944, "", fontsize=8.3, color=GREY, va="center")
        # графики
        self.ax_ph = fig.add_axes([0.05, 0.47, 0.42, 0.42])
        self.ax_fv = fig.add_axes([0.475, 0.47, 0.06, 0.42], sharey=self.ax_ph)
        self.ax_E = fig.add_axes([0.05, 0.30, 0.42, 0.115])
        self.ax_A = fig.add_axes([0.605, 0.705, 0.165, 0.185])
        self.ax_g = fig.add_axes([0.825, 0.705, 0.165, 0.155])
        self.ax_sg = fig.add_axes([0.605, 0.415, 0.165, 0.19])
        self.ax_S = fig.add_axes([0.825, 0.415, 0.125, 0.19])
        self.cax = fig.add_axes([0.955, 0.415, 0.007, 0.19])
        self.ax_g_top = None
        # таблица чисел и текст на тёмной панели
        info = fig.add_axes([0.585, 0.015, 0.405, 0.30], facecolor="#232322")
        info.set_xticks([])
        info.set_yticks([])
        info.grid(False)
        info.axvline(0.575, color="#3a3a37")
        self.text = fig.text(0.592, 0.302, "", family="DejaVu Sans Mono", fontsize=7.6, va="top",
                             linespacing=1.32)
        self.stage_head = fig.text(0.823, 0.302, "", fontsize=8.5, weight="bold", va="top")
        self.stage = fig.text(0.823, 0.25, "", fontsize=8.0, color=GREY, va="top", linespacing=1.35)
        # управление
        self.show_sep = True
        self.btn = []
        for x, y, w, label, cb in ((0.05, 0.085, 0.10, "Пуск / пауза", self.toggle),
                                   (0.16, 0.085, 0.10, "Заново", self.reset),
                                   (0.27, 0.085, 0.20, "граница ямы: ВКЛ", self.toggle_sep),
                                   (0.05, 0.025, 0.42, "Пылевая плазма: опыт PK-4 на МКС  →", self.open_dust)):
            b = Button(fig.add_axes([x, y, w, 0.045]), label, color="#33332f", hovercolor="#4a4a44")
            b.label.set_color("#f0efec")
            b.on_clicked(lambda _, f=cb: f())
            self.btn.append(b)
        self.s_alpha = ChoiceSlider(fig, [0.11, 0.175, 0.12, 0.025], "n_b/n_p",
                                    [0.001, 0.002, 0.005, 0.01, 0.02, 0.05], 3, lambda v: f"{v:g}")
        self.s_vb = ChoiceSlider(fig, [0.35, 0.175, 0.10, 0.025], "v_b, 10⁶ м/с",
                                 [5e6, 1e7, 2e7], 1, lambda v: f"{v / 1e6:g}")
        for sl in (self.s_alpha, self.s_vb):
            sl.s.on_changed(lambda _: self.reset())
        self.running = False
        self.dust = None
        self.cb = None
        self.reset()
        self.timer = fig.canvas.new_timer(interval=40)
        self.timer.add_callback(self.tick)
        self.timer.start()

    def reset(self):
        s = self.sim = BeamPIC(alpha=self.s_alpha.value, vb=self.s_vb.value)
        self.model.set_text(f"Модель: кусок плазмы {s.L * 100:.2f} см (8 длин волны), концы склеены в кольцо. "
                            f"1D: всё меняется только вдоль пучка, по x. {2 * s.N:,} слоёв электронов, ".replace(",", " ")
                            + f"сетка {s.ng} ячеек, шаг {s.dt * 1e12:.1f} пс. Ионы стоят. "
                            "График 6: отдельное уравнение для огибающей волны.")
        for ax in (self.ax_ph, self.ax_fv, self.ax_E, self.ax_A, self.ax_g, self.ax_sg, self.ax_S, self.cax):  # чистим
            ax.cla()
        self.t_end = 45 / s.gamma_th
        self.E_scale = s.gamma_th ** 2 * M_E / (E_CHARGE * s.k_main)   # масштаб поля, В/м
        # 1. частицы: картинка, яркость = сколько слоёв попало в этот пиксель
        ax = self.ax_ph
        ax.set_title("1. Частицы: место x и скорость v")
        ax.set_ylabel("скорость v, 10⁶ м/с")
        ax.tick_params(labelbottom=False)
        self.vmin, self.vmax = -0.3 * s.vb / 1e6, 1.55 * s.vb / 1e6
        ax.set_xlim(0, s.L * 100)
        ax.set_ylim(self.vmin, self.vmax)
        ax.grid(False)
        self.im_ph = ax.imshow(self.phase_image(), origin="lower", aspect="auto", interpolation="nearest",
                               extent=[0, s.L * 100, self.vmin, self.vmax])
        self.xs = np.linspace(0, s.L, 600)
        self.sep, = ax.plot([], [], color="white", lw=1.0)
        if not hasattr(self, "labels"):                       # подписи цветов над графиком
            self.labels = [self.fig.text(x, 0.895, txt, color=col, fontsize=8, ha="right", va="bottom",
                                         weight="bold")
                           for x, txt, col in ((0.535, "— граница ямы волны", "white"),
                                               (0.42, "■ электроны пучка", ORANGE),
                                               (0.325, "■ электроны плазмы", BLUE))]
        # 1б. скорости электронов пучка
        ax = self.ax_fv
        ax.tick_params(labelleft=False)
        ax.set_xscale("log")
        ax.set_xlim(1e-4, 1)
        ax.set_xticks([1e-3, 1e-1])
        ax.set_xlabel("скорости\nпучка (доля)", fontsize=8)
        self.v_edges = np.linspace(self.vmin, self.vmax, 161) * 1e6
        self.v_mid = 0.5 * (self.v_edges[1:] + self.v_edges[:-1]) / 1e6
        ax.plot(np.maximum(self.beam_speeds(), 1e-5), self.v_mid, "--", color=GREY, lw=1)
        self.ln_fv, = ax.plot([], [], color=ORANGE, lw=1.4)
        ax.axhline(s.v_phase / 1e6, color=VIOLET, lw=0.8, ls=":")      # скорость волны
        ax.text(1.5e-4, s.v_phase / 1e6, "волна", color=VIOLET, fontsize=7, va="top")
        # 2. поле и сгустки
        ax = self.ax_E
        ax.set_title("2. Поле волны E (зелёная) и сгустки пучка (оранжевая)")
        ax.set_xlabel("координата x вдоль пучка, см")
        ax.set_xlim(0, s.L * 100)
        ax.set_ylim(-1.25, 1.6)                               # обе линии в долях своего максимума
        ax.set_yticks([-1, 0, 1])
        ax.set_yticklabels(["-max", "0", "max"], fontsize=7.5)
        self.ln_nb, = ax.plot([], [], color=ORANGE, lw=0.9)
        self.ln_E, = ax.plot([], [], color=GREEN, lw=1.3)
        self.E_note = ax.text(0.005, 0.97, "", transform=ax.transAxes, fontsize=7.5, va="top",
                              color="#f0efec")
        # 3. рост волны
        ax = self.ax_A
        ax.set_title("3. Как растёт волна")
        ax.set_xlabel("время t, нс")
        ax.set_ylabel("амплитуда поля, В/м")
        ax.set_yscale("log")
        ax.set_xlim(0, self.t_end * 1e9)
        ax.set_ylim(s.amplitude() / 3, 30 * self.E_scale)
        self.ln_A, = ax.plot([], [], color=GREEN, lw=1.4, label="расчёт частиц")
        self.ln_th, = ax.plot([], [], "--", color=GREY, lw=1.1, label="теория: e^(γt)")
        self.pt_sat, = ax.plot([], [], "o", color="white", ms=5, label="рост остановился")
        ax.legend(loc="lower right", fontsize=6.8)
        # 4. теория γ(k); сверху та же ось в длинах волн λ = 2π/k
        ax = self.ax_g
        if self.ax_g_top is not None:
            self.ax_g_top.remove()
        ax.set_title("4. Теория: инкремент γ(k)")
        ax.set_xlabel("волновое число k, 1/см")
        ax.set_ylabel("γ, 10⁸ 1/с")
        k = np.linspace(0.45, 1.7, 400) * s.k_main
        g, _ = growth_rate(k, s.n_p, s.alpha, s.vb)
        ax.plot(k / 100, g / 1e8, color=VIOLET, lw=1.5, label="теория")
        self.pt_g, = ax.plot([], [], "o", color=GREEN, ms=7, label="расчёт частиц")
        ax.axvline(s.wp / s.vb / 100, color=GREY, lw=0.8, ls=":", label="k = ω_p/v_b")
        ax.set_xlim(k[0] / 100, k[-1] / 100)
        ax.set_ylim(0, 1.4 * g.max() / 1e8)
        ax.legend(loc="upper right", fontsize=6.5)
        top = self.ax_g_top = ax.secondary_xaxis("top", functions=(lambda q: 2 * np.pi / np.maximum(q, 1e-9),
                                                                     lambda q: 2 * np.pi / np.maximum(q, 1e-9)))
        top.set_xticks(np.round(2 * np.pi / s.k_main * 100 * np.array([2, 1.5, 1.2, 1, 0.8]), 2))
        top.tick_params(labelsize=7.5)
        top.set_xlabel("λ, см", fontsize=8, labelpad=1)
        # 5. спектрограмма: энергия волн с разными k во времени (расчёт частиц)
        ax = self.ax_sg
        ax.set_title("5. Спектрограмма: какие волны есть")
        ax.set_xlabel("время t, нс")
        ax.set_ylabel("волновое число k, 1/см")
        ax.grid(False)
        self.n_modes = 3 * s.m                                # волны до 3·k главной
        self.NT = 300                                         # столбцов по времени
        self.sg = np.full((self.n_modes, self.NT), -20.0)
        self.sg_col = 0
        dk = 2 * np.pi / s.L / 100
        self.im_sg = ax.imshow(self.sg, origin="lower", aspect="auto", cmap="viridis", vmin=-14, vmax=0,
                               interpolation="nearest",
                               extent=[0, self.t_end * 1e9, 0.5 * dk, (self.n_modes + 0.5) * dk])
        ax.text(0.98, 0.04, "ярче = больше энергии (шкала 10¹⁴ раз)", transform=ax.transAxes, ha="right",
                fontsize=6.8, color="#f0efec")
        # 6. солитоны: высота огибающей |a| вдоль куска (по x) и во времени (вверх)
        ax = self.ax_S
        ax.set_title("6. Солитоны (огибающая)")
        ax.set_xlabel("x, см")
        ax.set_ylabel("время после остановки, нс")
        ax.grid(False)
        self.env = None
        self.cmap = self.plt.get_cmap("magma")
        self.rows = np.zeros((240, 512, 4), np.uint8)          # картинка: 240 моментов × 512 мест, цвета
        self.rows[:] = (35, 35, 34, 255)                       # пока пусто: цвет фона
        self.im = ax.imshow(self.rows, origin="lower", aspect="auto", cmap="magma", vmin=0, vmax=3,
                            interpolation="nearest", extent=[0, s.L * 100, 0, 1])
        self.cb = self.fig.colorbar(self.im, cax=self.cax)
        self.cb.set_label("высота / A", fontsize=7.5, labelpad=1)
        self.cax.tick_params(labelsize=7)
        self.wait_S = ax.text(0.5, 0.5, "появится, когда\nрост остановится", transform=ax.transAxes,
                              ha="center", va="center", color=GREY, fontsize=8.5)
        self.th_anchor = None
        self.frame = 0
        self.update()
        # меняются в каждом кадре
        self.set_moving([self.im_ph, self.sep, self.ln_fv, self.ln_nb, self.ln_E, self.E_note, self.ln_A, self.ln_th,
                         self.pt_sat, self.pt_g, self.im_sg, self.im, self.text, self.stage_head, self.stage])

    def phase_image(self, nx=560, nv=280):
        """Картинка графика 1: сколько слоёв плазмы и пучка попало в каждый пиксель.
        Чем больше слоёв, тем ярче цвет (как фотография с долгой выдержкой)."""
        s = self.sim
        img = np.empty((nv, nx, 3))
        img[:] = (0.137, 0.137, 0.133)                         # цвет фона
        for part, color, full in ((slice(0, s.N), BLUE, 40.0), (slice(s.N, 2 * s.N), ORANGE, 10.0)):
            ix = (s.x[part] / s.L * nx).astype(int)
            iv = ((s.v[part] / 1e6 - self.vmin) / (self.vmax - self.vmin) * nv).astype(int)
            ok = (iv >= 0) & (iv < nv) & (ix >= 0) & (ix < nx)
            count = np.bincount(iv[ok] * nx + ix[ok], minlength=nx * nv).reshape(nv, nx)
            a = np.sqrt(np.minimum(count * (nx * nv) / (s.N * full), 1.0))[..., None]   # яркость 0..1
            rgb = np.array([int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)])
            img += a * (rgb - img) * 0.95
        return (img * 255).astype(np.uint8)

    def beam_speeds(self):
        """Доля электронов пучка в каждом интервале скоростей (график 1б)."""
        s = self.sim
        return np.histogram(s.v[s.N:], self.v_edges)[0] / s.N

    def toggle(self):
        self.running = not self.running
        self.update()
        self.redraw()

    def toggle_sep(self):
        """Кнопка «граница ямы»: показать или спрятать белую линию на графике 1."""
        self.show_sep = not self.show_sep
        self.btn[2].label.set_text("граница ямы: " + ("ВКЛ" if self.show_sep else "ВЫКЛ"))
        self.update()
        self.dirty = True                                     # надпись на кнопке в фоне: нарисуем всё
        self.redraw()

    def tick(self):
        if self.running and self.sim.t < self.t_end:
            self.sim.step(5)
            self.frame += 1
            self.update(texts=self.frame % 5 == 0 or self.sim.t >= self.t_end)   # текст раз в 5 кадров
            self.redraw()

    def start_envelope(self, j):
        """Рост остановился (запись j): запускаем уравнение огибающей с амплитудой A = поле в этот момент.
        Время огибающей T_env = 14/(Q·A²): за него из шума 1 % успевают вырасти солитоны.
        Картинка 6 заполняется до конца показа; время огибающей на её оси."""
        s = self.sim
        A0, ng = s.hist_A[j], 2048
        K_mi = Envelope(s.n_p, A0, s.L, ng=64).K_mi
        while ng < 16384 and ng < 20 * K_mi * s.L:             # на один горб модуляции хотя бы 20 точек
            ng *= 2
        self.env = Envelope(s.n_p, A0, s.L, ng=ng)
        self.t_sat = s.hist_t[j]
        self.T_env = 14 / self.env.rate_mi
        self.im.set_extent([0, s.L * 100, 0, self.T_env * 1e9])
        self.ax_S.set_ylim(0, self.T_env * 1e9)
        self.wait_S.set_visible(False)
        self.filled = 0
        self.dirty = True                                     # фон графика 6 изменился

    def update_envelope(self):
        s, e = self.sim, self.env
        frac = min((s.t - self.t_sat) / (self.t_end - self.t_sat), 1.0)
        e.step_to(frac * self.T_env)
        n = int(frac * (len(self.rows) - 1))                  # строки картинки до момента сейчас
        m = (np.abs(e.a) / e.A0).reshape(512, -1).max(axis=1)  # 512 мест: самое высокое в каждом
        self.rows[self.filled:n + 1] = self.cmap(m / 3, bytes=True)   # 0..3·A: от тёмного к светлому
        self.filled = n + 1
        self.im.set_data(self.rows)

    def update(self, texts=True):
        """Обновить графики; таблицу и текст, если texts (в анимации раз в 5 кадров)."""
        s = self.sim
        A = s.amplitude()
        # график 1
        self.im_ph.set_data(self.phase_image())
        if self.show_sep and A > 0.05 * self.E_scale:        # белую линию рисуем, когда волна заметна
            vu, vd = s.separatrix(self.xs)
            self.sep.set_data(np.r_[self.xs, np.nan, self.xs] * 100, np.r_[vu, np.nan, vd] / 1e6)
        else:
            self.sep.set_data([], [])
        self.ln_fv.set_data(np.maximum(self.beam_speeds(), 1e-5), self.v_mid)
        # график 2
        xg = np.arange(s.ng) * s.dx * 100
        Em = max(np.abs(s.E).max(), 1e-30)
        self.ln_E.set_data(xg, s.E / Em)
        dnb = smooth(s.n_beam / s.n_b - 1, 4) * 100           # пучок: отклонение от средней, %
        Dm = max(np.abs(dnb).max(), 1e-30)
        self.ln_nb.set_data(xg, dnb / Dm)
        self.E_note.set_text(f"наибольшее поле {Em / 1e3:.3g} кВ/м,   плотность пучка неровная на ±{Dm:.3g} %")
        # график 3
        t = np.array(s.hist_t)
        self.ln_A.set_data(t * 1e9, s.hist_A)
        if self.th_anchor is None and s.t >= 4 / s.gamma_th:   # теорию прикладываем к расчёту в t = 4/γ
            i = int(np.searchsorted(t, 4 / s.gamma_th))
            self.th_anchor = (t[i], s.hist_A[i])
        if self.th_anchor is not None:
            tt = np.linspace(0, self.t_end, 100)
            self.ln_th.set_data(tt * 1e9, self.th_anchor[1] * np.exp(s.gamma_th * (tt - self.th_anchor[0])))
        j = s.saturation()
        g_m = s.gamma_measured()
        if j is not None:
            self.pt_sat.set_data([s.hist_t[j] * 1e9], [s.hist_A[j]])
        # график 4
        if g_m is not None:
            self.pt_g.set_data([s.k_main / 100], [g_m / 1e8])
        # график 5: столбец «сейчас»: энергия каждой волны k = 1..24 (·2π/L), доля от наибольшей за всё время
        col = min(int(s.t / self.t_end * self.NT), self.NT - 1)
        A2 = (2 * np.abs(s.Ek[1:self.n_modes + 1]) / s.ng) ** 2  # квадрат амплитуды каждой волны, (В/м)²
        A_ref = 3.12 * self.E_scale                            # примерно поле при остановке роста
        self.sg[:, min(self.sg_col, col):col + 1] = np.log10(A2 / A_ref ** 2 + 1e-30)[:, None]
        self.sg_col = col + 1
        self.im_sg.set_data(self.sg)
        # график 6
        if j is not None and self.env is None:
            self.start_envelope(j)
        if self.env is not None:
            self.update_envelope()
        if not texts:
            return
        # таблица чисел
        K = s.kinetic()
        K0 = getattr(self, "K_start", None)
        if K0 is None or s.t == 0:
            K0 = self.K_start = K
        W_E = 0.5 * EPS0 * np.mean(s.E ** 2)
        lines = [f"плазменная частота f_p      {s.wp / 2 / np.pi / 1e6:6.0f} МГц",
                 f"самая быстрая волна λ       {2 * np.pi / s.k_main * 100:6.2f} см",
                 f"скорость волны / пучка      {s.v_phase / s.vb:6.2f}",
                 f"инкремент γ: теория         {s.gamma_th / 1e8:6.2f}·10⁸ 1/с",
                 "             расчёт         " + (f"{g_m / 1e8:6.2f}·10⁸ 1/с ({abs(g_m / s.gamma_th - 1) * 100:.1f} %)"
                                                   if g_m else "  после остановки роста")]
        if j is not None:
            As = s.hist_A[j]
            lines += [f"рост остановился при t      {s.hist_t[j] * 1e9:6.1f} нс",
                      f"  поле A                    {As / 1e3:6.1f} кВ/м",
                      f"  качание в яме ω_B/γ       {s.bounce_frequency(As) / s.gamma_th:6.2f} (теория 1.8)"]
        lines += [f"пучок отдал                 {(K0[1] - K[1]) / K0[1] * 100:6.1f} % энергии",
                  f"  получили: поле / плазма   {W_E / K0[1] * 100:4.1f} / {(K[0] - K0[0]) / K0[1] * 100:.1f} %",
                  f"  ошибка (сохранение)       {s.energy_error() * 100:6.2f} %"]
        if self.env is not None:
            nsol, top, w_c, w_t = self.env.solitons()
            lines += [f"солитонов выше 1,5·A        {nsol:6d}, самый {top / self.env.A0:.1f}·A",
                      "  ширина: расчёт / теория   " + (f"{w_c * 1e3:.2f} / {w_t * 1e3:.2f} мм" if nsol else "  нет")]
        lines += [f"время t                     {s.t * 1e9:6.1f} нс  " + ("▶ идёт" if self.running else "‖ пауза")]
        self.text.set_text("\n".join(lines))
        # что происходит сейчас
        if s.t < 4 / s.gamma_th:
            head, st = "1. НАЧАЛО", ("Пучок почти ровный: его плотность неровная всего на 0,01 % (затравка). "
                                     "Из этой неровности начинает расти волна.")
        elif j is None:
            head, st = "2. РОСТ", ("Волна тормозит электроны пучка, они собираются в сгустки (график 2) и "
                                   "отдают волне энергию. Волна растёт как e^(γt): на графике 3 это прямая. "
                                   "На графике 5 светится одна полоса: одна волна.")
        elif self.env is None or self.env.solitons()[0] == 0:
            head, st = "3. ЗАХВАТ, РОСТ ОСТАНОВИЛСЯ", (
                "Электроны пучка застряли в ямах волны (внутри белой линии на графике 1) и крутятся там "
                "«вихрями»: полоборота отдают энергию волне, полоборота забирают обратно. Волне больше "
                "ничего не достаётся. Пучок расплылся по скоростям (справа от графика 1).")
        else:
            head, st = "4. СОЛИТОНЫ, НАЧАЛО ТУРБУЛЕНТНОСТИ", (
                "Ровная волна распадается на горбы поля, солитоны (график 6): сильное поле выталкивает "
                "плазму, и волна стягивается туда ещё сильнее. Вихри раскачивают соседние волны: на "
                "графике 5 рядом с главной полосой постепенно загораются другие. Энергия расходится "
                "из одной волны во многие: это начало турбулентности.")
        self.stage_head.set_text(wrap(head, 30))
        self.stage.set_text(wrap(st, 38))

    def open_dust(self):
        self.running = False
        self.dust = DustWindow(self.plt)
        self.dust.fig.show()
        return self.dust


class DustWindow(Smooth):
    """Окно 2 «Пылевая плазма (PK-4 на МКС)»: 4 графика, таблица чисел, кнопки."""

    def __init__(self, plt=None):
        if plt is None:
            import matplotlib.pyplot as plt
        from matplotlib.widgets import Button
        plt.rcParams.update(STYLE)
        self.plt = plt
        fig = self.fig = plt.figure(figsize=(14, 8.2))
        fig.canvas.manager.set_window_title("Пылевая плазма (PK-4 на МКС)")
        fig.text(0.06, 0.968, "Пылевая плазма (опыт PK-4 на МКС): поток ионов раскачивает волны "
                 "в облаке пыли", fontsize=13, weight="bold")
        self.model = fig.text(0.06, 0.94, "", fontsize=8.8, color=GREY)
        self.ax_n = fig.add_axes([0.06, 0.77, 0.47, 0.12])
        self.ax_cam = fig.add_axes([0.06, 0.29, 0.47, 0.36])
        self.ax_A = fig.add_axes([0.64, 0.64, 0.33, 0.25])
        self.ax_thr = fig.add_axes([0.64, 0.36, 0.33, 0.20])
        self.text = fig.text(0.62, 0.275, "", family="DejaVu Sans Mono", fontsize=8.4, va="top")
        self.stage = fig.text(0.06, 0.20, "", fontsize=9.5, va="top")
        self.btn = []
        for x, label, cb in ((0.06, "Пуск / пауза", self.toggle), (0.16, "Заново", self.reset)):
            b = Button(fig.add_axes([x, 0.025, 0.09, 0.045]), label, color="#33332f", hovercolor="#4a4a44")
            b.label.set_color("#f0efec")
            b.on_clicked(lambda _, f=cb: f())
            self.btn.append(b)
        self.friction = True                                  # трение пыли о газ: есть / нет
        self.b_fr = Button(fig.add_axes([0.26, 0.025, 0.15, 0.045]), "", color="#33332f", hovercolor="#4a4a44")
        self.b_fr.label.set_color("#f0efec")
        self.b_fr.on_clicked(lambda _: self.toggle_friction())
        self.btn.append(self.b_fr)
        self.s_E = ChoiceSlider(fig, [0.53, 0.04, 0.12, 0.03], "поле разряда, В/см",
                                [100.0, 150.0, 200.0, 240.0, 300.0, 400.0], 3, lambda v: f"{v / 100:g}")
        self.s_E.s.on_changed(lambda _: self.reset())
        self.E_thr = dust_threshold(True)                    # порог считаем один раз
        Es = np.linspace(10, 450, 89)                         # для графика 4
        self.curve_E = Es / 100
        self.curve_fr = [dust_fastest_wave(dust_plasma(E, True))[1] for E in Es]
        self.curve_nofr = [dust_fastest_wave(dust_plasma(E, False))[1] for E in Es]
        self.running = False
        self.reset()
        self.timer = fig.canvas.new_timer(interval=40)
        self.timer.add_callback(self.tick)
        self.timer.start()

    def toggle_friction(self):
        self.friction = not self.friction
        self.reset()

    def reset(self):
        self.b_fr.label.set_text("трение пыли о газ: " + ("ЕСТЬ" if self.friction else "НЕТ"))
        s = self.sim = DustPIC(E=self.s_E.value, friction=self.friction)
        self.t_end = max(1.0, 20 / s.gamma_th) if s.gamma_th > 0 else 3.0   # показ до слияния гребней
        self.model.set_text(f"Модель: кусок пылевого облака длиной {s.L * 1e3:.1f} мм (8 длин волны), "
                            "концы склеены в кольцо. 1D: всё меняется только вдоль трубки, по x. "
                            "Пыль двигаем как частицы, ионы и электроны учитываем формулой ε(k).")
        for ax in (self.ax_n, self.ax_cam, self.ax_A, self.ax_thr):
            ax.cla()
        L = s.L * 1e3
        self.xg = np.arange(s.ng) * s.dx * 1e3
        # 1. плотность пыли сейчас
        ax = self.ax_n
        ax.set_title("1. Плотность пыли вдоль облака сейчас")
        ax.set_xlabel("координата x вдоль облака, мм")
        ax.set_ylabel("плотность /\nсредняя")
        ax.set_xlim(0, L)
        ax.set_ylim(0, 5)
        self.ln_n, = ax.plot([], [], color=ORANGE, lw=1.3)
        # 2. «камера»
        ax = self.ax_cam
        self.T_cam = 1.5 * s.L / max(abs(s.v_phase), 1e-6)   # за это время волна проходит 1,5 куска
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
        ax.set_ylabel("амплитуда волны\n(доля от средней плотности)")
        ax.set_yscale("log")
        ax.set_xlim(0, self.t_end)
        ax.set_ylim(1e-4, 5)
        self.ln_A, = ax.plot([], [], color=GREEN, lw=1.5, label="расчёт частиц")
        self.ln_th, = ax.plot([], [], "--", color=GREY, lw=1.2, label="теория: рост как e^(γt)")
        ax.legend(loc="lower right")
        self.th_anchor = None
        # 4. порог
        ax = self.ax_thr
        ax.set_title("4. Порог: при каком поле разряда волны растут")
        ax.set_xlabel("поле разряда E, В/см")
        ax.set_ylabel("инкремент γ, 1/с")
        ax.plot(self.curve_E, self.curve_fr, color=VIOLET, lw=1.5, label="с трением пыли")
        ax.plot(self.curve_E, self.curve_nofr, "--", color=GREY, lw=1.2, label="без трения пыли")
        ax.axhline(0, color="#6a6a66", lw=0.8)
        ax.axvline(2.4, color=ORANGE, lw=1.2, label="поле в опыте на МКС")
        ax.plot([self.E_thr / 100], [0], "o", color="white", ms=7, label=f"порог {self.E_thr / 100:.2f} В/см")
        ax.axvline(s.d["E"] / 100, color=GREEN, lw=1, ls=":", label="поле сейчас")
        ax.legend(loc="upper left", fontsize=7)
        self.update()
        self.set_moving([self.ln_n, self.im, self.ln_A, self.ln_th, self.text, self.stage])

    def toggle(self):
        self.running = not self.running
        self.update()
        self.redraw()

    def tick(self):
        if self.running and self.sim.t < self.t_end:
            self.sim.step(10)                               # 10 шагов за кадр = 4,7 мс времени опыта
            self.update()
            self.redraw()

    def update(self):
        s, d = self.sim, self.sim.d
        n = s.density()
        # график 1
        self.ln_n.set_data(self.xg, n)
        # график 2: новая строка сверху, старые сдвигаются вниз
        while s.t >= self.cam_next:
            self.cam = np.roll(self.cam, 1, axis=0)
            self.cam[0] = np.interp(np.linspace(0, s.L, 256), np.arange(s.ng) * s.dx, n)
            self.cam_next += self.T_cam / 200
        self.im.set_data(self.cam)
        # график 3
        t = np.array(s.hist_t)
        A = np.abs(np.array(s.hist_z))
        self.ln_A.set_data(t, A)
        if self.th_anchor is None and s.t >= 0.05:          # теорию прикладываем к расчёту в t = 0,05 с
            i = int(np.searchsorted(t, 0.05))
            self.th_anchor = (t[i], A[i])
        if self.th_anchor is not None:
            tt = np.linspace(0, self.t_end, 200)
            self.ln_th.set_data(tt, np.minimum(self.th_anchor[1] * np.exp(s.gamma_th * (tt - self.th_anchor[0])), 1e3))
        # таблица чисел
        g_m = s.gamma_measured()
        v_now = s.wave_speed() if s.t > 0.5 else None
        lines = [f"скорость потока ионов u         {d['u_i']:6.0f} м/с",
                 f"трение пыли о газ ν_d           {d['nu_d']:6.0f} 1/с     (МКС: {ISS['nu_d']:.0f})",
                 f"длина самой быстрой волны λ     {2 * np.pi / s.k_main * 1e3:6.2f} мм      (МКС: {ISS['wavelength'] * 1e3:.1f})",
                 f"инкремент γ: теория             {s.gamma_th:6.1f} 1/с"
                 + ("" if s.gamma_th > 0 else "     (меньше 0: волна гаснет)"),
                 "             расчёт             " + (f"{g_m:6.1f} 1/с" if g_m else "  будет, когда волна вырастет"
                                                    if s.gamma_th > 0 else "     -     (волна не растёт)"),
                 f"скорость волны: теория          {s.v_phase * 1e3:6.1f} мм/с    (маленькая волна)",
                 "                расчёт сейчас   " + (f"{v_now * 1e3:6.1f} мм/с" if v_now is not None else "     -")
                 + f"    (МКС: от {ISS['v_wave'][0] * 1e3:.0f} до {ISS['v_wave'][1] * 1e3:.0f})",
                 f"порог по полю                   {self.E_thr / 100:6.2f} В/см    (оценка авторов: {ISS['E_thr'] / 100:.1f})",
                 f"расчёт: слоёв пыли {s.N:,}, ячеек {s.ng}, шаг Δt = {s.dt * 1e3:.2f} мс".replace(",", " ", 1),
                 f"время t                         {s.t:6.2f} с   " + ("▶ идёт" if self.running else "‖ пауза")]
        self.text.set_text("\n".join(lines))
        # что происходит сейчас
        if s.gamma_th <= 0:
            st = (f"НИЖЕ ПОРОГА. Поток ионов приносит волне меньше энергии, чем отнимает трение пыли "
                  f"о газ: волны гаснут. Нужно поле больше {self.E_thr / 100:.2f} В/см.")
        elif A.max() < 0.3:                                 # волна ещё маленькая
            st = ("РОСТ. Поток ионов отдаёт энергию волне плотности пыли (как пучок в окне 1). "
                  "Волна растёт как e^(γt): на графике 3 это прямая линия.")
        elif self.friction or n.max() >= 1.8:
            st = ("ГРЕБНИ. Волна стала большой: пыль собралась в узкие плотные гребни (графики 1 и 2). "
                  "Они бегут вдоль облака: на графике 2 это наклонные яркие полосы, как на снимках с МКС.")
        else:
            st = ("БЕЗ ТРЕНИЯ ПЫЛИ. Волна быстро выросла, пылинки разогнались и проскочили гребни: "
                  "гребни размылись. С трением (как на МКС) гребни держатся.")
        self.stage.set_text(wrap(st))


# =============================================================================
# 6. ПРОВЕРКИ И ЗАПУСК
# =============================================================================
def test_plasma_frequency():
    """f_p = 898 МГц при n = 10¹⁶ м⁻³ (справочник: f_p = 8,98·√n Гц)."""
    f = plasma_frequency(1e16) / (2 * np.pi)
    assert abs(f / (8.98 * np.sqrt(1e16)) - 1) < 1e-3


def test_theory_known_value():
    """Теория: при n_b/n_p = 0,01 инкремент γ = 0,1365·ω_p."""
    g = fastest_wave(1e16, 0.01, 1e7)[1] / plasma_frequency(1e16)
    assert abs(g - 0.1365) < 5e-4


def test_beam_pic():
    """Пучок: γ из расчёта совпадает с теорией до 3 %; энергия сохраняется лучше 1 %;
    рост останавливается, когда частота качания в яме ω_B около 1,8γ."""
    s = BeamPIC()
    while s.saturation() is None and s.t < 40 / s.gamma_th:
        s.step(20)
    j = s.saturation()
    assert j is not None
    assert abs(s.gamma_measured() / s.gamma_th - 1) < 0.03
    assert s.energy_error() < 0.01
    assert 1.6 < s.bounce_frequency(s.hist_A[j]) / s.gamma_th < 2.0


def test_soliton():
    """Солитон a = a_max/ch(x/w) с шириной w = √(2P/Q)/a_max не расплывается:
    через 20 «своих» времён высота та же (до 1 %), форма та же (до 1 %), норма точно та же."""
    e = Envelope(1e16, 2e4, 0.0855, noise=0)
    top = 3e4
    w = np.sqrt(2 * e.P / e.Q) / top
    shape = top / np.cosh((e.x - e.L / 2) / w)
    e.a = shape.astype(complex)
    e.N0 = e.norm()
    e.step_to(20 / (e.Q * top ** 2))
    assert abs(np.abs(e.a).max() / top - 1) < 0.01
    assert np.abs(np.abs(e.a) - shape).max() < 0.01 * top
    assert abs(e.norm() / e.N0 - 1) < 1e-9


def test_modulation_growth():
    """Модуляционная неустойчивость: малая модуляция с числом K растёт со скоростью из теории
    Γ = P·K·√(2Q·A²/P - K²) (до 3 %). Быстрее всего при K = A·√(Q/P), там Γ = Q·A²."""
    e = Envelope(1e16, 2e4, 0.0855, noise=0)
    m = int(round(e.K_mi / e.K[1]))                      # модуляция с числом K = K_mi на сетке
    K = e.K[m]
    e.a = e.A0 * (1 + 1e-6 * np.cos(K * e.x)).astype(complex)
    G = e.P * K * np.sqrt(2 * e.Q * e.A0 ** 2 / e.P - K ** 2)
    hump = []
    for t in (3 / G, 6 / G):
        e.step_to(t)
        hump.append(np.abs(np.fft.fft(e.a)[m]))
    assert abs(np.log(hump[1] / hump[0]) / (3 / G) / G - 1) < 0.03
    assert abs(G / e.rate_mi - 1) < 0.01


def test_dust_threshold():
    """Пыль: с трением порог от 1,5 до 2 В/см, без трения порога нет."""
    assert 150 < dust_threshold(True) < 200
    assert dust_threshold(False) == 0.0


def test_dust_pic():
    """Пыль: γ из расчёта совпадает с теорией до 3 %; маленькая волна бежит со скоростью
    из теории (до 3 %); гребни бегут со скоростью от 16 до 33 мм/с, как на МКС."""
    s = DustPIC()
    while s.amplitude() < 0.05:
        s.step(20)
    assert abs(s.wave_speed(0.2) / s.v_phase - 1) < 0.03
    while s.t < 2.0:
        s.step(20)
    assert abs(s.gamma_measured() / s.gamma_th - 1) < 0.03
    assert ISS["v_wave"][0] < s.wave_speed() < ISS["v_wave"][1]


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
    ap = argparse.ArgumentParser(description="Пучково-плазменная неустойчивость (простая модель)")
    ap.add_argument("--dust", action="store_true", help="окно пылевой плазмы")
    ap.add_argument("--test", action="store_true", help="автоматические проверки")
    ap.add_argument("--table", action="store_true", help="таблица амплитуд насыщения (около 2 минут)")
    a = ap.parse_args()
    if a.test:
        sys.exit(0 if run_tests() else 1)
    if a.table:
        print(" n_b/n_p  v_b, 10⁶ м/с   A, кВ/м: расчёт   захват   квазилинейная теория")
        for alpha, vb, A, A_trap, A_ql in saturation_table():
            print(f"{alpha:8g}  {vb / 1e6:8g}       {A / 1e3:10.1f}  {A_trap / 1e3:8.1f}  {A_ql / 1e3:14.1f}")
        return None
    import matplotlib.pyplot as plt
    w = DustWindow(plt) if a.dust else BeamWindow()
    plt.show()
    return w


if __name__ == "__main__":
    main()
