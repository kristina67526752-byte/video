#!/usr/bin/env python3
"""
ПУЧКОВО-ПЛАЗМЕННАЯ НЕУСТОЙЧИВОСТЬ (вариант И11). Вся программа в одном файле.
Все величины — в единицах СИ (м, с, кг, Кл, В/м, м⁻³, К).

Как запустить (Python 3.9+, библиотеки numpy, matplotlib, scipy):
    python3 beam_plasma.py                  окно модели: пучок электронов в плазме
    python3 beam_plasma.py --preset pk4     окно пылевой плазмы (эксперимент PK-4 на МКС)
    python3 beam_plasma.py --preset crystal окно «Плазменный кристалл» (опыты на МКС)
    python3 beam_plasma.py --test           автоматические проверки
    python3 beam_plasma.py --experiments    все вычислительные эксперименты (папка results/)
    python3 beam_plasma.py --experiments E9 только плазменный кристалл (около минуты)
В IDLE: открыть этот файл и нажать F5.

Что делает программа
    Через плазму летит пучок электронов. Он раскачивает электрическую волну
    (ленгмюровскую), волна растёт, захватывает электроны пучка и перестаёт расти
    (насыщение). Программа считает это двумя способами: по формулам (теория) и
    прямым расчётом движения частиц (метод частиц в ячейках, PIC), и сравнивает.
    Отдельное окно (кнопка «Пылевая плазма») повторяет эксперимент «Плазменный
    кристалл-4» на МКС: поток ионов раскачивает волны в облаке пыли — та же неустойчивость.
    Окно «Плазменный кристалл» показывает то, что в репортаже и книге [19]: в невесомости
    пылинки выстраиваются в объёмный кристалл, а поток ионов раскачивает в нём волны,
    и кристалл плавится. Здесь каждая пылинка считается отдельно (1404 пылинки).

Разделы файла (в каждом разделе указано, из какой статьи взята формула или приём)
    1. Физические постоянные и параметры плазмы ...... [9]
    2. Проверка допущений модели ..................... [9]
    3. Линейная теория: дисперсионное уравнение ...... [1–5, 8]
    4. Метод частиц в ячейках (PIC) ................... [4, 7]
    5. Обработка счёта: инкремент, насыщение, плато .. [3, 6]
    6. Окно программы
    7. Пылевая плазма: эксперимент PK-4 на МКС ........ [5, 7, 10–18]
    8. Плазменный кристалл и его плавление волнами .... [10, 13, 15, 19–37]
    9. Вычислительные эксперименты
   10. Автоматические проверки
   11. Запуск

Список литературы (полностью, по ГОСТ Р 7.0.100-2018, — в REFERENCES ниже и в
окне программы по кнопке «Литература»):
    [1] Ахиезер, Файнберг, 1949 — неустойчивость пучка в плазме, дисперсионное уравнение
    [2] Bohm, Gross, 1949 — колебания тёплой плазмы: ω² = ω_p² + 3k²v_T²
    [3] O'Neil, Winfrey, Malmberg, 1971 — слабый холодный пучок: инкремент, захват, насыщение
    [4] Thode, Sudan, 1973 — релятивистский пучок, продольная масса mγ³
    [5] Fried, Conte, 1961 — функция дисперсии плазмы Z(ζ)
    [6] Веденов, Велихов, Сагдеев, 1961 — квазилинейная теория, плато
    [7] Birdsall, Langdon, 1991 (переиздание 2018) — метод частиц в ячейках (PIC)
    [8] Александров, Богданкевич, Рухадзе, 1988 — учебник: дисперсионное уравнение, сепаратриса
    [9] NRL Plasma Formulary, 2019 — справочные формулы плазмы
   [10] Фортов, Храпак, Храпак, Молотков, Петров, 2004 — обзор «Пылевая плазма» (УФН)
   [11] Fortov и др., 2000 — механизм пылезвуковой неустойчивости в тлеющем разряде
   [12] Pustylnik и др., 2025 — установка PK-4: 10 лет на МКС
   [13] Jaiswal, …, Fortov и др., 2018 — волны плотности пыли в PK-4 на МКС: измерения
   [14] Rao, Shukla, Yu, 1990 — пылевой звук
   [15] Epstein, 1924 — трение шара о разреженный газ
   [16] Bhatnagar, Gross, Krook, 1954 — модель столкновений BGK
   [17] Rosenberg, 1996 — неустойчивость потока ионов сквозь пыль (с BGK)
   [18] Matthews и др., 2021 — скорость дрейфа ионов неона в разряде PK-4
   [19] Morfill, Baturin, Fortov, 2013 — книга об опытах на МКС (русское издание — на фото)
   [20] Nefedov, Morfill, Fortov и др., 2003 — PKE-Nefedov: первый кристалл на МКС
   [21] Khrapak и др., 2003 — волны сжатия в облаке пыли в невесомости
   [22] Fortov, Ivlev, Khrapak, Khrapak, Morfill, 2005 — обзор (Physics Reports)
   [23] Thomas, Morfill, Fortov и др., 2008 — установка PK-3 Plus на МКС
   [24] Khrapak, Klumov и др., 2012 — плавление кристалла на МКС, решётки ГЦК и ГПУ
   [25] Ваулина, Храпак, 2000 — критерий плавления Γ* = 106
   [26] Hamaguchi, Farouki, Dubin, 1997 — линия плавления системы Юкавы (МД)
   [27] Клумов, 2010 — критерии плавления, q4 и q6 (УФН)
   [28] Steinhardt, Nelson, Ronchetti, 1983 — параметры ориентационного порядка
   [29] ten Wolde, Ruiz-Montero, Frenkel, 1996 — «кристаллические» связи
   [30] Hockney, Eastwood, 1988 — метод P³M (частица–частица + частица–сетка)
   [31] Grønbech-Jensen, Farago, 2013 — схема Ланжевена (трение и толчки газа)
   [32] Морфилл, 2024 — обзор исследований плазмы на МКС («Пилотируемые полёты в космос»)
   [33] Ваулина, Владимиров, Петров, Фортов, 2002 — критерии фазовых переходов
   [34] Ikezi, 1986 — предсказание плазменного кристалла
   [35] Thomas, Morfill и др., 1994 — первый плазменный кристалл в лаборатории
   [36] Rosenberg, Kalman, 1997 — пылевой звук при сильной связи
   [37] Khrapak, Thomas, 2015 — скорость звука в системе Юкавы
"""
from __future__ import annotations

import os
# numpy с многопоточной линейной алгеброй тратит время на запуск потоков для коротких
# операций; здесь один поток быстрее. Ставится до import numpy.
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import importlib.util
import math
import sys
import textwrap
import time

HERE = os.path.dirname(os.path.abspath(__file__))


def _libraries_ok():
    """Проверка, что установлены numpy, matplotlib и scipy; если нет — подсказка."""
    missing = [m for m in ("numpy", "matplotlib", "scipy") if importlib.util.find_spec(m) is None]
    if missing:
        print(f"Не установлены библиотеки: {', '.join(missing)}.\nУстановите командой:\n"
              f'    "{sys.executable}" -m pip install numpy matplotlib scipy')
        return False
    return True


if __name__ == "__main__" and not _libraries_ok():
    sys.exit(1)

import numpy as np                                   # noqa: E402
from scipy.special import wofz, ndtri                # noqa: E402


# =============================================================================
# 1. ФИЗИЧЕСКИЕ ПОСТОЯННЫЕ И ПАРАМЕТРЫ ПЛАЗМЫ
#    Постоянные — CODATA-2018. Формулы ω_p, λ_D, v_T, lnΛ, ν_ei — справочник [9].
# =============================================================================
E_CHARGE = 1.602176634e-19      # элементарный заряд e, Кл
M_E = 9.1093837015e-31          # масса электрона m, кг
EPS0 = 8.8541878128e-12         # электрическая постоянная ε₀, Ф/м
K_B = 1.380649e-23              # постоянная Больцмана k_B, Дж/К
C_LIGHT = 299792458.0           # скорость света c, м/с
AMU = 1.66053906660e-27         # атомная единица массы, кг
IONS = {"H+": 1.67262192369e-27}   # масса иона (протона), кг
ION_LABEL = {"none": "неподвижны", "H+": "H⁺"}


def plasma_frequency(n, m=M_E, q=E_CHARGE):
    """Плазменная частота ω_p = √(n q²/(ε₀ m)), рад/с [9]."""
    return np.sqrt(n * q * q / (EPS0 * m))


def thermal_velocity(T, m=M_E):
    """Тепловая скорость v_T = √(k_B T/m), м/с [9]."""
    return np.sqrt(K_B * T / m)


def debye_length(n, T):
    """Дебаевский радиус λ_D = √(ε₀ k_B T/(n e²)), м [9]."""
    return np.sqrt(EPS0 * K_B * T / (n * E_CHARGE ** 2))


def lorentz_gamma(v):
    """Лоренц-фактор γ = 1/√(1 − v²/c²)."""
    return 1.0 / np.sqrt(1.0 - (np.asarray(v, dtype=float) / C_LIGHT) ** 2)


def kinetic_energy(v, m=M_E):
    """Кинетическая энергия (γ − 1)mc², Дж; записана как m u²/(γ + 1), u = γv,
    чтобы не терять точность при v ≪ c."""
    g = lorentz_gamma(v)
    u = g * np.asarray(v, dtype=float)
    return m * u * u / (g + 1.0)


def coulomb_logarithm(n, T_e):
    """Кулоновский логарифм lnΛ = ln(12π n λ_D³) [9]."""
    return float(np.log(max(12.0 * np.pi * n * debye_length(n, T_e) ** 3, np.e)))


def collision_frequency_ei(n, T_e):
    """Частота электрон-ионных столкновений, с⁻¹ [9]:
    ν_ei = √2 n e⁴ lnΛ / (12 π^{3/2} ε₀² √m (k_B T_e)^{3/2})."""
    return (np.sqrt(2.0) * n * E_CHARGE ** 4 * coulomb_logarithm(n, T_e)
            / (12.0 * np.pi ** 1.5 * EPS0 ** 2 * np.sqrt(M_E) * (K_B * T_e) ** 1.5))


# =============================================================================
# 2. ПРОВЕРКА ДОПУЩЕНИЙ МОДЕЛИ
#    Функция applicability проверяет, выполнены ли допущения модели при выбранных
#    параметрах (формулы — справочник [9]). Результат печатается в консоль при запуске
#    и показывается в таблице окна.
# =============================================================================
ALPHA_RANGE = (1e-3, 0.1)       # n_b/n_p, где проверены формулы γ и E_sat


def applicability(n_p, T_e, vb, alpha, gamma, dx=None):
    """Проверка допущений модели. Возвращает строки (название, значение, статус, пояснение);
    статус: «✓» — выполнено, «!» — важно помнить, «×» — нарушено."""
    wp = float(plasma_frequency(n_p))
    lD = float(debye_length(n_p, T_e))
    lam = 2 * np.pi * vb / wp
    rows = []
    r = float(collision_frequency_ei(n_p, T_e)) / gamma
    rows.append(("ν_ei/γ", f"{r:.0e}", "✓" if r < 0.01 else "×",
                 "столкновений за время роста волны почти нет — модель без столкновений верна"))
    r = vb / float(thermal_velocity(T_e))
    rows.append(("v_b/v_Te", f"{r:.0f}", "✓" if r > 5 else "×",
                 "пучок намного быстрее тепловых электронов — волну не гасит затухание Ландау"))
    rows.append(("λ_D/λ", f"{lD / lam:.0e}", "✓" if lD < 0.1 * lam else "!",
                 "длина волны много больше дебаевского радиуса — волна коллективная"))
    lo, hi = ALPHA_RANGE
    rows.append(("n_b/n_p", f"{alpha:.3g}", "✓" if lo <= alpha <= hi else "×",
                 "слабый пучок — формулы для γ и E_sat проверены в этом диапазоне"))
    if dx is not None:
        r = dx / lD
        rows.append(("Δx/λ_D", f"{r:.1f}", "✓" if r < 2 else "!",
                     "шаг сетки больше дебаевского радиуса — возможен небольшой численный "
                     "нагрев плазмы в конце счёта (на γ и E_sat не влияет)"))
    return rows


def applicability_text(rows):
    out = ["ПРОВЕРКА ДОПУЩЕНИЙ МОДЕЛИ  (✓ выполнено, ! помнить, × нарушено)"]
    for name, val, st, com in rows:
        out.append(f"  {st} {name:9s} = {val:14s} {com}")
    return "\n".join(out)


# =============================================================================
#    СПИСОК ЛИТЕРАТУРЫ (ГОСТ Р 7.0.100-2018). Записи с DOI сверены с базой Crossref.
# =============================================================================
REFERENCES = [
    (1, None, "Ахиезер, А. И. О взаимодействии пучка заряженных частиц с электронной плазмой / "
              "А. И. Ахиезер, Я. Б. Файнберг. – Текст : непосредственный // Доклады Академии наук "
              "СССР. – 1949. – Т. 69. – С. 555.",
     "дисперсионное уравнение «пучок + плазма» (раздел 3)"),
    (2, "10.1103/PhysRev.75.1851",
     "Bohm, D. Theory of plasma oscillations. A. Origin of medium-like behavior / D. Bohm, "
     "E. P. Gross. – Текст : непосредственный // Physical Review. – 1949. – Vol. 75, no. 12. – "
     "P. 1851–1864. – DOI 10.1103/PhysRev.75.1851.",
     "ω² = ω_p² + 3k²v_T² — колебания тёплой плазмы (раздел 3)"),
    (3, "10.1063/1.1693587",
     "O'Neil, T. M. Nonlinear interaction of a small cold beam and a plasma / T. M. O'Neil, "
     "J. H. Winfrey, J. H. Malmberg. – Текст : непосредственный // The Physics of Fluids. – 1971. – "
     "Vol. 14, no. 6. – P. 1204–1212. – DOI 10.1063/1.1693587.",
     "инкремент слабого пучка, одноволновая модель, захват, насыщение (разделы 3, 5)"),
    (4, "10.1103/PhysRevLett.30.732",
     "Thode, L. E. Two-stream instability heating of plasmas by relativistic electron beams / "
     "L. E. Thode, R. N. Sudan. – Текст : непосредственный // Physical Review Letters. – 1973. – "
     "Vol. 30, no. 16. – P. 732–735. – DOI 10.1103/PhysRevLett.30.732.",
     "релятивистский пучок: продольная масса mγ³ (разделы 3, 4)"),
    (5, "10.1016/C2013-0-12176-9",
     "Fried, B. D. The plasma dispersion function : the Hilbert transform of the Gaussian / "
     "B. D. Fried, S. D. Conte. – New York : Academic Press, 1961. – Текст : непосредственный.",
     "функция Z(ζ) для расчёта с температурой (раздел 3)"),
    (6, "10.1088/0029-5515/1/2/003",
     "Vedenov, A. A. Nonlinear oscillations of rarified plasma / A. A. Vedenov, E. P. Velikhov, "
     "R. Z. Sagdeev. – Текст : непосредственный // Nuclear Fusion. – 1961. – Vol. 1, no. 2. – "
     "P. 82–100. – DOI 10.1088/0029-5515/1/2/003.",
     "квазилинейная теория: плато на f(v), баланс энергии (раздел 5)"),
    (7, "10.1201/9781315275048",
     "Birdsall, C. K. Plasma physics via computer simulation / C. K. Birdsall, A. B. Langdon. – "
     "Bristol : Institute of Physics Publishing, 1991. – Текст : непосредственный. Переиздание: "
     "Boca Raton : CRC Press, 2018. – URL: https://doi.org/10.1201/9781315275048 (дата обращения: "
     "23.11.2026). – Текст : электронный.",
     "метод PIC: сетка, взвешивание CIC, «чехарда», сглаживание, тихий старт; разделы 5-10…5-12 "
     "«Beam-plasma instability» (раздел 4)"),
    (8, None, "Александров, А. Ф. Основы электродинамики плазмы / А. Ф. Александров, "
              "Л. С. Богданкевич, А. А. Рухадзе. – 2-е изд., перераб. и доп. – Москва : Высшая "
              "школа, 1988. – Текст : непосредственный.",
     "вывод дисперсионного уравнения, сепаратриса (разделы 3, 5)"),
    (9, None, "Richardson, A. S. 2019 NRL plasma formulary / A. S. Richardson. – Washington, DC : "
              "Naval Research Laboratory, 2019. – URL: https://www.nrl.navy.mil/Portals/38/PDF%20Files/"
              "NRL_Formulary_2019.pdf (дата обращения: 23.11.2026). – Текст : электронный.",
     "ω_p, λ_D, v_T, lnΛ, ν_ei (разделы 1, 2)"),
    (10, "10.3367/UFNr.0174.200405b.0495",
     "Пылевая плазма / В. Е. Фортов, А. Г. Храпак, С. А. Храпак [и др.]. – Текст : электронный // "
     "Успехи физических наук. – 2004. – Т. 174, № 5. – С. 495–544. – URL: "
     "https://doi.org/10.3367/UFNr.0174.200405b.0495 (дата обращения: 06.12.2026).",
     "отклик электронов и ионов, пылевой звук, неустойчивость потока ионов (раздел 7)"),
    (11, "10.1063/1.873954",
     "Mechanism of dust-acoustic instability in a direct current glow discharge plasma / "
     "V. E. Fortov, A. G. Khrapak, S. A. Khrapak [et al.]. – Текст : электронный // Physics of "
     "Plasmas. – 2000. – Vol. 7, no. 5. – P. 1374–1380. – URL: https://doi.org/10.1063/1.873954 "
     "(дата обращения: 06.12.2026).",
     "механизм самовозбуждения пылевых волн потоком ионов, роль столкновений (раздел 7)"),
    (12, "10.1002/ctpp.70063",
     "Plasmakristall-4 experiment: 10 years of operation in orbit / M. Pustylnik, H. M. Thomas, "
     "M. Kretschmer, M. Thoma. – Текст : электронный // Contributions to Plasma Physics. – 2025. – "
     "Vol. 66, no. 7–8. – Art. e70063. – URL: https://doi.org/10.1002/ctpp.70063 (дата обращения: "
     "06.12.2026).",
     "установка PK-4 на МКС; поле ~2 В/см достаточно для пылевых волн (раздел 7)"),
    (13, "10.1063/1.5040417",
     "Dust density waves in a dc flowing complex plasma with discharge polarity reversal / "
     "S. Jaiswal, M. Y. Pustylnik, S. Zhdanov [et al.]. – Текст : электронный // Physics of "
     "Plasmas. – 2018. – Vol. 25, no. 8. – Art. 083705. – URL: https://doi.org/10.1063/1.5040417 "
     "(дата обращения: 06.12.2026).",
     "условия эксперимента PK-4 на МКС и измеренные k, v_ф, трение, оценка порога (раздел 7)"),
    (14, "10.1016/0032-0633(90)90147-I",
     "Rao, N. N. Dust-acoustic waves in dusty plasmas / N. N. Rao, P. K. Shukla, M. Y. Yu. – Текст : "
     "электронный // Planetary and Space Science. – 1990. – Vol. 38, no. 4. – P. 543–546. – URL: "
     "https://doi.org/10.1016/0032-0633(90)90147-I (дата обращения: 06.12.2026).",
     "пылевой звук, скорость C = ω_pd·λ_Di (раздел 7)"),
    (15, "10.1103/PhysRev.23.710",
     "Epstein, P. S. On the resistance experienced by spheres in their motion through gases / "
     "P. S. Epstein. – Текст : электронный // Physical Review. – 1924. – Vol. 23, no. 6. – "
     "P. 710–733. – URL: https://doi.org/10.1103/PhysRev.23.710 (дата обращения: 06.12.2026).",
     "трение пылинки о газ ν_dn (раздел 7)"),
    (16, "10.1103/PhysRev.94.511",
     "Bhatnagar, P. L. A model for collision processes in gases. I. Small amplitude processes in "
     "charged and neutral one-component systems / P. L. Bhatnagar, E. P. Gross, M. Krook. – Текст : "
     "электронный // Physical Review. – 1954. – Vol. 94, no. 3. – P. 511–525. – URL: "
     "https://doi.org/10.1103/PhysRev.94.511 (дата обращения: 06.12.2026).",
     "модель столкновений BGK: отклик ионов с учётом столкновений с атомами (раздел 7)"),
    (17, "10.1116/1.580157",
     "Rosenberg, M. Ion-dust streaming instability in processing plasmas / M. Rosenberg. – Текст : "
     "электронный // Journal of Vacuum Science & Technology A. – 1996. – Vol. 14, no. 2. – "
     "P. 631–633. – URL: https://doi.org/10.1116/1.580157 (дата обращения: 06.12.2026).",
     "неустойчивость потока ионов сквозь пыль с учётом столкновений (BGK) (раздел 7)"),
    (18, "10.1017/S0022377821001215",
     "Effect of ionization waves on dust chain formation in a DC discharge / L. S. Matthews, "
     "K. Vermillion, P. Hartmann [et al.]. – Текст : электронный // Journal of Plasma Physics. – "
     "2021. – Vol. 87, no. 6. – Art. 905870618. – URL: https://doi.org/10.1017/S0022377821001215 "
     "(дата обращения: 06.12.2026).",
     "скорость дрейфа ионов Ne⁺ в разряде PK-4: 190 м/с при 50 Па и 2.2 В/см (раздел 7)"),
    (19, "10.1142/p886",
     "Morfill, G. Plasma research at the limit : from the International Space Station to applications "
     "on Earth / G. Morfill, Yu. Baturin, V. Fortov. – London : Imperial College Press, 2013. – 312 p. – "
     "URL: https://doi.org/10.1142/p886 (дата обращения: 06.12.2026). – Текст : электронный. Русское "
     "издание этой книги (фото от преподавателя): Фортов, В. Е. Плазменный кристалл. Космические "
     "эксперименты / В. Е. Фортов, Ю. М. Батурин, Г. Е. Морфилл, О. Ф. Петров. – Текст : непосредственный.",
     "что видно в репортаже и книге: кристалл в невесомости, волны, плавление (раздел 8)"),
    (20, "10.1088/1367-2630/5/1/333",
     "PKE-Nefedov: plasma crystal experiments on the International Space Station / A. P. Nefedov, "
     "G. E. Morfill, V. E. Fortov [et al.]. – Текст : электронный // New Journal of Physics. – 2003. – "
     "Vol. 5. – Art. 33. – URL: https://doi.org/10.1088/1367-2630/5/1/333 (дата обращения: 06.12.2026).",
     "первый плазменный кристалл на МКС, объёмный — без силы тяжести (раздел 8)"),
    (21, "10.1063/1.1525283",
     "Compressional waves in complex (dusty) plasmas under microgravity conditions / S. A. Khrapak, "
     "D. Samsonov, G. Morfill [et al.]. – Текст : электронный // Physics of Plasmas. – 2003. – Vol. 10, "
     "no. 1. – P. 1–4. – URL: https://doi.org/10.1063/1.1525283 (дата обращения: 06.12.2026).",
     "волны, бегущие по облаку пыли на МКС при низком давлении (раздел 8)"),
    (22, "10.1016/j.physrep.2005.08.007",
     "Complex (dusty) plasmas: current status, open issues, perspectives / V. E. Fortov, A. V. Ivlev, "
     "S. A. Khrapak [et al.]. – Текст : электронный // Physics Reports. – 2005. – Vol. 421, no. 1–2. – "
     "P. 1–103. – URL: https://doi.org/10.1016/j.physrep.2005.08.007 (дата обращения: 06.12.2026).",
     "сила Юкавы, параметры κ и Γ, «войд», обзор опытов (раздел 8)"),
    (23, "10.1088/1367-2630/10/3/033036",
     "Complex plasma laboratory PK-3 Plus on the International Space Station / H. M. Thomas, "
     "G. E. Morfill, V. E. Fortov [et al.]. – Текст : электронный // New Journal of Physics. – 2008. – "
     "Vol. 10, no. 3. – Art. 033036. – URL: https://doi.org/10.1088/1367-2630/10/3/033036 "
     "(дата обращения: 06.12.2026).",
     "установка PK-3 Plus: лазерный нож и камеры, объёмные кристаллы (раздел 8)"),
    (24, "10.1103/PhysRevE.85.066407",
     "Fluid-solid phase transitions in three-dimensional complex plasmas under microgravity "
     "conditions / S. A. Khrapak, B. A. Klumov, P. Huber [et al.]. – Текст : электронный // Physical "
     "Review E. – 2012. – Vol. 85, no. 6. – Art. 066407. – URL: https://doi.org/10.1103/PhysRevE.85.066407 "
     "(дата обращения: 06.12.2026).",
     "плавление кристалла на МКС, решётки ГЦК и ГПУ, анализ по q4, q6 (раздел 8)"),
    (25, "10.1134/1.559102",
     "Vaulina, O. S. Scaling law for the fluid-solid phase transition in Yukawa systems (dusty "
     "plasmas) / O. S. Vaulina, S. A. Khrapak. – Текст : электронный // Journal of Experimental and "
     "Theoretical Physics. – 2000. – Vol. 90, no. 2. – P. 287–289. – URL: https://doi.org/10.1134/1.559102 "
     "(дата обращения: 06.12.2026).",
     "критерий плавления Γ* = Γ(1 + κ + κ²/2)e^(−κ) = 106 (раздел 8)"),
    (26, "10.1103/PhysRevE.56.4671",
     "Hamaguchi, S. Triple point of Yukawa systems / S. Hamaguchi, R. T. Farouki, D. H. E. Dubin. – "
     "Текст : электронный // Physical Review E. – 1997. – Vol. 56, no. 4. – P. 4671–4682. – URL: "
     "https://doi.org/10.1103/PhysRevE.56.4671 (дата обращения: 06.12.2026).",
     "линия плавления по расчётам МД: проверка критерия [25] (раздел 8, тест)"),
    (27, "10.3367/UFNe.0180.201010e.1095",
     "Klumov, B. A. On melting criteria for complex plasma / B. A. Klumov. – Текст : электронный // "
     "Physics-Uspekhi. – 2010. – Vol. 53, no. 10. – P. 1053–1065. – URL: "
     "https://doi.org/10.3367/UFNe.0180.201010e.1095 (дата обращения: 06.12.2026).",
     "q4, q6 идеальных ГЦК и ГПУ, определение структуры пылевого облака (раздел 8)"),
    (28, "10.1103/PhysRevB.28.784",
     "Steinhardt, P. J. Bond-orientational order in liquids and glasses / P. J. Steinhardt, "
     "D. R. Nelson, M. Ronchetti. – Текст : электронный // Physical Review B. – 1983. – Vol. 28, no. 2. – "
     "P. 784–805. – URL: https://doi.org/10.1103/PhysRevB.28.784 (дата обращения: 06.12.2026).",
     "параметры ориентационного порядка q_l (раздел 8)"),
    (29, "10.1063/1.471721",
     "ten Wolde, P. R. Numerical calculation of the rate of crystal nucleation in a Lennard-Jones "
     "system at moderate undercooling / P. R. ten Wolde, M. J. Ruiz-Montero, D. Frenkel. – Текст : "
     "электронный // The Journal of Chemical Physics. – 1996. – Vol. 104, no. 24. – P. 9932–9947. – "
     "URL: https://doi.org/10.1063/1.471721 (дата обращения: 06.12.2026).",
     "«кристаллические» связи: пылинка твёрдая, если ≥ 7 связей из 12 (раздел 8)"),
    (30, "10.1201/9781439822050",
     "Hockney, R. W. Computer simulation using particles / R. W. Hockney, J. W. Eastwood. – Bristol : "
     "Adam Hilger, 1988. – Текст : непосредственный. То же. – Boca Raton : CRC Press. – URL: "
     "https://doi.org/10.1201/9781439822050 (дата обращения: 06.12.2026). – Текст : электронный.",
     "метод P³M: силы вблизи — по парам, вдали — на сетке; список соседей (раздел 8)"),
    (31, "10.1080/00268976.2012.760055",
     "Grønbech-Jensen, N. A simple and effective Verlet-type algorithm for simulating Langevin "
     "dynamics / N. Grønbech-Jensen, O. Farago. – Текст : электронный // Molecular Physics. – 2013. – "
     "Vol. 111, no. 8. – P. 983–991. – URL: https://doi.org/10.1080/00268976.2012.760055 "
     "(дата обращения: 06.12.2026).",
     "«чехарда» с трением и толчками газа: правильная температура при любом шаге (раздел 8)"),
    (32, None,
     "Морфилл, Г. Исследования плазмы на МКС – новые фундаментальные открытия и выгоды для "
     "человечества / Г. Морфилл. – Текст : электронный // Пилотируемые полёты в космос. – 2024. – "
     "№ 3 (52). – С. 60–80. – URL: https://www.gctc.ru/media/files/Periodicheskie_izdaniya/"
     "ppk_2024_3_total_52/6_stat.a_morfill.pdf (дата обращения: 06.12.2026).",
     "обзор опытов на МКС по-русски: ГЦК — красные, ГПУ — зелёные; «эффект Батурина» (раздел 8)"),
    (33, "10.1103/PhysRevLett.88.245002",
     "Criteria of phase transitions in a complex plasma / O. S. Vaulina, S. V. Vladimirov, "
     "O. F. Petrov, V. E. Fortov. – Текст : электронный // Physical Review Letters. – 2002. – Vol. 88, "
     "no. 24. – Art. 245002. – URL: https://doi.org/10.1103/PhysRevLett.88.245002 "
     "(дата обращения: 06.12.2026).",
     "критерий плавления пылевой плазмы (Ваулина, …, Петров, Фортов) (раздел 8)"),
    (34, "10.1063/1.865653",
     "Ikezi, H. Coulomb solid of small particles in plasmas / H. Ikezi. – Текст : электронный // "
     "The Physics of Fluids. – 1986. – Vol. 29, no. 6. – P. 1764–1766. – URL: "
     "https://doi.org/10.1063/1.865653 (дата обращения: 06.12.2026).",
     "предсказание плазменного кристалла (раздел 8)"),
    (35, "10.1103/PhysRevLett.73.652",
     "Plasma crystal: Coulomb crystallization in a dusty plasma / H. Thomas, G. E. Morfill, "
     "V. Demmel [et al.]. – Текст : электронный // Physical Review Letters. – 1994. – Vol. 73, no. 5. – "
     "P. 652–655. – URL: https://doi.org/10.1103/PhysRevLett.73.652 (дата обращения: 06.12.2026).",
     "первый плазменный кристалл в лаборатории — плоский из-за силы тяжести (раздел 8)"),
    (36, "10.1103/PhysRevE.56.7166",
     "Rosenberg, M. Dust acoustic waves in strongly coupled dusty plasmas / M. Rosenberg, G. Kalman. – "
     "Текст : электронный // Physical Review E. – 1997. – Vol. 56, no. 6. – P. 7166–7173. – URL: "
     "https://doi.org/10.1103/PhysRevE.56.7166 (дата обращения: 06.12.2026).",
     "сильная связь пылинок уменьшает скорость пылевого звука (раздел 8)"),
    (37, "10.1103/PhysRevE.91.033110",
     "Khrapak, S. A. Fluid approach to evaluate sound velocity in Yukawa systems and complex plasmas / "
     "S. A. Khrapak, H. M. Thomas. – Текст : электронный // Physical Review E. – 2015. – Vol. 91, "
     "no. 3. – Art. 033110. – URL: https://doi.org/10.1103/PhysRevE.91.033110 (дата обращения: 06.12.2026).",
     "скорость звука в системе Юкавы ниже, чем у «газа пыли» (раздел 8)"),
]


# -----------------------------------------------------------------------------
#    Вывод чисел с приставками СИ: 0.0107 м → «10.7 мм», 8.98·10⁸ Гц → «898 МГц»
# -----------------------------------------------------------------------------
PREFIX = {-15: "ф", -12: "п", -9: "н", -6: "мк", -3: "м", 0: "", 3: "к", 6: "М", 9: "Г"}
SIMPLE = {"м", "с", "В/м", "Гц", "Дж/м³", "Дж", "К"}
_SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")


def sci(x, digits=3):
    """Число в виде «1.23·10⁷» (или обычном, если порядок от 10⁻² до 10⁴)."""
    if x == 0 or not math.isfinite(x):
        return "0" if x == 0 else str(x)
    e = int(math.floor(math.log10(abs(x))))
    if -2 <= e < 4:
        return f"{x:.{max(digits - 1 - e, 0)}f}"
    s = f"{x / 10.0 ** e:.{digits - 1}f}"
    if s.startswith("10"):
        e += 1
        s = f"{x / 10.0 ** e:.{digits - 1}f}"
    return f"{s}·10{str(e).translate(_SUP)}"


def fmt(x, unit, digits=3):
    """Число с единицей: «898 МГц», «10.7 мм», «1.00·10⁷ м/с»."""
    if x == 0 or not math.isfinite(x):
        return f"0 {unit}" if x == 0 else f"— {unit}"
    if unit in SIMPLE:
        e = int(math.floor(math.log10(abs(x)) / 3.0)) * 3
        if e in PREFIX:
            m = x / 10.0 ** e
            s = f"{m:.{max(digits - 1 - int(math.floor(math.log10(abs(m)))), 0)}f}"
            return f"{s} {PREFIX[e]}{unit}"
    return f"{sci(x, digits)} {unit}"


class Scale:
    """Масштаб оси графика: значения хранятся в СИ, подписи — с приставкой (мм, нс, кВ/м)."""

    def __init__(self, typical, unit):
        e = int(math.floor(math.log10(abs(typical)) / 3.0)) * 3 if typical else 0
        if unit in SIMPLE and e in PREFIX:
            self.label = PREFIX[e] + unit
        else:
            e = int(math.floor(math.log10(abs(typical)))) if typical else 0
            self.label = unit if e == 0 else f"10{str(e).translate(_SUP)} {unit}"
        self.factor = 10.0 ** (-e)

    def __call__(self, x):
        return np.asarray(x) * self.factor

    def formatter(self):
        from matplotlib.ticker import FuncFormatter
        f = self.factor
        return FuncFormatter(lambda v, pos: f"{round(v * f, 10) + 0.0:g}")


# =============================================================================
# 3. ЛИНЕЙНАЯ ТЕОРИЯ: ДИСПЕРСИОННОЕ УРАВНЕНИЕ И ИНКРЕМЕНТ γ(k)
#
#    Уравнение из задания (пучок в плазме, холодные потоки) [1, 8]:
#        1 − ω_p²/ω² − ω_b²/(ω − k v_b)² = 0,   ω_b² = n_b e²/(ε₀ m γ_b³).
#    Множитель γ_b³ — «продольная масса» быстрого электрона [4]; при v_b ≪ c он равен 1.
#    Тепловой разброс скоростей: (ω − ku)² → (ω − ku)² − 3k²v_T²  (Бом и Гросс [2]).
#    Умножив на знаменатели, получаем многочлен 4-й степени по ω; его корни находятся
#    как собственные числа сопровождающей матрицы (как в numpy.roots). Корень
#    ω = ω_r + iγ с γ > 0 — растущая волна E ∝ e^{γt}·cos(kx − ω_r t).
#    Точная теория с температурой — через функцию дисперсии плазмы Z(ζ) [5].
#
#    «Поток» s = (ω_s², u_s, v_Ts): квадрат плазменной частоты потока (с γ_s³), его
#    скорость и тепловой разброс скоростей.
# =============================================================================
def beam_plasma_species(n_p, alpha, vb, T_e=0.0, dvb=0.0, m_i=None, T_i=0.0):
    """Плазма (покоится) + пучок (n_b = α·n_p, скорость v_b, разброс Δv_b) + ионы."""
    wp2 = n_p * E_CHARGE ** 2 / (EPS0 * M_E)
    gb = float(lorentz_gamma(vb))
    sp = [(wp2, 0.0, float(thermal_velocity(T_e)) if T_e > 0 else 0.0),
          (alpha * wp2 / gb ** 3, float(vb), float(dvb))]
    if m_i:
        sp.append(((1.0 + alpha) * n_p * E_CHARGE ** 2 / (EPS0 * m_i), 0.0,
                   float(thermal_velocity(T_i, m_i)) if T_i > 0 else 0.0))
    return sp


def two_stream_species(n_p, vb, dv=0.0, m_i=None, T_i=0.0):
    """Два одинаковых встречных потока ±v_b/2 с концентрацией n_p каждый.
    Максимальный инкремент γ = ω_p1/2, где ω_p1 — плазменная частота ОДНОГО пучка
    (по полной плотности 2n_p это ω_p,полн/(2√2))."""
    u = 0.5 * vb
    wp2 = n_p * E_CHARGE ** 2 / (EPS0 * M_E) / float(lorentz_gamma(u)) ** 3
    sp = [(wp2, -u, float(dv)), (wp2, +u, float(dv))]
    if m_i:
        sp.append((2.0 * n_p * E_CHARGE ** 2 / (EPS0 * m_i), 0.0,
                   float(thermal_velocity(T_i, m_i)) if T_i > 0 else 0.0))
    return sp


def cold(species):
    """Те же потоки без теплового разброса (уравнение из задания)."""
    return [(w, u, 0.0) for (w, u, _) in species]


def _normalized(species):
    """Частоты ~10¹⁰ рад/с в 4-й степени дают числа ~10⁴⁰, поэтому внутри корни
    ищутся для отношений ω/ω₀ и k v₀/ω₀; на вход и выход идут величины в СИ."""
    w0 = float(np.sqrt(max(w for (w, _, _) in species)))
    v0 = max(abs(u) for (_, u, _) in species) or max(vt for (_, _, vt) in species) or 1.0
    return [(w / w0 ** 2, u / v0, vt / v0) for (w, u, vt) in species], w0, float(v0)


def _pmul(a, b):
    """Произведение многочленов (коэффициенты по возрастанию степеней) сразу для массива k."""
    out = np.zeros((a.shape[0], a.shape[1] + b.shape[1] - 1), dtype=complex)
    for i in range(a.shape[1]):
        out[:, i:i + b.shape[1]] += a[:, i:i + 1] * b
    return out


def _fluid_roots_norm(k, species):
    k = np.atleast_1d(np.asarray(k, dtype=float))
    nk = k.size
    merged = {}                       # потоки с одинаковыми u и v_T складываются
    for (w, u, vt) in species:
        merged[(u, vt)] = merged.get((u, vt), 0.0) + w
    species = [(w, u, vt) for (u, vt), w in merged.items()]
    Q = []
    for (wp2, u, vt) in species:      # Q_s(ω) = (ω − k u_s)² − 3k²v_Ts²
        q = np.zeros((nk, 3), dtype=complex)
        q[:, 0] = k ** 2 * (u ** 2 - 3.0 * vt ** 2)
        q[:, 1] = -2.0 * k * u
        q[:, 2] = 1.0
        Q.append(q)

    def prod(polys):
        p = np.ones((nk, 1), dtype=complex)
        for q in polys:
            p = _pmul(p, q)
        return p

    P = prod(Q)                       # Π Q_s − Σ ω_s² Π_{r≠s} Q_r = 0
    for s, (wp2, _, _) in enumerate(species):
        rest = prod([Q[r] for r in range(len(species)) if r != s])
        P[:, :rest.shape[1]] -= wp2 * rest
    n = P.shape[1] - 1                # корни = собственные числа сопровождающей матрицы
    C = np.zeros((nk, n, n), dtype=complex)
    C[:, 0, :] = -P[:, n - 1::-1] / P[:, n:n + 1]
    if n > 1:
        C[:, np.arange(1, n), np.arange(0, n - 1)] = 1.0
    return np.linalg.eigvals(C)


def fluid_roots(k, species):
    """Все корни ω(k), рад/с, массив (len(k), 2N)."""
    sp, w0, v0 = _normalized(species)
    return _fluid_roots_norm(np.atleast_1d(np.asarray(k, dtype=float)) * v0 / w0, sp) * w0


def fluid_growth(k, species):
    """Растущий корень: (ω_r(k), γ(k)), рад/с."""
    r = fluid_roots(k, species)
    w = r[np.arange(r.shape[0]), np.argmax(r.imag, axis=1)]
    return w.real, np.maximum(w.imag, 0.0)


def most_unstable(species, n=4000, kappa_max=3.0):
    """Самая неустойчивая волна: (k_max [рад/м], γ_max [с⁻¹], ω_r [рад/с]).
    Грубая сетка по k, затем уточнение золотым сечением."""
    sp, w0, v0 = _normalized(species)

    def growth(kk):
        r = _fluid_roots_norm(np.atleast_1d(kk), sp)
        return r[np.arange(r.shape[0]), np.argmax(r.imag, axis=1)]

    ks = np.linspace(1e-3, kappa_max, n)
    i = int(np.argmax(np.maximum(growth(ks).imag, 0.0)))
    a, b = ks[max(i - 1, 0)], ks[min(i + 1, n - 1)]
    f = lambda kk: growth(kk)[0].imag
    gr = (np.sqrt(5) - 1) / 2
    c, d = b - gr * (b - a), a + gr * (b - a)
    for _ in range(60):
        if f(c) > f(d):
            b = d
        else:
            a = c
        c, d = b - gr * (b - a), a + gr * (b - a)
    k0 = 0.5 * (a + b)
    w = growth(k0)[0]
    return k0 * w0 / v0, max(w.imag, 0.0) * w0, w.real * w0


def gamma_hint(alpha, wp):
    """Оценка из подсказки к заданию: γ ≈ (√3/2)·(n_b/n_p)^(1/3)·ω_p. Точное решение
    для слабого пучка даёт дополнительный множитель 2^(−1/3) (см. gamma_weak_beam)."""
    return np.sqrt(3) / 2 * np.cbrt(alpha) * wp


def gamma_weak_beam(alpha, wp, gamma_b=1.0):
    """Формула для слабого пучка [3]: γ ≈ (√3/2)·(n_b/2n_p)^(1/3)·ω_p/γ_b.
    Вывод: при k v_b = ω_p положим ω = ω_p + δ; тогда 2δ³ = (n_b/n_p)ω_p³/γ_b³.
    Верна при n_b ≪ n_p: при n_b/n_p = 0.1 она уже ошибается на 18 % (пучок не слабый)."""
    return np.sqrt(3) / 2 * np.cbrt(alpha / 2.0) * wp / gamma_b


def _resp(z):
    """R(ζ) = 1 + ζZ(ζ) и dR/dζ; Z(ζ) = i√π·w(ζ) — функция дисперсии плазмы [5]
    (w — функция Фаддеевой, scipy.special.wofz). При |ζ| > 30 — асимптотический ряд."""
    z = np.asarray(z, dtype=complex)
    R = np.empty_like(z)
    dR = np.empty_like(z)
    big = np.abs(z) > 30.0
    if np.any(~big):
        zz = z[~big]
        Z = 1j * np.sqrt(np.pi) * wofz(zz)
        R[~big] = 1.0 + zz * Z
        dR[~big] = Z - 2.0 * zz * R[~big]
    if np.any(big):
        zz = z[big]
        i2 = 1.0 / (zz * zz)
        R[big] = -0.5 * i2 - 0.75 * i2 ** 2 - 1.875 * i2 ** 3
        dR[big] = (i2 + 3.0 * i2 ** 2 + 11.25 * i2 ** 3) / zz
    return R, dR


def _kinetic_D_norm(w, k, species):
    """ε(ω,k) = 1 + Σ ω_s²/(k²v_Ts²)·[1 + ζ_s Z(ζ_s)],  ζ = (ω − ku)/(√2 k v_T) [5], и dε/dω."""
    D = np.ones_like(w, dtype=complex)
    dD = np.zeros_like(w, dtype=complex)
    for (wp2, u, vt) in species:
        if vt <= 0:
            x = w - k * u
            D -= wp2 / x ** 2
            dD += 2 * wp2 / x ** 3
        else:
            s = np.sqrt(2.0) * k * vt
            R, dR = _resp((w - k * u) / s)
            D += wp2 / (k * vt) ** 2 * R
            dD += wp2 / (k * vt) ** 2 * dR / s
    return D, dD


def _kinetic_growth_norm(k, species, n_cont=12, iters=40):
    """Корень ε = 0 методом Ньютона: старт от холодного корня, температура
    увеличивается от 0 до заданной за 12 шагов (чтобы не перескочить на другую ветвь)."""
    k = np.atleast_1d(np.asarray(k, dtype=float))
    r = _fluid_roots_norm(k, cold(species))
    w = r[np.arange(k.size), np.argmax(r.imag, axis=1)].astype(complex) + 1e-3j
    for j in range(1, n_cont + 1):
        sp = [(wp2, u, vt * j / n_cont) for (wp2, u, vt) in species]
        for _ in range(iters):
            D, dD = _kinetic_D_norm(w, k, sp)
            step = D / dD
            step = np.where(np.isfinite(step), step, 0)
            big = np.abs(step) > 0.2
            step[big] *= 0.2 / np.abs(step[big])
            w = w - step
            if np.all(np.abs(step) < 1e-12):
                break
    return w


def kinetic_growth_curve(k, species, iters=60):
    """γ(k) с реальными температурами вдоль массива k: в максимуме — продолжением
    по температуре, дальше вправо и влево — Ньютоном от соседней точки. → (ω_r, γ), рад/с."""
    sp, w0, v0 = _normalized(species)
    k = np.asarray(k, dtype=float) * v0 / w0
    r = _fluid_roots_norm(k, cold(sp))
    i0 = int(np.argmax(r.imag.max(axis=1)))
    w = np.empty(k.size, dtype=complex)
    w[i0] = _kinetic_growth_norm(k[i0:i0 + 1], sp)[0]

    def newton(kk, z):
        for _ in range(iters):
            D, dD = _kinetic_D_norm(np.array([z]), kk, sp)
            st = D[0] / dD[0]
            if not np.isfinite(st):
                break
            if abs(st) > 0.05:
                st *= 0.05 / abs(st)
            z -= st
            if abs(st) < 1e-12:
                break
        return z

    for i in range(i0 + 1, k.size):
        w[i] = newton(k[i], w[i - 1])
    for i in range(i0 - 1, -1, -1):
        w[i] = newton(k[i], w[i + 1])
    w = w * w0
    return w.real, w.imag


# =============================================================================
# 4. МЕТОД ЧАСТИЦ В ЯЧЕЙКАХ (PIC) — весь алгоритм по книге Бёрдсолла и Ленгдона [7];
#    именно задача о пучковой неустойчивости разобрана там в разделах 5-10…5-12
#
#    Электроны плазмы (сорт 0), электроны пучка (сорт 1) и, если включены, ионы (сорт 2)
#    в периодическом «ящике» длины L. Без подвижных ионов они заменяются однородным фоном.
#        dx/dt = v,   dp/dt = qE(x),  p = γ m v  (релятивистски [4]),   ∂E/∂x = ρ/ε₀.
#    Один шаг Δt:
#      1) взвешивание CIC: частица между узлами i и i+1 отдаёт узлу i долю (1 − f),
#         узлу i+1 — долю f (f = x/Δx − i)  →  концентрации в узлах сетки [7];
#      2) поле из теоремы Гаусса через быстрое преобразование Фурье: E_k = ρ_k/(i k ε₀),
#         со сглаживающим фильтром F(k) = cos⁴(kΔx/2) (двойное (1,2,1)/4) [7];
#      3) поле в точке частицы — теми же весами (1 − f, f) [7];
#      4) «чехарда» (leapfrog): импульсы в полуцелые моменты, координаты в целые [7]:
#            u^{n+½} = u^{n−½} + (q/m)·E·Δt,  v = u/√(1 + u²/c²),  x^{n+1} = x^n + v·Δt.
#    Начало: «тихий старт» — частицы на равномерной решётке, скорости — точные квантили
#    нормального распределения [7]; пучок слегка промодулирован (затравка 10⁻⁴).
# =============================================================================
class PICParams:
    """Параметры счёта (все в СИ)."""

    def __init__(self, scenario="beam", n_p=1.0e16, T_e=3.0e4, alpha=0.01, vb=1.0e7, dvb=0.0,
                 ion="none", T_i=3.0e3, n_waves=8, ng=1024, npart=65536, dt_wp=0.1,
                 seed_amp=1e-4, seed_other=0.1, rng_seed=1, n_filter=2, diag_every=5):
        self.scenario = scenario    # "beam" — пучок в плазме, "two_stream" — встречные пучки
        self.n_p = n_p              # концентрация электронов плазмы, м⁻³
        self.T_e = T_e              # температура электронов плазмы, К
        self.alpha = alpha          # n_b/n_p
        self.vb = vb                # скорость пучка, м/с (встречные: относительная скорость)
        self.dvb = dvb              # разброс скоростей пучка, м/с
        self.ion = ion              # "none" — неподвижный фон; "H+" — подвижные ионы (протоны)
        self.T_i = T_i              # температура ионов, К
        self.n_waves = n_waves      # сколько длин самой неустойчивой волны в ящике
        self.ng = ng                # число узлов сетки
        self.npart = npart          # макрочастиц каждого сорта
        self.dt_wp = dt_wp          # шаг по времени в долях 1/ω_p
        self.seed_amp = seed_amp    # затравка δn_b/n_b главной волны
        self.seed_other = seed_other  # затравка остальных волн (доля от главной)
        self.rng_seed = rng_seed    # зерно генератора случайных фаз
        self.n_filter = n_filter    # сколько раз сглаживать плотность заряда (2 раза → cos⁴)
        self.diag_every = diag_every  # энергия и импульс частиц считаются раз в 5 шагов

    def copy(self, **kw):
        p = PICParams(**self.__dict__)
        p.__dict__.update(kw)
        return p


def _quiet_gaussian(n):
    """«Тихий старт» [7]: n чисел с точным нормальным распределением — квантили
    (j + ½)/n, переставленные в бит-реверсном порядке (последовательность ван дер Корпута),
    чтобы скорости не коррелировали с равномерно расставленными координатами."""
    bits = int(np.ceil(np.log2(n)))
    jj = np.arange(n)
    r = np.zeros(n, dtype=np.int64)
    for _ in range(bits):
        r = (r << 1) | (jj & 1)
        jj >>= 1
    return ndtri((r + 0.5) / (1 << bits))


class PIC:
    def __init__(self, p: PICParams):
        self.p = p
        if not 0 < abs(p.vb) < C_LIGHT:
            raise ValueError("скорость пучка должна быть меньше скорости света")
        two = p.scenario == "two_stream"
        self.m_i = IONS.get(p.ion)
        self.wpe = float(plasma_frequency(p.n_p))
        self.dt = p.dt_wp / self.wpe                       # шаг по времени, с
        self.vte = float(thermal_velocity(p.T_e))
        self.lambda_D = self.vte / self.wpe
        # --- сорта частиц: заряд, масса, концентрация, скорость потока, разброс скоростей
        if two:
            u = 0.5 * p.vb
            sp = [dict(q=-E_CHARGE, m=M_E, n=p.n_p, u0=-u, vt=p.dvb),
                  dict(q=-E_CHARGE, m=M_E, n=p.n_p, u0=+u, vt=p.dvb)]
            self.theory_species = two_stream_species(p.n_p, p.vb, p.dvb, self.m_i, p.T_i)
        else:
            sp = [dict(q=-E_CHARGE, m=M_E, n=p.n_p, u0=0.0, vt=self.vte),
                  dict(q=-E_CHARGE, m=M_E, n=p.alpha * p.n_p, u0=p.vb, vt=p.dvb)]
            self.theory_species = beam_plasma_species(p.n_p, p.alpha, p.vb, p.T_e, p.dvb,
                                                      self.m_i, p.T_i)
        n_e_tot = sum(s["n"] for s in sp)
        if self.m_i:
            sp.append(dict(q=+E_CHARGE, m=self.m_i, n=n_e_tot, u0=0.0,
                           vt=float(thermal_velocity(p.T_i, self.m_i))))
        self.ns = len(sp)
        self.dens = np.array([s["n"] for s in sp])
        self.q = np.array([s["q"] for s in sp])
        self.m = np.array([s["m"] for s in sp])
        self.rho_bg = 0.0 if self.m_i else E_CHARGE * n_e_tot    # неподвижный фон ионов
        # --- ящик: ровно n_waves длин самой неустойчивой волны (по уравнению из задания)
        self.k_max, self.gamma_max, _ = most_unstable(cold(self.theory_species))
        self.L = 2 * np.pi * p.n_waves / self.k_max
        self.dx = self.L / p.ng
        self.k_modes = 2 * np.pi * np.arange(p.ng // 2 + 1) / self.L
        k_safe = self.k_modes.copy()
        k_safe[0] = 1.0
        self._inv_ik = 1.0 / (1j * k_safe * EPS0)
        self._inv_ik[0] = 0.0
        self._filt = np.cos(0.5 * self.k_modes * self.dx) ** (2 * p.n_filter)
        self._filt_diag = np.cos(0.5 * self.k_modes * self.dx) ** 16   # только для вывода ионов
        # --- теория для каждой волны ящика (с температурой — функция Z [5])
        self.m_store = min(6 * p.n_waves, p.ng // 2)
        km = self.k_modes[1:self.m_store + 1]
        if any(vt > 0 for (_, _, vt) in self.theory_species):
            wr, gk = kinetic_growth_curve(km, self.theory_species)
            self.omega_modes_th, self.gamma_modes_th = wr, np.maximum(gk, 0.0)
        else:
            self.omega_modes_th, self.gamma_modes_th = fluid_growth(km, cold(self.theory_species))
        self.m_main = int(np.argmax(self.gamma_modes_th)) + 1        # главная волна ящика
        self.gamma_ref = float(self.gamma_modes_th[self.m_main - 1])
        self.omega_ref = float(self.omega_modes_th[self.m_main - 1])
        self.v_phase = self.omega_ref / self.k_modes[self.m_main]
        # --- частицы: тихий старт и затравка
        N = self.N = p.npart
        self.w = self.dens * self.L / N                   # «вес» макрочастицы, м⁻²
        rng = np.random.default_rng(p.rng_seed)
        x0 = (np.arange(N) + 0.5) * self.L / N
        g = _quiet_gaussian(N)
        xs, vs = [], []
        for s, d in enumerate(sp):
            x = x0.copy()
            v = d["u0"] + d["vt"] * g if d["vt"] > 0 else np.full(N, d["u0"], dtype=float)
            np.clip(v, -0.9995 * C_LIGHT, 0.9995 * C_LIGHT, out=v)
            if s == 1:          # смещение ξ = Σ(ε/k)cos(kx + φ) даёт δn_b/n_b = Σ ε sin(kx + φ)
                for m in range(1, self.m_store + 1):
                    eps = p.seed_amp * (1.0 if m == self.m_main else p.seed_other)
                    phi = rng.uniform(0, 2 * np.pi)
                    x += eps / self.k_modes[m] * np.cos(self.k_modes[m] * x0 + phi)
                x %= self.L
            xs.append(x)
            vs.append(v)
        self.x = np.concatenate(xs)                       # координаты, м
        self.v = np.concatenate(vs)                       # скорости, м/с
        self.u = self.v * lorentz_gamma(self.v)           # u = γv = p/m, м/с
        self.sl = tuple(slice(s * N, (s + 1) * N) for s in range(self.ns))
        self._qmdt = np.concatenate([np.full(N, d["q"] / d["m"] * self.dt) for d in sp])
        self._gam = np.empty_like(self.u)
        self._tmp = np.empty_like(self.u)
        self._kfac = self.w * self.m / self.L
        self.t = 0.0
        self.step_count = 0
        self._deposit_and_solve()
        self.u -= self._gather() * (0.5 * self._qmdt)     # импульсы на полшага назад
        self._update_velocity()
        self.K0_beam = float(self.dens[1] * np.mean(kinetic_energy(vs[1])))   # Дж/м³
        cap = 4096
        self.h_n = 0
        self.h_t, self.h_WE, self.h_dni = np.zeros(cap), np.zeros(cap), np.zeros(cap)
        self.h_K, self.h_P = np.zeros((cap, self.ns)), np.zeros((cap, self.ns))
        self.h_Ek = np.zeros((cap, self.m_store), dtype=complex)

    # ---------------------------------------------------------------- шаг
    def _deposit_and_solve(self):
        """Шаги 1–2: концентрации методом CIC и поле через БПФ [7]."""
        ng = self.p.ng
        xi = self.x * (1.0 / self.dx)
        i = xi.astype(np.int64)
        np.minimum(i, ng - 1, out=i)
        f = xi - i
        self._i, self._f = i, f
        self.dens_grid = []
        rho = np.full(ng, self.rho_bg)
        for s, sl in enumerate(self.sl):
            c = np.bincount(i[sl], weights=1.0 - f[sl], minlength=ng + 1)
            c += np.bincount(i[sl] + 1, weights=f[sl], minlength=ng + 1)
            c[0] += c[ng]                                 # периодичность
            n_s = c[:ng] * (self.w[s] / self.dx)
            self.dens_grid.append(n_s)
            rho += self.q[s] * n_s
        self.rho = rho
        self.Ek = np.fft.rfft(rho) * self._inv_ik * self._filt
        self.E = np.fft.irfft(self.Ek, ng)                # поле в узлах, В/м
        self._Eext = np.append(self.E, self.E[0])
        self._dE = np.diff(self._Eext)

    def _gather(self):
        """Шаг 3: поле в точке частицы E = E_i(1 − f) + E_{i+1}f [7]."""
        return np.take(self._Eext, self._i) + self._f * np.take(self._dE, self._i)

    def _update_velocity(self):
        np.multiply(self.u, self.u, out=self._tmp)
        self._tmp *= 1.0 / C_LIGHT ** 2
        self._tmp += 1.0
        np.sqrt(self._tmp, out=self._gam)
        np.divide(self.u, self._gam, out=self.v)

    def _moments(self):
        """Плотности кинетической энергии (Дж/м³) и импульса каждого сорта."""
        np.multiply(self.u, self.u, out=self._tmp)
        self._tmp /= (self._gam + 1.0)
        K = np.array([self._tmp[sl].sum() for sl in self.sl]) * self._kfac
        P = np.array([self.u[sl].sum() for sl in self.sl]) * self._kfac
        return K, P

    def step(self, n=1):
        """n шагов «чехарды» [7]. Энергию и импульс частиц (для проверки законов сохранения)
        считаем раз в diag_every шагов — это экономит время; в остальные шаги в истории NaN.
        Импульсы известны в полуцелые моменты, поэтому энергия в момент t^n — среднее
        до и после толчка."""
        dt, L = self.dt, self.L
        for _ in range(n):
            self._record()
            diag = self.step_count % self.p.diag_every == 0
            if diag:
                K_old, P_old = self._moments()            # в момент t^{n−½}
            Ep = self._gather()
            Ep *= self._qmdt
            self.u += Ep                                  # импульс
            self._update_velocity()
            j = self.h_n
            if diag:
                K_new, P_new = self._moments()            # в момент t^{n+½}
                self.h_K[j] = 0.5 * (K_old + K_new)
                self.h_P[j] = 0.5 * (P_old + P_new)
            else:
                self.h_K[j] = np.nan
                self.h_P[j] = np.nan
            self.h_n += 1
            np.multiply(self.v, dt, out=self._tmp)
            self.x += self._tmp                           # координата
            np.subtract(self.x, L, out=self.x, where=self.x >= L)
            np.add(self.x, L, out=self.x, where=self.x < 0)
            self.t += dt
            self.step_count += 1
            self._deposit_and_solve()

    def _record(self):
        if self.h_n >= self.h_t.size:                     # история растёт по мере счёта
            for name in ("h_t", "h_WE", "h_K", "h_P", "h_Ek", "h_dni"):
                a = getattr(self, name)
                b = np.zeros((2 * a.shape[0],) + a.shape[1:], dtype=a.dtype)
                b[:a.shape[0]] = a
                setattr(self, name, b)
        j = self.h_n
        self.h_t[j] = self.t
        self.h_WE[j] = 0.5 * EPS0 * np.dot(self.E, self.E) / self.p.ng     # ε₀⟨E²⟩/2
        self.h_Ek[j] = self.Ek[1:self.m_store + 1] / self.p.ng
        if self.m_i:
            d = self.ion_perturbation()
            self.h_dni[j] = np.sqrt(np.mean(d * d))

    @property
    def hist(self):
        """История счёта. Строки, где посчитаны энергия и импульс частиц, — маска diag."""
        n = self.h_n
        return dict(t=self.h_t[:n], WE=self.h_WE[:n], K=self.h_K[:n], P=self.h_P[:n],
                    Ek=self.h_Ek[:n], dni=self.h_dni[:n], diag=np.isfinite(self.h_K[:n, 0]))

    def last_diag(self):
        """Номер последней строки истории, где посчитана энергия частиц."""
        d = np.nonzero(np.isfinite(self.h_K[:self.h_n, 0]))[0]
        return int(d[-1]) if d.size else 0

    def ion_perturbation(self):
        """δn_i/n_i в узлах (сглажено от шума макрочастиц); без подвижных ионов — нули."""
        if not self.m_i:
            return np.zeros(self.p.ng)
        nk = np.fft.rfft(self.dens_grid[-1] / self.dens[-1] - 1.0)
        return np.fft.irfft(nk * self._filt_diag, self.p.ng)

    def main_amplitude(self):
        """Амплитуда главной волны E₀ = 2|E_k|/N_g, В/м."""
        return 2.0 * abs(self.Ek[self.m_main]) / self.p.ng

    def velocity_hist(self, s, edges):
        """Функция распределения сорта s по скоростям f(v), с/м⁴ (∫f dv = n_s)."""
        h, _ = np.histogram(self.v[self.sl[s]], bins=edges)
        return h * (self.dens[s] / (self.N * (edges[1] - edges[0])))


# =============================================================================
# 5. ОБРАБОТКА СЧЁТА: ИНКРЕМЕНТ, НАСЫЩЕНИЕ, СЕПАРАТРИСА, ПЛАТО
#
#    Насыщение захватом [3]: рост волны прекращается, когда электроны пучка успевают
#    сделать примерно пол-оборота в её потенциальной яме, т.е. баунс-частота
#    ω_B = √(e k E₀/m) становится порядка инкремента γ. Отсюда E_sat = C·γ²m/(e k):
#    поле насыщения растёт как квадрат инкремента [3]. Число C = 3.12 (ω_B/γ = 1.77)
#    считает функция single_wave_saturation() — численное решение одноволновой модели
#    из [3]; расчёт частиц даёт ω_B/γ = 1.76…1.86 (эксперимент E2).
#    Квазилинейная теория [6]: пучок расплывается в «плато» f(v) = const на [v₁, v₂];
#    отданная энергия делится поровну между полем и колебаниями электронов плазмы.
#    Оговорка: теория [6] выведена для широкого спектра волн (тёплый пучок,
#    Δv_b/v_b ≳ (n_b/n_p)^(1/3)); для холодного пучка она формально неприменима,
#    поэтому сравнение с ней — качественное.
#    Переход в турбулентный режим: при насыщении почти вся энергия поля сидит в одной
#    (главной) волне — это одна когерентная волна с вихрями захваченных электронов.
#    Потом вихри сливаются, энергия расходится по многим волнам, спектр становится
#    широким — это и есть турбулентный режим. Мера перехода — доля энергии поля в главной
#    волне: при насыщении она 90–99 %, к концу счёта — десятки процентов и меньше (E4).
# =============================================================================
def single_wave_saturation(alpha=0.01, n=4096, a0=1e-7, dtau_g=0.02):
    """Одноволновая модель холодного пучка (O'Neil, Winfrey, Malmberg [3]).
    Одна волна с медленной комплексной амплитудой a и n электронов пучка с фазами ψ_j
    относительно волны; время τ = ω_p t, a = e k E/(m ω_p²), α = n_b/n_p:
        ψ_j'' = −Re(a·e^{iψ_j}),     a' = α·⟨e^{−iψ}⟩     (' — производная по τ).
    Первое — движение электрона в поле волны, второе — волна растёт, когда пучок
    сгруппирован (⟨e^{−iψ}⟩ ≠ 0). Линейный инкремент модели γ/ω_p = (√3/2)(α/2)^{1/3}.
    Решаем методом Рунге–Кутты 4-го порядка до первого максимума |a| (насыщение).
    Так как (ω_B/ω_p)² = |a|, то C = (ω_B/γ)² = |a|_max/(γ/ω_p)². Возвращает (C, ω_B/γ, γ·τ_sat).
    Число C не зависит ни от α, ни от затравки a0 — это и делает его универсальным."""
    g = np.sqrt(3) / 2 * np.cbrt(alpha / 2)
    psi = 2 * np.pi * (np.arange(n) + 0.5) / n          # электроны равномерно по фазе
    dpsi = np.zeros(n)                                  # пучок точно в резонансе: k v_b = ω_p
    a = complex(a0)                                     # слабая затравочная волна
    h = dtau_g / g                                      # шаг по τ

    def f(psi, dpsi, a):
        return dpsi, -np.real(a * np.exp(1j * psi)), alpha * np.mean(np.exp(-1j * psi))

    a_max, t_max, step = 0.0, 0.0, 0
    while True:
        k1 = f(psi, dpsi, a)
        k2 = f(psi + h / 2 * k1[0], dpsi + h / 2 * k1[1], a + h / 2 * k1[2])
        k3 = f(psi + h / 2 * k2[0], dpsi + h / 2 * k2[1], a + h / 2 * k2[2])
        k4 = f(psi + h * k3[0], dpsi + h * k3[1], a + h * k3[2])
        psi = psi + h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
        dpsi = dpsi + h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
        a = a + h / 6 * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2])
        step += 1
        if abs(a) > a_max:
            a_max, t_max = abs(a), step * h
        elif abs(a) < 0.85 * a_max and a_max > 1e-3 * g * g:   # прошли первый максимум
            break
    return a_max / g ** 2, np.sqrt(a_max) / g, t_max * g


C_TRAP = 3.1235     # = single_wave_saturation()[0]; записано числом, чтобы не считать при каждом запуске


def bounce_frequency(E0, k, gamma_ph=1.0):
    """Баунс-частота электрона в яме волны ω_B = √(e k E₀/(m γ_ф³)), рад/с [3, 4]."""
    return np.sqrt(E_CHARGE * k * np.abs(E0) / (M_E * gamma_ph ** 3))


def trapping_amplitude(gamma, k, gamma_ph=1.0):
    """Поле насыщения по теории захвата E_sat = C·γ²·mγ_ф³/(e k), В/м [3]."""
    return C_TRAP * gamma ** 2 * M_E * gamma_ph ** 3 / (E_CHARGE * k)


def separatrix(x, E0, k, phase, v_ph):
    """Сепаратриса — граница потенциальной ямы волны E = E₀cos(kx + φ) на плоскости
    (x, v) [3, 8]. При v ≪ c: (v − v_ф)² = (2eE₀/(mk))·(1 − sin(kx + φ)); здесь —
    точная релятивистская формула. Возвращает (v_верх(x), v_низ(x)), м/с."""
    c = C_LIGHT
    bph = v_ph / c
    gph = 1.0 / np.sqrt(1.0 - bph * bph)
    mc2 = M_E * c * c
    dU = (E_CHARGE * abs(E0) / k) * (1.0 - np.sin(k * np.asarray(x) + phase))
    R = mc2 / gph + dU
    root = np.sqrt(np.maximum(dU * (2.0 * mc2 / gph + dU), 0.0))
    out = []
    for sgn in (+1.0, -1.0):
        u = gph ** 2 * (R * bph + sgn * root) / (M_E * c)
        out.append(u / np.sqrt(1.0 + (u / c) ** 2))
    return out[0], out[1]


def plateau_energy(n_b, u1, u2):
    """Плотность энергии пучка с плоским распределением на [u₁, u₂] [6], Дж/м³;
    при v ≪ c: n_b m (v₁² + v₁v₂ + v₂²)/6."""
    c = C_LIGHT
    if abs(u2 - u1) < 1e-9 * (abs(u1) + abs(u2) + 1.0):
        return n_b * M_E * u1 * u1 / (np.sqrt(1 + (u1 / c) ** 2) + 1.0)
    if max(abs(u1), abs(u2)) < 0.02 * c:
        corr = 1.0 - 0.15 * (u1 ** 4 + u1 ** 3 * u2 + u1 ** 2 * u2 ** 2 + u1 * u2 ** 3 + u2 ** 4) \
            / (c * c * (u1 * u1 + u1 * u2 + u2 * u2))
        return n_b * M_E * (u1 * u1 + u1 * u2 + u2 * u2) / 6.0 * corr
    F = lambda u: 0.5 * (u * np.sqrt(1.0 + (u / c) ** 2) + c * np.arcsinh(u / c))
    return n_b * M_E * c * c * ((F(u2) - F(u1)) / (u2 - u1) - 1.0)


def plateau_edges(u, level=0.5, bins=200):
    """Края плато: где f(v) падает до половины высоты плато."""
    lo, hi = np.percentile(u, [0.5, 99.5])
    pad = 0.05 * max(hi - lo, 1e-6 * (abs(hi) + abs(lo) + 1.0))
    h, e = np.histogram(u, bins=bins, range=(lo - pad, hi + pad))
    c = 0.5 * (e[1:] + e[:-1])
    nz = np.nonzero(h > 0)[0]
    core = h[nz[0]:nz[-1] + 1]
    top = np.median(core[core > np.percentile(core, 30)])
    above = np.nonzero(h >= level * top)[0]
    return c[above[0]], c[above[-1]]


def ql_prediction(sim):
    """Квазилинейный прогноз энергии поля [6]: W_E = (K_b0 − K_плато)/2, Дж/м³."""
    u1, u2 = plateau_edges(sim.u[sim.sl[1]])
    K_pl = plateau_energy(sim.dens[1], u1, u2)
    to_v = lambda u: u / np.sqrt(1.0 + (u / C_LIGHT) ** 2)
    return dict(v1=float(to_v(u1)), v2=float(to_v(u2)), WE_ql=float(0.5 * (sim.K0_beam - K_pl)))


def fit_exp(t, a):
    """Метод наименьших квадратов для прямой ln a(t): наклон (инкремент, с⁻¹) и R²."""
    y = np.log(a)
    T = max(t[-1] - t[0], 1e-300)
    A = np.vstack([(t - t[0]) / T, np.ones_like(t)]).T
    coef, res, *_ = np.linalg.lstsq(A, y, rcond=None)
    ss = ((y - y.mean()) ** 2).sum()
    return coef[0] / T, 1 - (res[0] / ss if res.size and ss > 0 else 0.0)


def trap_level(sim):
    return trapping_amplitude(sim.gamma_ref, sim.k_modes[sim.m_main], float(lorentz_gamma(sim.v_phase)))


def measure_modes(sim, min_frac=0.5):
    """Инкремент γ и частота ω каждой волны ящика по истории E_k(t) на линейной стадии
    [4/γ, момент, когда главная волна достигла 5 % уровня насыщения]."""
    h = sim.hist
    t = h["t"]
    A = 2 * np.abs(h["Ek"][:, sim.m_main - 1])
    over = np.nonzero(A > 0.05 * trap_level(sim))[0]
    t2 = t[over[0]] if over.size else t[-1]
    sel = (t >= 4.0 / sim.gamma_ref) & (t <= t2)
    out = []
    if sel.sum() < 20:
        return out
    ts = t[sel]
    T = ts[-1] - ts[0]
    for m in range(1, sim.m_store + 1):
        gth = sim.gamma_modes_th[m - 1]
        if gth < min_frac * sim.gamma_ref:
            continue
        ek = h["Ek"][sel, m - 1]
        g, r2 = fit_exp(ts, np.abs(ek))
        w = -np.polyfit((ts - ts[0]) / T, np.unwrap(np.angle(ek)), 1)[0] / T
        out.append(dict(m=m, k=sim.k_modes[m], g_th=gth, g=g, w_th=sim.omega_modes_th[m - 1], w=w))
    return out


def first_maximum(A, A_min):
    """Первый максимум амплитуды: первый момент, когда она упала ниже 85 % достигнутого
    максимума (после превышения A_min), и максимум до него."""
    if A.size < 3:
        return None
    cm = np.maximum.accumulate(A)
    drop = np.nonzero((A < 0.85 * cm) & (cm > A_min))[0]
    return int(np.argmax(A[:drop[0]])) if drop.size else None


class StageTracker:
    """Стадии процесса определяются по самому счёту:
    0 затравка (t < 4/γ); 1 линейный рост; 2 захват (амплитуда > 0.3 уровня насыщения);
    3 перемешивание (пройден первый максимум); 4 каверны (только с подвижными ионами:
    среднеквадратичное δn_i/n_i > 2 %)."""

    def __init__(self, sim):
        self.sim = sim
        self.stage = 0
        self.gamma_meas = None
        self.gamma_frozen = False
        self.sat = None
        self.A_trap = trap_level(sim)
        self.n_stages = 5 if sim.m_i else 4

    def update(self):
        s = self.sim
        n = s.h_n
        if n < 5:
            return self.stage
        t = s.h_t[:n]
        A = 2 * np.abs(s.h_Ek[:n, s.m_main - 1])
        t1 = 4.0 / s.gamma_ref
        if not self.gamma_frozen and t[-1] > t1 + 1.5 / s.gamma_ref:   # измерение γ
            sel = t >= t1
            self.gamma_meas = fit_exp(t[sel], A[sel])[0]
            if A[-1] > 0.05 * self.A_trap:
                self.gamma_frozen = True
        if self.stage == 0 and t[-1] >= t1:
            self.stage = 1
        if self.stage == 1 and A[-1] > 0.3 * self.A_trap:
            self.stage = 2
        if self.stage == 2:
            i = first_maximum(A, 0.3 * self.A_trap)
            if i is not None:
                self.sat = dict(t=t[i], A=A[i], WE=s.h_WE[i])
                self.stage = 3
        if self.stage == 3 and s.m_i and s.h_dni[n - 1] > 0.02:
            self.stage = 4
        return self.stage


def run_to_saturation(p: PICParams, factor=2.0):
    """Счёт до насыщения и дальше до max(2t_sat, t_sat + 2 периода баунс-колебаний);
    возвращает (sim, tracker, результаты в СИ).
    Важно: время до насыщения t_sat задаётся не только физикой, но и искусственной
    затравкой δn_b/n_b = 10⁻⁴: t_sat ≈ ln(E_sat/E₀)/γ (E₀ — начальная амплитуда волны;
    равенство приближённое — сказывается начальный переходный процесс).
    Поэтому для сравнения расчётов полезно число e-фолдингов γ·t_sat, а не сами секунды."""
    sim = PIC(p)
    tr = StageTracker(sim)
    t_max = 30.0 / sim.gamma_ref + 100.0 / sim.wpe
    t_end = None
    t0 = time.perf_counter()
    while True:
        sim.step(10)
        tr.update()
        if t_end is None and tr.sat is not None:
            ts = tr.sat["t"]
            t_end = max(ts + 2 * 2 * np.pi / (np.sqrt(C_TRAP) * sim.gamma_ref), factor * ts)
        if (t_end is not None and sim.t >= t_end) or sim.t >= t_max:
            break
    k = sim.k_modes[sim.m_main]
    gph = float(lorentz_gamma(sim.v_phase))
    h = sim.hist
    dm = h["diag"]                                       # строки, где посчитана энергия частиц
    tot = h["WE"][dm] + h["K"][dm].sum(1)
    E0 = 2 * abs(h["Ek"][0, sim.m_main - 1])             # начальная амплитуда главной волны, В/м
    r = dict(n_p=p.n_p, T_e=p.T_e, alpha=p.alpha, vb=p.vb, dvb=p.dvb, wpe=sim.wpe, L=sim.L, E0=E0,
             k_main=k, gamma_th=sim.gamma_ref, gamma_cold=sim.gamma_max,
             gamma_meas=tr.gamma_meas if tr.gamma_meas is not None else np.nan,
             E_trap=tr.A_trap, K_b0=sim.K0_beam, t_end=sim.t, wall=time.perf_counter() - t0,
             energy_err=float(np.abs(tot - tot[0]).max() / sim.K0_beam))
    if tr.sat is not None:
        r.update(t_sat=tr.sat["t"], E_sat=tr.sat["A"], WE_sat_frac=tr.sat["WE"] / sim.K0_beam,
                 wB_over_g=float(bounce_frequency(tr.sat["A"], k, gph)) / sim.gamma_ref,
                 g_tsat=sim.gamma_ref * tr.sat["t"],          # число e-фолдингов до насыщения
                 ln_ratio=float(np.log(tr.sat["A"] / E0)))   # его оценка ln(E_sat/E₀)
    else:
        r.update(t_sat=np.nan, E_sat=np.nan, WE_sat_frac=np.nan, wB_over_g=np.nan,
                 g_tsat=np.nan, ln_ratio=np.nan)
    nav = max(1, int(50 / p.dt_wp))
    r["WE_end_frac"] = float(h["WE"][-nav:].mean()) / sim.K0_beam
    W_main = EPS0 * np.abs(2 * h["Ek"][:, sim.m_main - 1]) ** 2 / 4      # энергия главной волны, Дж/м³
    r["main_end"] = float(W_main[-nav:].mean() / h["WE"][-nav:].mean())  # её доля в энергии поля в конце
    r["main_sat"] = (float(EPS0 * tr.sat["A"] ** 2 / 4 / tr.sat["WE"])    # и в момент насыщения
                     if tr.sat is not None else np.nan)
    if p.scenario == "beam":
        q = ql_prediction(sim)
        r.update(v1=q["v1"], v2=q["v2"], WE_ql_frac=q["WE_ql"] / sim.K0_beam)
    return sim, tr, r


# =============================================================================
# 6. ОКНО ПРОГРАММЫ
#    Семь графиков (номера 1–7 в заголовках), таблица чисел, пояснение и управление.
#    Щелчок по графику — пояснение: что отложено по осям и что на нём видно.
#    Чтобы окно не тормозило, используется стандартный приём matplotlib «blitting»:
#    неподвижный фон (оси, подписи, кнопки) рисуется один раз и запоминается, а в каждом
#    кадре поверх него перерисовываются только меняющиеся линии и картинки. Таблица чисел
#    и пояснение меняются медленно — их перерисовываем раз в 5 кадров.
# =============================================================================
COLORS = dict(bg="#1a1a19", panel="#232322", text="#f0efec", text2="#bdbcb3", grid="#3a3a37",
              plasma="#4b93e8", beam="#f07a3a", field="#22b07d", main="#9a8ff0", ion="#e87ba4")

PANEL_TEXT = {
    "phase": ("1. ФАЗОВЫЙ ПОРТРЕТ",
              "По горизонтали — координата x частицы вдоль пучка, по вертикали — её скорость v. "
              "Каждая точка — одна макрочастица (в расчёте их 2×65 536). Синие — электроны плазмы "
              "(в среднем покоятся, v ≈ 0), оранжевые — электроны пучка (стартуют со скоростью v_b). "
              "Белая линия — сепаратриса: граница потенциальной ямы волны. «Вихри» — это электроны "
              "пучка, захваченные волной: они крутятся внутри ямы, то обгоняя волну, то отставая "
              "от неё. Один вихрь — на одну длину волны."),
    "fv": ("2. СКОРОСТИ ПУЧКА f(v)",
           "По вертикали — скорость v (та же ось, что у портрета 1), по горизонтали — доля "
           "электронов пучка с такой скоростью, f(v) (логарифмическая шкала). Пунктир — в начале "
           "(все электроны при v_b). Потом пучок тормозится и расплывается в «плато» — ровный "
           "участок f ≈ const. Фиолетовый отрезок — плато по квазилинейной теории [6]."),
    "E": ("3. ПОЛЕ E(x) И СГУСТКИ ПУЧКА",
          "По горизонтали — координата x, по вертикали — величины, нормированные на свой "
          "максимум (сам максимум поля в В/м — в подписи). Зелёная — электрическое поле E(x), "
          "оранжевая — отклонение концентрации пучка δn_b от среднего: видно, что пучок "
          "собирается в сгустки. Розовая (если ионы подвижны) — концентрация ионов: её ямы под "
          "всплесками поля — каверны."),
    "energy": ("4. ПЛОТНОСТЬ ЭНЕРГИИ",
               "По горизонтали — время t, по вертикали — плотность энергии, Дж/м³ "
               "(логарифмическая шкала). Зелёная — энергия электрического поля; фиолетовая — "
               "главной волны; оранжевая — сколько энергии потерял пучок; синяя — сколько получили "
               "электроны плазмы. Пунктир — теория линейного роста: прямая с наклоном 2γ. Точки — "
               "уровень насыщения по теории захвата [3]. Энергия сохраняется: потеря пучка = "
               "энергия поля + нагрев плазмы. Когда после насыщения фиолетовая уходит вниз от "
               "зелёной, энергия поля расходится по многим волнам — переход в турбулентный режим."),
    "spectrogram": ("5. СПЕКТРОГРАММА",
                    "По горизонтали — время t, по вертикали — волновое число k = 2π/λ "
                    "(короткие волны выше). Яркость — энергия волны с этим k. Сначала светится "
                    "одна полоса — растёт самая неустойчивая волна; после насыщения энергия "
                    "расползается по соседним k и кратным 2k, 3k — переход к турбулентности."),
    "gk": ("6. ИНКРЕМЕНТ γ(k)",
           "По горизонтали — волновое число k, по вертикали — инкремент γ (во сколько раз "
           "в секунду растёт волна: E ∝ e^{γt}). Пунктир — решение дисперсионного уравнения "
           "из задания [1]; сплошная — то же с учётом температуры [5]. Кружки — волны, которые "
           "укладываются в расчётную область. Зелёные точки — γ, измеренные в расчёте частиц. "
           "Максимум при k ≈ ω_p/v_b: волна бежит почти со скоростью пучка (черенковский резонанс)."),
    "spectrum": ("7. СПЕКТР ВОЛН СЕЙЧАС",
                 "По горизонтали — волновое число k, по вертикали — квадрат амплитуды каждой "
                 "волны A², (В/м)² (логарифмическая шкала). Фиолетовая — главная волна. "
                 "В начале спектр повторяет форму γ(k); после насыщения появляются волны 2k, 3k "
                 "и спектр уширяется."),
}

STAGE_TEXT = [
    ("СТАДИЯ 1. ЗАТРАВКА",
     "Пучок слегка промодулирован: δn_b/n_b = 10⁻⁴. Это возмущение возбуждает все 4 решения "
     "дисперсионного уравнения; растёт одно — с инкрементом γ = {g}. Примерно через "
     "4/γ = {t1} остальные становятся незаметны."),
    ("СТАДИЯ 2. ЛИНЕЙНЫЙ РОСТ",
     "Волна растёт как e^{{γt}}. Электроны пучка чуть быстрее волны (v_b = {vb}, волна "
     "{vph}). Они догоняют её, тормозятся в её поле и собираются в сгустки, а сгустки отдают "
     "энергию волне — она растёт ещё быстрее. Измерено γ = {gm}, теория {g}. Лит.: [1, 3]."),
    ("СТАДИЯ 3. ЗАХВАТ",
     "Яма волны стала глубокой: электроны пучка больше не обгоняют волну, а крутятся в её "
     "ямах (вихри на графике 1) с частотой ω_B = √(ekE₀/m) = {wB}. Когда они сделают "
     "пол-оборота (ω_B ≈ 1.8γ), рост прекратится. Лит.: [3]."),
    ("СТАДИЯ 4. НАСЫЩЕНИЕ",
     "Насыщение: E_sat = {Es} при t = {ts} (теория захвата {Et}). Захваченные электроны "
     "продолжают вращаться, амплитуда колеблется. Потом вихри сливаются, энергия поля "
     "расходится из главной волны по многим волнам (график 5; в таблице падает доля поля "
     "в главной волне), пучок расплывается в плато (график 2). Это переход в турбулентный "
     "режим (эксперимент E4). Лит.: [3, 6]."),
    ("СТАДИЯ 5. КАВЕРНЫ",
     "Ионы пришли в движение. Сильное поле выталкивает плазму: в концентрации ионов "
     "появляются ямы (до {dnmin}), в них запирается поле — это каверны. После их "
     "появления энергия поля заметно падает и переходит к частицам плазмы (эксперимент E6)."),
]
HELP = ("ЩЁЛКНИТЕ ПО ГРАФИКУ", "Здесь появится объяснение: что отложено по осям и что видно. "
        "Клавиши: пробел — пуск/пауза, → — шаг, r — заново.")


class ListSlider:
    """Ползунок, выбирающий значение из списка «круглых» чисел."""

    def __init__(self, fig, rect, label, values, init, fmt_func):
        from matplotlib.widgets import Slider
        self.values, self.fmt = list(values), fmt_func
        ax = fig.add_axes(rect, facecolor=COLORS["panel"])
        self.s = Slider(ax, label, 0, len(values) - 1, valinit=self.index(init), valstep=1,
                        color=COLORS["main"], track_color=COLORS["grid"])
        self.s.label.set_color(COLORS["text"])
        self.s.valtext.set_color(COLORS["text"])
        self.s.label.set_fontsize(8)
        self.s.valtext.set_fontsize(8)
        self.s.label.set_x(-0.07)          # подпись чуть левее, чтобы её не закрывала ручка
        self.s.vline.set_visible(False)
        self.s.on_changed(lambda v: self.s.valtext.set_text(self.fmt(self.val)))
        self.s.valtext.set_text(self.fmt(self.val))

    def index(self, value):
        return int(np.argmin(np.abs(np.log(np.asarray(self.values)) - np.log(value))))

    @property
    def val(self):
        return float(self.values[int(round(self.s.val))])

N_PS = [1e14, 3e14, 1e15, 3e15, 1e16, 3e16, 1e17, 3e17, 1e18]          # значения ползунков окна
T_ES = [3e3, 1e4, 2e4, 3e4, 5e4, 1e5]
ALPHAS = [0.001, 0.002, 0.003, 0.005, 0.007, 0.01, 0.015, 0.02, 0.03, 0.05, 0.07, 0.1]
VELOCITIES = [3e6, 5e6, 1e7, 1.5e7, 2e7, 3e7, 5e7, 1e8, 1.5e8, 2e8, 2.4e8, 2.7e8]


class _Window:
    """Общее для двух окон (пучок и пыль): оформление, быстрая перерисовка, кнопки,
    клавиши, сохранение снимка и окно «Литература»."""

    @staticmethod
    def _style():
        import matplotlib as mpl
        C = COLORS
        rc = mpl.rcParams
        rc.update({"figure.facecolor": C["bg"], "axes.facecolor": C["panel"], "savefig.facecolor": C["bg"],
                   "axes.edgecolor": C["grid"], "axes.labelcolor": C["text2"], "axes.titlecolor": C["text"],
                   "axes.titlesize": 9.3, "axes.titleweight": "bold", "axes.labelsize": 8.3,
                   "axes.grid": True, "grid.color": C["grid"], "grid.linewidth": 0.6,
                   "xtick.color": C["text2"], "ytick.color": C["text2"], "xtick.labelsize": 7.5,
                   "ytick.labelsize": 7.5, "legend.facecolor": C["panel"], "legend.edgecolor": C["grid"],
                   "legend.labelcolor": C["text"], "text.color": C["text"]})

    # ------------------------------------------------------------------ отрисовка
    def _on_draw(self, event):
        """После полной перерисовки запоминаем фон и рисуем поверх него меняющиеся элементы."""
        self.bg_static = self.fig.canvas.copy_from_bbox(self.fig.bbox)
        self.redraw(texts=True, blit=False)

    def redraw(self, texts=True, blit=True):
        """Кадр: восстановить запомненный фон и нарисовать только меняющиеся элементы.
        texts=True — заново нарисовать и тексты панели (фон с текстами тоже запоминается)."""
        c = self.fig.canvas
        if self.bg_static is None:
            c.draw_idle()
            return
        if texts or self.bg_text is None:
            c.restore_region(self.bg_static)
            for a in self.slow:
                self.fig.draw_artist(a)
            self.bg_text = c.copy_from_bbox(self.fig.bbox)
        c.restore_region(self.bg_text)
        for a in self.fast:
            self.fig.draw_artist(a)
        if blit:
            c.blit(self.fig.bbox)

    def _buttons(self, spec):
        """Кнопки: spec = ((x, y, ширина, высота, надпись, функция), ...)."""
        from matplotlib.widgets import Button
        self.buttons = []
        for x, y, w, h, label, cb in spec:
            b = Button(self.fig.add_axes([x, y, w, h]), label, color=COLORS["panel"], hovercolor=COLORS["grid"])
            b.label.set_color(COLORS["text"])
            b.label.set_fontsize(8.5)
            b.on_clicked(lambda e, cb=cb: cb())
            self.buttons.append(b)

    def _connect(self):
        """События мыши и клавиатуры; меняющиеся элементы помечаются «animated»:
        в обычной перерисовке их нет, они рисуются поверх запомненного фона."""
        fig = self.fig
        fig.canvas.mpl_connect("button_press_event", self._on_click)
        fig.canvas.mpl_connect("button_release_event", lambda e: self._dirty and self.reset())
        fig.canvas.mpl_connect("key_press_event", self._on_key)
        fig.canvas.mpl_connect("draw_event", self._on_draw)
        self.slow = [self.t_num, self.t_exh, self.t_exp]          # тексты панели внизу справа
        self.animated = self.fast + self.slow
        for a in self.animated:
            a.set_animated(True)
        self.bg_static = self.bg_text = None

    def _start_timer(self):
        self.timer = self.fig.canvas.new_timer(interval=20)
        self.timer.add_callback(self.tick)
        self.timer.start()

    # ------------------------------------------------------------------ действия
    def _toggle(self):
        self.running = not self.running
        self.status = ""
        self.update_artists()
        self.redraw()

    def _single_step(self):
        self.running = False
        self.sim.step(int(self.s_speed.val))
        self.tr.update()
        self.update_artists()
        self.redraw()

    def _on_click(self, event):
        key = self.panels.get(event.inaxes)
        if key is not None:
            self.explain = key
            self.update_artists()
            self.redraw()

    def _on_key(self, event):
        if event.key == " ":
            self._toggle()
        elif event.key == "right":
            self._single_step()
        elif event.key == "r":
            self.reset()

    def save_png(self):
        name = os.path.join(HERE, time.strftime("снимок_%Y%m%d_%H%M%S.png"))
        self.snapshot(name)
        self.status = f"сохранено: {os.path.basename(name)}"

    def snapshot(self, path, dpi=120):
        """Сохранить окно целиком в PNG (вместе с меняющимися элементами)."""
        for a in self.animated:
            a.set_animated(False)
        self.fig.savefig(path, dpi=dpi)
        for a in self.animated:
            a.set_animated(True)
        self.fig.canvas.draw_idle()

    def open_crystal(self):
        """Окно «Плазменный кристалл» (раздел 8); счёт в этом окне ставится на паузу.
        Из окна пылевой плазмы передаются её E, p, Z_d и n_d."""
        self.running = False
        self.status = "открыто окно «Плазменный кристалл»"
        p = self.params
        kw = dict(E=p.E, p=p.p, Z_d=p.Z_d, n_d=p.n_d) if isinstance(p, DustParams) else {}
        self.crystal_window = CrystalWindow(CrystalParams(**kw))
        try:
            self.crystal_window.fig.show()
        except Exception:
            pass
        return self.crystal_window

    def open_literature(self):
        """Окно «Литература»: номер, описание по ГОСТ и где источник используется в программе.
        Щелчок по записи с DOI открывает статью в браузере."""
        import webbrowser
        fig = self.plt.figure(figsize=(14.4, 8.1))
        try:
            fig.canvas.manager.set_window_title("Литература")
        except Exception:
            pass
        fig.text(0.02, 0.975, "Список литературы (ГОСТ Р 7.0.100-2018). Щелчок по записи с DOI "
                 "открывает статью.", fontsize=11, weight="bold", va="top")
        x0s, top, refs = (0.012, 0.343, 0.674), 0.94, {}      # три колонки
        fs, dy, wrap = 6.1, 0.0128, 92                          # шрифт, высота строки, ширина
        col, y = 0, top
        for num, doi, text, where in REFERENCES:
            body = textwrap.wrap(f"[{num}] {text}" + (f" – DOI {doi}" if doi and doi not in text else ""), wrap)
            note = textwrap.wrap("→ в программе: " + where, wrap - 3)
            h = dy * (len(body) + len(note)) + 0.006
            if y - h < 0.01 and col < 2:                          # не помещается — следующая колонка
                col, y = col + 1, top
            x = x0s[col]
            t = fig.text(x, y, "\n".join(body), fontsize=fs, va="top", picker=True)
            refs[t] = doi
            y -= dy * len(body)
            fig.text(x + 0.01, y, "\n".join(note), fontsize=fs, color=COLORS["text2"], va="top")
            y -= dy * len(note) + 0.006
        fig.canvas.mpl_connect("pick_event", lambda ev: refs.get(ev.artist) and
                               webbrowser.open("https://doi.org/" + refs[ev.artist]))
        self.literature_fig = fig
        try:
            fig.show()
        except Exception:
            pass
        return fig


class MainWindow(_Window):
    def __init__(self, params=None):
        import matplotlib.pyplot as plt
        from matplotlib.widgets import RadioButtons, CheckButtons
        self.plt = plt
        self._style()
        self.params = params or PICParams()
        self.running, self.autopause, self.show_sep = True, False, True
        self.explain, self.status, self._dirty = None, "", False
        self.fig = fig = plt.figure(figsize=(14.4, 8.1))
        try:
            fig.canvas.manager.set_window_title("Пучково-плазменная неустойчивость (И11)")
        except Exception:
            pass
        C = COLORS
        fig.text(0.012, 0.975, "Пучково-плазменная неустойчивость (вариант И11) · все величины в СИ",
                 fontsize=13, weight="bold", color=C["text"], va="center")
        self.t_sub = fig.text(0.012, 0.948, "", fontsize=7.8, color=C["text2"], va="center")
        self.t_status = fig.text(0.99, 0.975, "", fontsize=8, color=C["text2"], va="center", ha="right")
        # --- графики
        self.ax_ph = fig.add_axes([0.05, 0.495, 0.42, 0.405])
        self.ax_fv = fig.add_axes([0.475, 0.495, 0.065, 0.405], sharey=self.ax_ph)
        self.ax_E = fig.add_axes([0.05, 0.335, 0.42, 0.095], sharex=self.ax_ph)
        self.ax_W = fig.add_axes([0.60, 0.725, 0.175, 0.175])
        self.ax_sg = fig.add_axes([0.60, 0.46, 0.175, 0.165])
        self.ax_gk = fig.add_axes([0.815, 0.725, 0.175, 0.175])
        self.ax_sp = fig.add_axes([0.815, 0.46, 0.175, 0.165])
        self.panels = {self.ax_ph: "phase", self.ax_fv: "fv", self.ax_E: "E", self.ax_W: "energy",
                       self.ax_sg: "spectrogram", self.ax_gk: "gk", self.ax_sp: "spectrum"}
        for ax, t in ((self.ax_ph, "1. Фазовый портрет"), (self.ax_fv, "2. f(v)"),
                      (self.ax_E, "3. Поле E(x) и сгустки пучка"), (self.ax_W, "4. Плотность энергии"),
                      (self.ax_sg, "5. Спектрограмма"), (self.ax_gk, "6. Инкремент γ(k)"),
                      (self.ax_sp, "7. Спектр волн сейчас")):
            ax.set_title(t, loc="left")
        self.ax_ph.tick_params(labelbottom=False)
        self.ax_fv.tick_params(labelleft=False)
        self.ax_fv.set_xscale("log")
        self.ax_fv.set_xlabel("f пучка, с/м")
        self.ax_E.set_ylabel("норм.")
        self.ax_E.set_ylim(-1.15, 1.15)
        self.ax_W.set_yscale("log")
        self.ax_W.set_ylabel("Дж/м³")
        self.ax_sp.set_yscale("log")
        self.ax_sp.set_ylabel("A², (В/м)²")
        self.im_ph = self.ax_ph.imshow(np.zeros((2, 2, 3)), origin="lower", aspect="auto",
                                       interpolation="nearest")
        self.ln_sep, = self.ax_ph.plot([], [], color="white", lw=1.0)
        for x, txt, col in ((0.47, "— сепаратриса", "white"), (0.385, "■ электроны пучка", C["beam"]),
                            (0.29, "■ электроны плазмы", C["plasma"])):   # подписи цветов над графиком
            fig.text(x, 0.905, txt, color=col, fontsize=8, ha="right", va="bottom", weight="bold")
        self.ln_fv0, = self.ax_fv.plot([], [], "--", color=C["text2"], lw=1)
        self.ln_fv, = self.ax_fv.plot([], [], color=C["beam"], lw=1.5)
        self.ln_plat, = self.ax_fv.plot([], [], color=C["main"], lw=2.5)
        self.ln_E, = self.ax_E.plot([], [], color=C["field"], lw=1.3, label="E(x)")
        self.ln_nb, = self.ax_E.plot([], [], color=C["beam"], lw=1.0, label="δn_b(x)")
        self.ln_ni, = self.ax_E.plot([], [], color=C["ion"], lw=1.4, label="δn_i(x)")
        self.ax_E.legend(loc="upper right", fontsize=7, ncol=3, framealpha=0.6)
        self.t_E = fig.text(0.05, 0.284, "", fontsize=7.3, color=C["text2"], va="top")
        self.ln_WE, = self.ax_W.plot([], [], color=C["field"], lw=1.4, label="поле")
        self.ln_Wm, = self.ax_W.plot([], [], color=C["main"], lw=1.2, label="главная волна")
        self.ln_Kb, = self.ax_W.plot([], [], color=C["beam"], lw=1.2, label="потеря пучка")
        self.ln_Kp, = self.ax_W.plot([], [], color=C["plasma"], lw=1.2, label="нагрев плазмы")
        self.ln_th, = self.ax_W.plot([], [], "--", color=C["text2"], lw=1, label="теория e^{2γt}")
        self.ln_trap = self.ax_W.axhline(1, color=C["text2"], ls=":", lw=1, label="насыщение [3]")
        self.ax_W.legend(loc="upper center", fontsize=6.0, ncol=3, framealpha=0.85, columnspacing=0.8,
                         handlelength=1.5)    # над кривыми оставлено место (см. set_ylim) — легенда их не закрывает
        self.im_sg = self.ax_sg.imshow(np.zeros((2, 2)), origin="lower", aspect="auto", cmap="viridis",
                                       vmin=-9, vmax=0)
        self.ln_gk_c, = self.ax_gk.plot([], [], "--", color=C["text2"], lw=1.2, label="уравнение [1]")
        self.ln_gk_t, = self.ax_gk.plot([], [], color=C["main"], lw=1.3, label="с температурой [5]")
        self.pt_box, = self.ax_gk.plot([], [], "o", mfc="none", mec=C["text2"], ms=4, label="волны области")
        self.pt_meas, = self.ax_gk.plot([], [], "o", color=C["field"], ms=6, label="расчёт частиц")
        self.ax_gk.legend(loc="upper right", fontsize=6.3, framealpha=0.6)
        self.ln_sp, = self.ax_sp.plot([], [], color=C["field"], lw=2)
        self.ln_sp_m, = self.ax_sp.plot([], [], color=C["main"], lw=3)
        # --- таблица чисел и пояснение
        info = fig.add_axes([0.58, 0.012, 0.41, 0.35], facecolor=C["panel"])
        info.set_xticks([])
        info.set_yticks([])
        info.axvline(0.54, color=C["grid"])
        self.t_num = fig.text(0.585, 0.355, "", family="DejaVu Sans Mono", fontsize=7.4,
                              color=C["text"], va="top", linespacing=1.3)
        self.t_exh = fig.text(0.808, 0.355, "", fontsize=8.3, weight="bold", color=C["text"], va="top")
        self.t_exp = fig.text(0.808, 0.318, "", fontsize=7.3, color=C["text2"], va="top", linespacing=1.35)
        # --- управление
        p = self.params
        xl, xr, w, h = 0.08, 0.33, 0.105, 0.02
        self.s_np = ListSlider(fig, [xl, 0.232, w, h], "n_p", sorted({*N_PS, p.n_p}), p.n_p,
                               lambda v: f"{sci(v, 2)} м⁻³")
        self.s_Te = ListSlider(fig, [xr, 0.232, w, h], "T_e", sorted({*T_ES, p.T_e}), p.T_e,
                               lambda v: f"{sci(v, 2)} К")
        self.s_a = ListSlider(fig, [xl, 0.2, w, h], "n_b/n_p", ALPHAS, p.alpha, lambda v: f"{v:g}")
        self.s_v = ListSlider(fig, [xr, 0.2, w, h], "v_b", VELOCITIES, p.vb, lambda v: f"{sci(v, 2)} м/с")
        self.s_dv = ListSlider(fig, [xl, 0.168, w, h], "Δv_b/v_b", [1e-9, 0.02, 0.05, 0.1, 0.2, 0.3],
                               max(p.dvb / p.vb, 1e-9), lambda v: "0 (холодный)" if v < 1e-6 else f"{v:g}")
        self.s_speed = ListSlider(fig, [xr, 0.168, w, h], "скорость", [1, 2, 5, 10, 20, 40], 5,
                                  lambda v: f"{v:g} шаг/кадр")
        for s_ in (self.s_np, self.s_Te, self.s_a, self.s_v, self.s_dv):
            s_.s.on_changed(lambda v: setattr(self, "_dirty", True))

        def box(rect, title):
            ax = fig.add_axes(rect, facecolor=C["panel"])
            ax.set_title(title, fontsize=8, loc="left", color=C["text2"], pad=2)
            return ax
        self.r_scen = RadioButtons(box([0.012, 0.05, 0.12, 0.09], "Сценарий"),
                                   ("пучок в плазме", "встречные пучки"), active=0 if p.scenario == "beam" else 1)
        self.c_opts = CheckButtons(box([0.14, 0.05, 0.13, 0.09], "Показ и физика"),
                                   ("сепаратриса", "пауза на стадиях", "ионы подвижны"),
                                   (True, False, p.ion != "none"))
        for wdg in (self.r_scen, self.c_opts):
            for t in wdg.labels:
                t.set_color(C["text"])
                t.set_fontsize(8.3)
        self.r_scen.on_clicked(lambda lab: self.reset())
        self.c_opts.on_clicked(self._on_check)
        self._buttons(((0.28, 0.10, 0.085, 0.042, "Пуск / пауза", self._toggle),
                       (0.37, 0.10, 0.085, 0.042, "Заново", self.reset),
                       (0.46, 0.10, 0.085, 0.042, "Шаг", self._single_step),
                       (0.28, 0.05, 0.13, 0.042, "Сохранить PNG", self.save_png),
                       (0.415, 0.05, 0.13, 0.042, "Литература", self.open_literature),
                       (0.012, 0.005, 0.33, 0.036,
                        "Пылевая плазма: эксперимент PK-4 на МКС  →", self.open_dust),
                       (0.347, 0.005, 0.198, 0.036, "Плазменный кристалл  →", self.open_crystal)))
        # меняющиеся элементы: в обычной перерисовке их нет, они рисуются поверх фона
        self.fast = [self.im_ph, self.ln_sep, self.ln_fv, self.ln_plat, self.ln_E, self.ln_nb,
                     self.ln_ni, self.t_E, self.ln_WE, self.ln_Wm, self.ln_Kb, self.ln_Kp, self.ln_th,
                     self.im_sg, self.pt_meas, self.ln_sp, self.ln_sp_m, self.t_status]
        self._connect()
        self.reset()
        self._start_timer()

    def open_dust(self):
        """Окно пылевой плазмы (раздел 7); счёт в этом окне ставится на паузу."""
        self.running = False
        self.status = "открыто окно пылевой плазмы"
        self.dust_window = DustWindow()
        try:
            self.dust_window.fig.show()
        except Exception:
            pass
        return self.dust_window

    # ------------------------------------------------------------------ параметры
    def _current_params(self):
        vb, dv = self.s_v.val, self.s_dv.val
        scen = "two_stream" if self.r_scen.value_selected == "встречные пучки" else "beam"
        ions = self.c_opts.get_status()[2]
        return self.params.copy(scenario=scen, n_p=self.s_np.val, T_e=self.s_Te.val, alpha=self.s_a.val,
                                vb=vb, dvb=0.0 if dv < 1e-6 else dv * vb, ion="H+" if ions else "none")

    def _on_check(self, label):
        st = self.c_opts.get_status()
        self.show_sep, self.autopause = st[0], st[1]
        self.ln_sep.set_visible(self.show_sep)
        if st[2] != (self.params.ion != "none"):
            self.reset()

    # ------------------------------------------------------------------ запуск
    def reset(self):
        self._dirty = False
        p = self.params = self._current_params()
        s = self.sim = PIC(p)
        self.tr = StageTracker(s)
        self.stage_seen, self.ql, self.meas, self.frame = 0, None, None, 0
        self.explain, self.status = None, ""
        two = p.scenario == "two_stream"
        self.assume = applicability(p.n_p, p.T_e, p.vb if not two else 0.5 * p.vb,
                                    p.alpha if not two else 1.0, s.gamma_ref, s.dx)
        A0 = s.main_amplitude()
        t_sat = np.log(max(self.tr.A_trap / max(A0 / 3, 1e-14 * self.tr.A_trap), 10.0)) / s.gamma_ref
        self.T_view = min(max(2.6 * t_sat, t_sat + 60 / s.wpe), 4000 / s.wpe)
        # масштабы и подписи осей (данные в СИ, подписи с приставками)
        sx, sv, st, sk = Scale(s.L, "м"), Scale(p.vb, "м/с"), Scale(self.T_view, "с"), Scale(2.5 * s.k_max, "рад/м")
        sg = Scale(s.gamma_max, "с⁻¹")
        self.ax_ph.set_ylabel(f"скорость v, {sv.label}")
        self.ax_ph.yaxis.set_major_formatter(sv.formatter())
        self.ax_E.set_xlabel(f"координата x, {sx.label}")
        self.ax_E.xaxis.set_major_formatter(sx.formatter())
        for ax in (self.ax_W, self.ax_sg):
            ax.set_xlabel(f"время t, {st.label}")
            ax.xaxis.set_major_formatter(st.formatter())
            ax.set_xlim(0, self.T_view)
        self.ax_sg.set_ylabel(f"k, {sk.label}")
        self.ax_sg.yaxis.set_major_formatter(sk.formatter())
        for ax in (self.ax_gk, self.ax_sp):
            ax.set_xlabel(f"волновое число k, {sk.label}")
            ax.xaxis.set_major_formatter(sk.formatter())
            ax.set_xlim(0, 2.6 * s.k_max)
        self.ax_gk.set_ylabel(f"γ, {sg.label}")
        self.ax_gk.yaxis.set_major_formatter(sg.formatter())
        # фазовый портрет
        self.vmin, self.vmax = ((-1.3 * p.vb, 1.3 * p.vb) if two else
                                (-0.6 * p.vb, min((1.75 + 2 * p.dvb / p.vb) * p.vb, 1.02 * C_LIGHT)))
        self.im_ph.set_extent([0, s.L, self.vmin, self.vmax])
        self.ax_ph.set_xlim(0, s.L)
        self.ax_ph.set_ylim(self.vmin, self.vmax)
        self.xs = np.linspace(0, s.L, 400)
        self.v_edges = np.linspace(self.vmin, self.vmax, 181)
        self.v_c = 0.5 * (self.v_edges[1:] + self.v_edges[:-1])
        self.f_floor = 1e-4 / p.vb
        self.ln_fv0.set_data(np.maximum(s.velocity_hist(1, self.v_edges) / s.dens[1], self.f_floor), self.v_c)
        self.ax_fv.set_xlim(1e-2 / p.vb, 2e2 / p.vb)
        self.xg = np.arange(p.ng) * s.dx
        self.ln_ni.set_visible(bool(s.m_i))
        # энергия
        self.K0 = s.K0_beam
        self.ax_W.set_ylim(1e-9 * self.K0, 1e4 * self.K0)    # энергия не выше K_b0 — сверху место под легенду
        W_trap = EPS0 * self.tr.A_trap ** 2 / 4
        self.ln_trap.set_ydata([W_trap, W_trap])
        self.th_anchor = None
        # спектрограмма
        self.NT = 300
        self.sg = np.full((s.m_store, self.NT), -12.0)
        self.sg_col = 0
        dk = 2 * np.pi / s.L
        self.im_sg.set_extent([0, self.T_view, 0.5 * dk, (s.m_store + 0.5) * dk])
        self.ax_sg.set_ylim(0, min(3 * s.k_max, (s.m_store + 0.5) * dk))
        # γ(k): теория
        kk = np.linspace(1e-3, 2.6, 300) * s.k_max
        _, g = fluid_growth(kk, cold(s.theory_species))
        self.ln_gk_c.set_data(kk, g)
        top = g.max()
        if any(vt > 0 for (_, _, vt) in s.theory_species):
            _, gk = kinetic_growth_curve(kk, s.theory_species)
            self.ln_gk_t.set_data(kk, np.maximum(gk, 0))
            top = max(top, gk.max())
        self.pt_box.set_data(s.k_modes[1:s.m_store + 1], s.gamma_modes_th)
        self.pt_meas.set_data([], [])
        self.ax_gk.set_ylim(0, 1.25 * top)
        self.ax_sp.set_ylim(1e-9 * self.tr.A_trap ** 2, 30 * self.tr.A_trap ** 2)
        # подзаголовок
        self.t_sub.set_text(
            f"n_p = {sci(p.n_p, 2)} м⁻³ · T_e = {sci(p.T_e, 2)} К · f_p = {fmt(s.wpe / 2 / np.pi, 'Гц')} · "
            f"λ_D = {fmt(s.lambda_D, 'м')} · область L = {fmt(s.L, 'м')} · сетка {p.ng} узлов · "
            f"{s.ns}×{s.N} частиц · шаг Δt = {fmt(s.dt, 'с')} · ионы {ION_LABEL[p.ion]}")
        self.update_artists(full=True)
        self.fig.canvas.draw_idle()

    # ------------------------------------------------------------------ кадр
    def tick(self):
        if self._dirty or not self.plt.fignum_exists(self.fig.number):
            return
        if self.running:
            self.sim.step(int(self.s_speed.val))
            st = self.tr.update()
            if st != self.stage_seen:
                self.stage_seen = st
                self.explain = None
                if self.autopause:
                    self.running = False
                    self.status = "пауза: новая стадия (пробел — дальше)"
            if self.sim.t > self.T_view:                # ось времени кончилась — расширяем
                self.T_view *= 1.5
                old = self.sg                           # уже нарисованное сжимаем в 1.5 раза
                self.sg = np.full_like(old, -12.0)
                j = np.arange(int(self.NT / 1.5))
                self.sg[:, j] = old[:, np.minimum((j * 1.5).astype(int), self.NT - 1)]
                self.sg_col = int(self.sg_col / 1.5)
                for ax in (self.ax_W, self.ax_sg):
                    ax.set_xlim(0, self.T_view)
                dk = 2 * np.pi / self.sim.L
                self.im_sg.set_extent([0, self.T_view, 0.5 * dk, (self.sim.m_store + 0.5) * dk])
                self.fig.canvas.draw_idle()             # новые подписи оси времени — новый фон
            self.frame += 1
            texts = self.frame % 5 == 0
            self.update_artists(full=self.frame % 2 == 0, texts=texts)
            self.redraw(texts=texts)

    def _phase_image(self, nx=520, nv=260):
        """Картинка фазового портрета: сколько частиц плазмы и пучка попало в каждый пиксель."""
        s = self.sim
        img = np.empty((nv, nx, 3))
        img[:] = (0.137, 0.137, 0.133)
        for sort, color, sat in ((0, COLORS["plasma"], 40.0), (1, COLORS["beam"], 10.0)):
            x = s.x[s.sl[sort]]
            v = s.v[s.sl[sort]]
            ix = (x / s.L * nx).astype(int)
            iv = ((v - self.vmin) / (self.vmax - self.vmin) * nv).astype(int)
            ok = (iv >= 0) & (iv < nv) & (ix >= 0) & (ix < nx)
            hcount = np.bincount(iv[ok] * nx + ix[ok], minlength=nx * nv).reshape(nv, nx)
            a = np.sqrt(np.minimum(hcount * (nx * nv) / (s.N * sat), 1.0))[..., None]
            rgb = np.array([int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)])
            img += a * (rgb - img) * 0.95
        return (img * 255).astype(np.uint8)

    def update_artists(self, full=True, texts=True):
        s, p, tr = self.sim, self.params, self.tr
        m = s.m_main
        Ek = s.Ek[m] / p.ng
        A = 2 * abs(Ek)                                         # амплитуда главной волны, В/м
        self.im_ph.set_data(self._phase_image())
        if self.show_sep:
            vu, vd = separatrix(self.xs, A, s.k_modes[m], np.angle(Ek), s.v_phase)
            self.ln_sep.set_data(np.r_[self.xs, np.nan, self.xs], np.r_[vu, np.nan, vd])
        fb = s.velocity_hist(1, self.v_edges) / s.dens[1]
        self.ln_fv.set_data(np.maximum(fb, self.f_floor), self.v_c)
        Emax = np.abs(s.E).max()
        self.ln_E.set_data(self.xg, s.E / max(Emax, 1e-300))
        dnb = s.dens_grid[1] - s.dens[1]
        self.ln_nb.set_data(self.xg, dnb / max(np.abs(dnb).max(), 1e-300))
        txt = f"max|E| = {fmt(Emax, 'В/м')},  амплитуда главной волны E₀ = {fmt(A, 'В/м')}"
        if s.m_i:
            dni = s.ion_perturbation()
            self.ln_ni.set_data(self.xg, dni / max(np.abs(dni).max(), 1e-300))
            txt += f",  max|δn_i|/n_i = {np.abs(dni).max() * 100:.1f} %"
        self.t_E.set_text(txt)
        self.t_status.set_text(("▶ идёт" if self.running else "‖ пауза") + f"   t = {fmt(s.t, 'с')}"
                               + f"   стадия {tr.stage + 1} из {tr.n_stages}"
                               + (f"   · {self.status}" if self.status else ""))
        if not full:
            return
        h = s.hist
        n = s.h_n
        if n > 1:
            d = max(1, n // 1500)
            t = h["t"][::d]
            self.ln_WE.set_data(t, h["WE"][::d])
            self.ln_Wm.set_data(t, EPS0 * np.abs(2 * h["Ek"][::d, m - 1]) ** 2 / 4)
            ik = np.nonzero(h["diag"])[0]                   # строки, где посчитана энергия частиц
            ik = ik[::max(1, ik.size // 1500)]
            self.ln_Kb.set_data(h["t"][ik], np.maximum(h["K"][0, 1] - h["K"][ik, 1], 1e-300))
            self.ln_Kp.set_data(h["t"][ik], np.maximum(h["K"][ik, 0] - h["K"][0, 0], 1e-300))
            if self.th_anchor is None and tr.stage >= 1:
                self.th_anchor = (s.t, EPS0 * A * A / 4)
            if self.th_anchor is not None:
                tt = np.linspace(0, self.T_view, 50)
                self.ln_th.set_data(tt, self.th_anchor[1] * np.exp(2 * s.gamma_ref * (tt - self.th_anchor[0])))
            col = min(int(s.t / self.T_view * self.NT), self.NT - 1)
            c0 = min(getattr(self, "sg_col", 0), col)      # от прошлого столбца до текущего
            self.sg[:, c0:col + 1] = np.log10(np.abs(2 * h["Ek"][-1]) ** 2 / self.tr.A_trap ** 2 + 1e-30)[:, None]
            self.sg_col = col + 1
            self.im_sg.set_data(self.sg)
        km = s.k_modes[1:s.m_store + 1]
        A2 = np.abs(2 * s.Ek[1:s.m_store + 1] / p.ng) ** 2
        fl = 1e-9 * self.tr.A_trap ** 2
        self.ln_sp.set_data(np.repeat(km, 3), np.ravel(np.c_[np.full_like(A2, fl), np.maximum(A2, fl),
                                                             np.full_like(A2, np.nan)]))
        self.ln_sp_m.set_data([km[m - 1]] * 2, [fl, max(A2[m - 1], fl)])
        if tr.stage >= 2 and tr.gamma_frozen and self.meas is None:
            self.meas = measure_modes(s)
            self.pt_meas.set_data([r["k"] for r in self.meas], [r["g"] for r in self.meas])
        if tr.stage >= 3 and p.scenario == "beam" and (self.ql is None or self.frame % 30 == 0):
            self.ql = ql_prediction(s)
        if self.ql is not None and tr.stage >= 3:
            hq = 1.0 / max(self.ql["v2"] - self.ql["v1"], 1e-3 * p.vb)
            self.ln_plat.set_data([hq, hq], [self.ql["v1"], self.ql["v2"]])
        else:
            self.ln_plat.set_data([], [])
        if not texts:
            return
        self.t_num.set_text(self.numbers(A))
        head, body = self.explanation(A)
        self.t_exh.set_text("\n".join(textwrap.wrap(head, 36)[:1]))
        self.t_exp.set_text("\n".join(textwrap.wrap(body, 47)[:19]))

    def numbers(self, A):
        """Таблица главных чисел (СИ)."""
        s, p, tr = self.sim, self.params, self.tr
        g, wp = s.gamma_ref, s.wpe
        L = [f"ПЛАЗМА  f_p = {fmt(wp / 2 / np.pi, 'Гц')}  λ_D = {fmt(s.lambda_D, 'м')}",
             f"ТЕОРИЯ  λ = {fmt(2 * np.pi / s.k_max, 'м')}  γ = {sci(g)} с⁻¹ = {g / wp:.4f}ω_p"]
        if p.scenario == "beam":
            gh = gamma_hint(p.alpha, wp)
            L.append(f"  оценка из подсказки: {sci(gh)} с⁻¹ ({(gh / g - 1) * 100:+.0f} %)")
        L.append(f"СЧЁТ  t = {fmt(s.t, 'с')} = {s.t * wp:.0f}/ω_p")
        L.append(f"  γ измеренный = {sci(tr.gamma_meas)} с⁻¹ ({(tr.gamma_meas / g - 1) * 100:+.1f} %)"
                 if tr.gamma_meas is not None else "  γ измеренный: ждём конца затравки")
        if tr.sat is not None:
            wB = float(bounce_frequency(tr.sat["A"], s.k_modes[s.m_main], float(lorentz_gamma(s.v_phase))))
            L += [f"НАСЫЩЕНИЕ  t = {fmt(tr.sat['t'], 'с')}, γ·t = {g * tr.sat['t']:.1f} (от затравки)",
                  f"  E_sat = {fmt(tr.sat['A'], 'В/м')}  ω_B/γ = {wB / g:.2f}",
                  f"  теория захвата [3]: {fmt(tr.A_trap, 'В/м')}"]
        else:
            L.append(f"  теория захвата [3]: E_sat ≈ {fmt(tr.A_trap, 'В/м')}")
        if s.h_n:
            jd = s.last_diag()
            K = s.h_K[jd] - s.h_K[0]
            WE = s.h_WE[jd]
            err = (WE - s.h_WE[0] + K.sum()) / self.K0
            L += ["ЭНЕРГИЯ (доля от энергии пучка)",
                  f"  поле {WE / self.K0 * 100:.1f} %  пучок {K[1] / self.K0 * 100:+.1f} %"
                  f"  плазма {K[0] / self.K0 * 100:+.1f} %",
                  f"  невязка {err * 100:+.3f} % (сохранение энергии)"]
            n = s.h_n - 1
            share = EPS0 * abs(2 * s.h_Ek[n, s.m_main - 1]) ** 2 / 4 / s.h_WE[n]
            L.append(f"  в главной волне {share * 100:.0f} % энергии поля")
        if self.ql is not None and tr.stage >= 3:
            WEav = s.h_WE[max(0, s.h_n - 200):s.h_n].mean()
            L.append(f"  плато [6]: {self.ql['WE_ql'] / self.K0 * 100:.1f} %, счёт {WEav / self.K0 * 100:.1f} %")
        L.append("ДОПУЩЕНИЯ  (✓ выполнено, ! помнить, × нет)")
        items = [f"{st} {name} = {val}" for name, val, st, _ in self.assume if name != "Δx/λ_D"]
        for j in range(0, len(items), 2):
            L.append("  " + "   ".join(items[j:j + 2]))
        return "\n".join(L)

    def explanation(self, A):
        if self.explain in PANEL_TEXT:
            return PANEL_TEXT[self.explain]
        s, p, tr = self.sim, self.params, self.tr
        if tr.stage == 0 and self.frame < 5:
            return HELP
        head, body = STAGE_TEXT[tr.stage]
        sat = tr.sat or {}
        dni = s.ion_perturbation() if s.m_i else np.zeros(1)
        wB = float(bounce_frequency(A, s.k_modes[s.m_main], float(lorentz_gamma(s.v_phase))))
        kw = dict(g=f"{sci(s.gamma_ref)} с⁻¹", t1=fmt(4 / s.gamma_ref, "с"), vb=f"{sci(p.vb)} м/с",
                  vph=f"{sci(s.v_phase)} м/с",
                  gm=f"{sci(tr.gamma_meas)} с⁻¹" if tr.gamma_meas is not None else "(измеряется)",
                  wB=f"{sci(wB)} с⁻¹", Es=fmt(sat.get("A", 0.0), "В/м"), ts=fmt(sat.get("t", 0.0), "с"),
                  Et=fmt(tr.A_trap, "В/м"), dnmin=f"{dni.min() * 100:+.0f} %")
        return head, body.format(**kw)



# =============================================================================
# 7. ПЫЛЕВАЯ ПЛАЗМА: ВОЛНЫ В ОБЛАКЕ ПЫЛИ (ЭКСПЕРИМЕНТ «ПЛАЗМЕННЫЙ КРИСТАЛЛ-4» НА МКС)
#
#    Что это. В установке PK-4 на МКС [12] в тлеющем разряде в неоне висят пластиковые
#    шарики диаметром 3.38 мкм; каждый несёт заряд −2200e. Поле разряда гонит ионы сквозь
#    облако пыли, и по облаку сами собой бегут волны плотности — пылевой звук [10, 11, 14].
#    Измерения на МКС, с которыми сравниваем, — статья [13] (в соавторах В. Е. Фортов).
#    Это та же пучковая неустойчивость, что в разделах 3–5:
#        пучок электронов      →  поток ионов (u_i ≈ 260 м/с)
#        электроны плазмы      →  пылинки (колеблются с частотой ω_pd ≈ 210 рад/с)
#        ленгмюровская волна   →  пылевая волна (λ ≈ 1 мм, f ≈ 15 Гц, v_ф ≈ 15 мм/с)
#    Два отличия: ионы и пыль сталкиваются с атомами газа; пылинка в 10¹² раз тяжелее иона,
#    поэтому ионы и электроны подстраиваются под движение пыли мгновенно.
#
#    Теория — то же уравнение ε(ω, k) = 1 + Σ χ_s = 0, что в разделе 3 [10]:
#      электроны (больцмановские):  χ_e = 1/(k²λ_De²);
#      ионы с дрейфом u_i и столкновениями с атомами ν_in (модель BGK [16]; для пыли — [17]):
#          χ_i = (1/k²λ_Di²)·[1 + ζZ(ζ)] / [1 + iν_in·Z(ζ)/(√2 k v_Ti)],
#          ζ = (ω − k u_i + iν_in)/(√2 k v_Ti),  Z — та же функция дисперсии плазмы [5];
#      пыль (холодная, трение о газ ν_dn по Эпштейну [15]):  χ_d = −ω_pd²/(ω(ω + iν_dn)).
#    Частота пылевой волны ω ~ 100 с⁻¹ ничтожна рядом с k·u_i ~ 10⁶ с⁻¹ и ν_in ~ 4·10⁶ с⁻¹,
#    поэтому в χ_i можно положить ω = 0. Тогда отклик плазмы без пыли — число ε_п(k):
#          ε_п(k) = 1 + χ_e + χ_i(ω = 0),      и       ω(ω + iν_dn) = ω_pd²/ε_п(k)
#    — квадратное уравнение, решается в одну строку (сверено с полным уравнением:
#    test_dust_quasistatic). Без столкновений (ν = 0) это предел из обзора [10], формула (113).
#    Почему волна растёт: ионы обгоняют волну (u_i ≫ v_ф), и, как электроны пучка в
#    разделе 3, отдают ей энергию — поэтому ε_п(k) комплексное; трение пыли о газ энергию
#    отнимает. Порог неустойчивости — поле E, при котором приток и потери равны [11, 13].
#
#    Расчёт частиц. Пылинки — макрочастицы, всё как в разделе 4 (CIC, БПФ, «чехарда»,
#    тихий старт [7]). Ионы и электроны — не частицы, а мгновенный отклик: вместо
#    E_k = ρ_k/(ik ε₀) поле считается как E_k = ρ_k/(ik ε₀ ε_п(k)), где ρ_k — заряд пыли.
#    Это наше упрощение (соединение формулы отклика [10, 16] с методом PIC [7]); оно
#    проверено: инкремент и частота в счёте совпадают с теорией (test_dust_pic_growth).
#    Трение: v^{n+½} = [(1 − νΔt/2)·v^{n−½} + (q/m)·E·Δt]/(1 + νΔt/2).
#    Силы тяжести нет — как на МКС; поэтому облако пыли однородно и висит в объёме.
#
#    Что получается (эксперимент E8, условия статьи [13]: неон 40 Па, E = 2.4 В/см):
#      • расчёт частиц: γ и ω совпадают с теорией до 1–2 % и 0.3 %;
#      • линейная волна при k = 3.9 рад/мм бежит со скоростью 15 мм/с, а острые гребни
#        на нелинейной стадии — 22 мм/с; на МКС измерено 16–33 мм/с [13];
#      • трение пыли по Эпштейну 97 с⁻¹, на МКС 105 с⁻¹;
#      • порог по полю 1.7 В/см; оценка авторов [13] по простой формуле — 1.5 В/см;
#      • без газа порога нет (волна растёт при любом поле) — газ в модели обязателен.
#    Чего модель НЕ повторяет: сам плазменный кристалл — пыль здесь «газ» из макрочастиц;
#    кристалл, его плавление волнами и сильное взаимодействие пылинок — в разделе 8.
#    «Войд» и цепочки пылинок не повторяет ни один раздел (см. конец заголовка раздела 8).
#    При изменении давления n_e, T_e и заряд пыли в модели не меняются (в разряде меняются),
#    поэтому зависимость порога от давления — только качественная.
# =============================================================================
EV_K = E_CHARGE / K_B            # 1 эВ в кельвинах (11 604.5 К)
M_NE = 20.1797 * AMU             # масса атома (и иона) неона, кг
MU_P_NE = 43.2                   # подвижность Ne⁺ в неоне × давление, м²·Па/(В·с): даёт u_i = 190 м/с
                                 # при 50 Па и 2.2 В/см, как в [18] (по данным о подвижности Ne⁺)
EPSTEIN_DELTA = 1.39             # коэффициент в силе трения Эпштейна (диффузное отражение) [15]
PK4 = dict(title="Пылевая плазма (PK-4, МКС)",   # условия эксперимента [13]
           p=40.0,               # давление неона, Па
           T_g=300.0,            # температура газа, К
           I=0.5e-3,             # ток разряда, А
           n_e=1.27e14,          # концентрация электронов, м⁻³
           T_e=8.56 * EV_K,      # температура электронов (8.56 эВ), К
           T_i=0.025 * EV_K,     # температура ионов (0.025 эВ), К
           E=240.0,              # продольное поле разряда (2.4 В/см), В/м
           n_d=1.0e11,           # концентрация пылинок (10⁵ см⁻³), м⁻³
           Z_d=2200.0,           # заряд пылинки, в единицах e (знак минус)
           d=3.38e-6,            # диаметр пылинки, м
           m_d=3.1e-14,          # масса пылинки, кг
           E_values=[50.0, 100.0, 150.0, 175.0, 200.0, 240.0, 300.0, 400.0],
           p_values=[20.0, 30.0, 40.0, 50.0, 60.0, 80.0, 100.0],
           n_d_values=[2e10, 5e10, 1e11, 2e11, 4e11],
           Z_d_values=[1000.0, 1500.0, 2200.0, 3000.0, 4000.0])
PK4_MEASURED = dict(              # что измерено на МКС [13]
    k=3.9e3,                      # волновое число волн, рад/м (3.9 рад/мм)
    v_ph=(16e-3, 33e-3),          # фазовая скорость в системе облака пыли, м/с (табл. II)
    nu_dn=105.0,                  # трение пыли о газ, с⁻¹
    E_cr=152.0,                   # порог по полю — оценка авторов по формуле, В/м
    C_RSY=17.1e-3)                # скорость пылевого звука по формуле [14], м/с


def dust_plasma(p=40.0, E=240.0, n_d=1.0e11, Z_d=2200.0, collisions=True, **kw):
    """Все величины пылевой плазмы по условиям PK-4 [13] (что не задано — из PK4).
    Ионов столько, чтобы плазма была нейтральна: n_i = n_e + Z_d·n_d.
    collisions=False — без газа (ν_in = ν_dn = 0): так считала бы модель разделов 3–4."""
    P = {k: PK4[k] for k in ("T_g", "n_e", "T_e", "T_i", "d", "m_d")}
    P.update(kw)
    n_g = p / (K_B * P["T_g"])                       # концентрация атомов газа, м⁻³
    n_i = P["n_e"] + Z_d * n_d
    mu = MU_P_NE / p                                 # подвижность иона, м²/(В·с)
    a = 0.5 * P["d"]
    v_g = np.sqrt(8 * K_B * P["T_g"] / (np.pi * M_NE))   # средняя тепловая скорость атома
    d = dict(P, p=p, E=E, n_d=n_d, Z_d=Z_d, collisions=collisions, n_g=n_g, n_i=n_i,
             u_i=mu * E,                             # скорость дрейфа ионов u_i = μE, м/с
             nu_in=E_CHARGE / (M_NE * mu) if collisions else 0.0,   # из μ = e/(m_i ν_in)
             nu_dn=(EPSTEIN_DELTA * 4 * np.pi / 3 * a * a * n_g * M_NE * v_g / P["m_d"]
                    if collisions else 0.0),         # трение Эпштейна F = −m_d ν_dn v [15]
             w_pd=float(plasma_frequency(n_d, P["m_d"], Z_d * E_CHARGE)),
             lambda_De=float(debye_length(P["n_e"], P["T_e"])),
             lambda_Di=float(debye_length(n_i, P["T_i"])),
             v_Ti=float(thermal_velocity(P["T_i"], M_NE)))
    d["C_RSY"] = d["w_pd"] * d["lambda_Di"]          # скорость пылевого звука ω_pd·λ_Di [14]
    return d


def dust_plasma_response(k, d):
    """ε_п(k) = 1 + χ_e + χ_i(ω = 0): отклик электронов и дрейфующих ионов (BGK [16, 17])."""
    k = np.asarray(k, dtype=float)
    s = np.sqrt(2.0) * k * d["v_Ti"]
    z = (-k * d["u_i"] + 1j * d["nu_in"]) / s
    Z = 1j * np.sqrt(np.pi) * wofz(z)
    chi_i = (1.0 + z * Z) / (1.0 + 1j * d["nu_in"] / s * Z) / (k * d["lambda_Di"]) ** 2
    return 1.0 + 1.0 / (k * d["lambda_De"]) ** 2 + chi_i


def dust_omega(k, d):
    """Корень ω(ω + iν_dn) = ω_pd²/ε_п(k), бегущий по потоку ионов (Re ω > 0), рад/с.
    Im ω = γ: γ > 0 — волна растёт, γ < 0 — затухает."""
    nu = d["nu_dn"]
    return -0.5j * nu + np.sqrt(d["w_pd"] ** 2 / dust_plasma_response(k, d) - 0.25 * nu * nu + 0j)


def dust_most_unstable(d, n=3000):
    """Самая неустойчивая пылевая волна: (k_max, γ_max, ω_r). Сетка по kλ_Di от 0.005 до 3,
    затем уточнение золотым сечением (как most_unstable в разделе 3)."""
    lD = d["lambda_Di"]
    ks = np.linspace(0.005, 3.0, n) / lD
    i = int(np.argmax(dust_omega(ks, d).imag))
    a, b = ks[max(i - 1, 0)], ks[min(i + 1, n - 1)]
    f = lambda kk: dust_omega(kk, d).imag
    gr = (np.sqrt(5) - 1) / 2
    c, e = b - gr * (b - a), a + gr * (b - a)
    for _ in range(60):
        if f(c) > f(e):
            b = e
        else:
            a = c
        c, e = b - gr * (b - a), a + gr * (b - a)
    k0 = 0.5 * (a + b)
    w = complex(dust_omega(k0, d))
    return k0, w.imag, w.real


def dust_threshold(**kw):
    """Пороговое поле E_пор, В/м: при E > E_пор есть растущие пылевые волны (γ_max > 0).
    Без столкновений порога нет: волна растёт при любом дрейфе ионов."""
    from scipy.optimize import brentq
    g = lambda E: dust_most_unstable(dust_plasma(E=E, **kw), n=800)[1]
    lo, hi = 1.0, 5000.0
    if g(lo) > 0:
        return 0.0
    if g(hi) < 0:
        return np.inf
    return brentq(g, lo, hi, xtol=0.01)


def dust_applicability(d, k, w, phi_max=None):
    """Проверка допущений пылевой модели (как applicability для пучка)."""
    rows = []
    r = abs(w) / (k * d["u_i"])
    rows.append(("ω/(k u_i)", f"{r:.0e}", "✓" if r < 0.01 else "×",
                 "волна в 10⁴ раз медленнее ионов — ионы подстраиваются мгновенно (ω = 0 в χ_i)"))
    lam = 1.0 / np.sqrt(d["lambda_De"] ** -2 + d["lambda_Di"] ** -2)
    G = yukawa_coupling(d["n_d"], d["Z_d"], lam, d["T_g"])["Gamma_star"]      # раздел 8, [25]
    rows.append(("Γ* пыли", f"{G:.0f}", "!",
                 "Γ* > 106 — по критерию [25] пыль была бы кристаллом; модель, как и теория в [11, 13], "
                 "описывает пыль как газ; кристалл — в разделе 8"))
    rows.append(("Z_d", f"{d['Z_d']:.0f}", "!", "заряд пылинки постоянен (в волне он слегка меняется [10])"))
    if phi_max is not None:
        r = E_CHARGE * phi_max / (K_B * d["T_i"])
        rows.append(("eφ/kT_i", f"{r:.2f}", "✓" if r < 0.3 else ("!" if r < 1 else "×"),
                     "отклик ионов считается линейным; в острых гребнях это нарушается"))
    return rows


class DustParams:
    """Параметры расчёта частиц для пыли (все в СИ)."""

    def __init__(self, p=40.0, E=240.0, n_d=1.0e11, Z_d=2200.0, collisions=True, n_waves=8,
                 ng=512, npart=65536, dt_wpd=0.1, seed_amp=1e-3, seed_other=0.3, rng_seed=1):
        self.p, self.E, self.n_d, self.Z_d = p, E, n_d, Z_d     # давление, поле, n_d, заряд
        self.collisions = collisions  # учитывать газ (ν_in, ν_dn) или нет
        self.n_waves = n_waves        # сколько длин самой неустойчивой волны в ящике
        self.ng = ng                  # число узлов сетки
        self.npart = npart            # макрочастиц пыли
        self.dt_wpd = dt_wpd          # шаг по времени в долях 1/ω_pd
        self.seed_amp = seed_amp      # затравка δn_d/n_d главной волны
        self.seed_other = seed_other  # затравка остальных волн (доля от главной)
        self.rng_seed = rng_seed      # зерно генератора случайных фаз

    def copy(self, **kw):
        q = DustParams(**self.__dict__)
        q.__dict__.update(kw)
        return q

    def plasma(self):
        return dust_plasma(self.p, self.E, self.n_d, self.Z_d, self.collisions)


class DustPIC:
    """Расчёт частиц: пылинки — макрочастицы, ионы и электроны — мгновенный отклик ε_п(k)."""

    def __init__(self, p: DustParams):
        self.p = p
        d = self.d = p.plasma()
        self.w_pd = d["w_pd"]
        self.dt = p.dt_wpd / self.w_pd
        self.q, self.m = -d["Z_d"] * E_CHARGE, d["m_d"]
        # ящик: n_waves длин самой неустойчивой волны; если волна не растёт (ниже порога) —
        # берём длину волны без столкновений, чтобы ящик остался разумным
        self.k_max, self.gamma_max, _ = dust_most_unstable(d)
        if self.gamma_max <= 0:
            self.k_max = dust_most_unstable(dict(d, nu_in=0.0, nu_dn=0.0))[0]
        self.L = 2 * np.pi * p.n_waves / self.k_max
        self.dx = self.L / p.ng
        self.k_modes = 2 * np.pi * np.arange(p.ng // 2 + 1) / self.L
        k_safe = self.k_modes.copy()
        k_safe[0] = 1.0
        filt = np.cos(0.5 * self.k_modes * self.dx) ** 4                # сглаживание, как в [7]
        self.eps_k = dust_plasma_response(k_safe, d)
        self._green = filt / (1j * k_safe * EPS0 * self.eps_k)           # E_k = ρ_k·_green
        self._green[0] = 0.0
        self._filt_diag = np.cos(0.5 * self.k_modes * self.dx) ** 16    # только для вывода
        self.m_store = min(6 * p.n_waves, p.ng // 2)
        km = self.k_modes[1:self.m_store + 1]
        w = dust_omega(km, d)
        self.omega_modes_th, self.gamma_modes_th = w.real, w.imag
        self.m_main = int(np.argmax(self.gamma_modes_th)) + 1
        self.gamma_ref = float(self.gamma_modes_th[self.m_main - 1])
        self.omega_ref = float(self.omega_modes_th[self.m_main - 1])
        self.v_phase = self.omega_ref / self.k_modes[self.m_main]
        # частицы: тихий старт [7] и затравка (смещение ξ даёт δn_d/n_d = Σ ε sin(kx + φ))
        N = self.N = p.npart
        self.w = d["n_d"] * self.L / N                # «вес» макрочастицы, м⁻²
        rng = np.random.default_rng(p.rng_seed)
        x0 = (np.arange(N) + 0.5) * self.L / N
        x = x0.copy()
        for m in range(1, self.m_store + 1):
            eps = p.seed_amp * (1.0 if m == self.m_main else p.seed_other)
            x += eps / self.k_modes[m] * np.cos(self.k_modes[m] * x0 + rng.uniform(0, 2 * np.pi))
        self.x = x % self.L
        self.v = float(thermal_velocity(d["T_g"], self.m)) * _quiet_gaussian(N)   # пыль при T газа
        nu = d["nu_dn"] * self.dt
        self._a = (1 - 0.5 * nu) / (1 + 0.5 * nu)
        self._b = self.q / self.m * self.dt / (1 + 0.5 * nu)
        self.t = 0.0
        self.step_count = 0
        self._deposit_and_solve()
        self.v -= self._gather() * (0.5 * self.q / self.m * self.dt)   # скорости на полшага назад
        cap = 4096
        self.h_n = 0
        self.h_t, self.h_WE, self.h_K = np.zeros(cap), np.zeros(cap), np.zeros(cap)
        self.h_dk = np.zeros((cap, self.m_store), dtype=complex)

    def _deposit_and_solve(self):
        """Концентрация пыли (CIC) и поле: E_k = ρ_k/(ik ε₀ ε_п(k)) — экранирование плазмой."""
        ng = self.p.ng
        xi = self.x * (1.0 / self.dx)
        i = xi.astype(np.int64)
        np.minimum(i, ng - 1, out=i)
        f = xi - i
        self._i, self._f = i, f
        c = np.bincount(i, weights=1.0 - f, minlength=ng + 1)
        c += np.bincount(i + 1, weights=f, minlength=ng + 1)
        c[0] += c[ng]
        self.n_grid = c[:ng] * (self.w / self.dx)                    # n_d в узлах, м⁻³
        self.dn = np.fft.rfft(self.n_grid / self.d["n_d"] - 1.0)     # δn_d/n_d по волнам
        self.Ek = self.q * self.d["n_d"] * self.dn * self._green
        self.E = np.fft.irfft(self.Ek, ng)                           # поле в узлах, В/м
        self._Eext = np.append(self.E, self.E[0])
        self._dE = np.diff(self._Eext)

    def _gather(self):
        return np.take(self._Eext, self._i) + self._f * np.take(self._dE, self._i)

    def step(self, n=1):
        for _ in range(n):
            self._record()
            self.v *= self._a
            self.v += self._b * self._gather()
            self.x += self.v * self.dt
            self.x %= self.L
            self.t += self.dt
            self.step_count += 1
            self._deposit_and_solve()

    def _record(self):
        if self.h_n >= self.h_t.size:
            for name in ("h_t", "h_WE", "h_K", "h_dk"):
                a = getattr(self, name)
                b = np.zeros((2 * a.shape[0],) + a.shape[1:], dtype=a.dtype)
                b[:a.shape[0]] = a
                setattr(self, name, b)
        j = self.h_n
        self.h_t[j] = self.t
        self.h_WE[j] = 0.5 * EPS0 * np.dot(self.E, self.E) / self.p.ng
        self.h_K[j] = 0.5 * self.m * self.d["n_d"] * np.dot(self.v, self.v) / self.N
        self.h_dk[j] = 2.0 * self.dn[1:self.m_store + 1] / self.p.ng     # амплитуды δn_d/n_d
        self.h_n += 1

    def main_amplitude(self):
        """Амплитуда главной волны плотности δn_d/n_d."""
        return 2.0 * abs(self.dn[self.m_main]) / self.p.ng

    def density(self):
        """n_d/n_d0 в узлах, сглаженная от шума макрочастиц."""
        return 1.0 + np.fft.irfft(self.dn * self._filt_diag, self.p.ng)

    def potential_max(self):
        """Размах потенциала волны φ_max − φ_min, В (φ_k = E_k/(−ik))."""
        k = self.k_modes.copy()
        k[0] = 1.0
        ph = np.fft.irfft(self.Ek / (-1j * k) * np.r_[0.0, np.ones(k.size - 1)], self.p.ng)
        return float(ph.max() - ph.min())

    def crests(self, hi=1.5, lo=1.0):
        """Число гребней: сколько раз сглаженная n_d/n_d0 поднимается от уровня ниже lo
        до уровня выше hi (два уровня — чтобы шум на вершине не считался вторым гребнем)."""
        n = self.density()
        start = int(np.argmin(n))                    # обход начинаем с самого низкого места
        count, low = 0, True
        for v in np.roll(n, -start):
            if low and v > hi:
                count, low = count + 1, False
            elif v < lo:
                low = True
        return count


class DustTracker:
    """Стадии пылевой волны: 0 затравка → 1 линейный рост → 2 гребни (δn_d/n_d > 0.3)
    → 3 насыщение (первый максимум амплитуды) → 4 слияние гребней (их стало меньше)."""
    n_stages = 5

    def __init__(self, sim: DustPIC):
        self.sim = sim
        self.stage = 0
        self.stage_t = [0.0]
        self.gamma_meas = self.omega_meas = None
        self.sat = None
        self.crests0 = None
        self.v_crest = None              # скорость гребней в системе облака, м/с
        self._prof, self._vc = None, []
        nu = max(sim.d["nu_dn"], 0.3 * sim.w_pd)
        self.t_seed = 4.0 / nu               # за это время затухают «лишние» решения уравнения

    def _set(self, st):
        while self.stage < st:
            self.stage += 1
            self.stage_t.append(self.sim.t)

    def update(self):
        s = self.sim
        A = s.main_amplitude()
        if self.stage == 0 and s.t > self.t_seed:
            self._set(1)
        if self.stage >= 1:
            self._crest_speed()
        if self.stage == 1:
            self._fit()
            if A > 0.3:
                self._set(2)
        if self.stage == 2:
            n = s.h_n
            a = np.abs(s.h_dk[:n, s.m_main - 1])
            j = first_maximum(a, 0.3)
            if j is not None:
                self.sat = dict(t=s.h_t[j], A=a[j], j=j)
                self.crests0 = s.crests()
                self._set(3)
        if self.stage == 3 and s.t > self.sat["t"] + 0.1 and s.crests() < min(self.crests0, s.p.n_waves):
            self._set(4)
        return self.stage

    def _crest_speed(self):
        """Скорость гребней: насколько сдвинулся профиль n_d(x) за 10 мс (по максимуму
        взаимной корреляции, с уточнением по параболе), минус средняя скорость пыли —
        т.е. в системе облака, как в [13]. Берётся медиана за последние 0.3 с."""
        s = self.sim
        a = s.density() - 1.0
        if self._prof is None:
            self._prof = (s.t, a)
        if s.t - self._prof[0] < 0.01:
            return
        t0, a0 = self._prof
        ng = s.p.ng
        cc = np.fft.irfft(np.conj(np.fft.rfft(a0)) * np.fft.rfft(a), ng)
        j = int(np.argmax(cc))
        cm, c0, cp = cc[j - 1], cc[j], cc[(j + 1) % ng]
        frac = 0.5 * (cm - cp) / (cm - 2 * c0 + cp) if cm - 2 * c0 + cp != 0 else 0.0
        shift = ((j + frac + ng // 2) % ng - ng // 2) * s.dx
        self._vc.append((s.t, shift / (s.t - t0) - float(np.mean(s.v))))
        self._prof = (s.t, a)
        self.v_crest = float(np.median([v for t, v in self._vc if t > s.t - 0.3]))

    def _fit(self):
        """γ и ω главной волны по линейной стадии (от конца затравки до δn_d/n_d = 0.1)."""
        s = self.sim
        n = s.h_n
        t = s.h_t[:n]
        z = s.h_dk[:n, s.m_main - 1]
        sel = (t > self.t_seed) & (np.abs(z) < 0.1)
        if sel.sum() > 20:
            self.gamma_meas = fit_exp(t[sel], np.abs(z[sel]))[0]
            ph = np.unwrap(np.angle(z[sel]))
            self.omega_meas = -float(np.polyfit(t[sel], ph, 1)[0])


def dust_measure_modes(sim: DustPIC, tr: DustTracker, min_frac=0.5):
    """γ и ω каждой растущей волны ящика по линейной стадии → список словарей (k, g, w)."""
    n = sim.h_n
    t = sim.h_t[:n]
    big = np.nonzero(np.abs(sim.h_dk[:n, sim.m_main - 1]) > 0.05)[0]     # дальше — нелинейность
    t_end = t[big[0]] if big.size else sim.t
    sel = (t > tr.t_seed) & (t < t_end)
    out = []
    if sel.sum() < 20 or sim.gamma_ref <= 0:
        return out
    for m in range(1, sim.m_store + 1):
        if sim.gamma_modes_th[m - 1] < min_frac * sim.gamma_ref:
            continue
        z = sim.h_dk[:n, m - 1][sel]
        g = fit_exp(t[sel], np.abs(z))[0]
        w = -float(np.polyfit(t[sel], np.unwrap(np.angle(z)), 1)[0])
        out.append(dict(m=m, k=sim.k_modes[m], g=g, w=w, g_th=sim.gamma_modes_th[m - 1],
                        w_th=sim.omega_modes_th[m - 1]))
    return out


# -----------------------------------------------------------------------------
#    Окно пылевой плазмы. Открывается кнопкой «Пылевая плазма…» внизу главного
#    окне или командой  python3 beam_plasma.py --preset pk4.  Устроено как главное окно
#    (раздел 6): семь графиков, таблица чисел, пояснение; щелчок по графику — пояснение.
# -----------------------------------------------------------------------------
DUST_PANEL_TEXT = {
    "phase": ("1. ФАЗОВЫЙ ПОРТРЕТ ПЫЛИ",
              "По горизонтали — координата x пылинки вдоль трубки разряда, по вертикали — её "
              "скорость v (мм/с). Каждая точка — макрочастица пыли (их 65 536). Ионы летят слева "
              "направо со скоростью u_i ≈ 260 м/с — в 10⁴ раз быстрее пыли, на графике их нет. "
              "Пунктир — скорость волны v_ф. В гребнях волны пылинки разгоняются и обгоняют "
              "волну — как электроны пучка в вихрях на портрете главного окна."),
    "n": ("2. КОНЦЕНТРАЦИЯ ПЫЛИ И ПОЛЕ",
          "Оранжевая — концентрация пыли n_d/n_d0 (1 — однородное облако). Зелёная — "
          "электрическое поле волны E(x), нормированное на максимум (сам максимум — в подписи). "
          "Сначала волна — синусоида; потом пыль собирается в узкие плотные гребни, между "
          "ними — почти пустые промежутки. Такие острые гребни видны на снимках PK-4 [13]."),
    "st": ("3. КАК ВИДИТ КАМЕРА НА МКС",
           "Пространственно-временная диаграмма: по горизонтали — координата x, по вертикали — "
           "время t, яркость — концентрация пыли (светлее — плотнее). Наклонные светлые полосы — "
           "гребни, бегущие по потоку ионов; наклон полосы — скорость волны. Такую же диаграмму "
           "строят по видео камер PK-4 (рис. 3e в [13]). Видно и слияние гребней."),
    "growth": ("4. РОСТ ВОЛНЫ",
               "По горизонтали — время t, по вертикали — амплитуда волны плотности δn_d/n_d "
               "(логарифмическая шкала). Фиолетовая — главная волна ящика, зелёная — все волны "
               "вместе. Пунктир — теория: прямая с наклоном γ. Совпадение наклонов — проверка "
               "расчёта частиц. Рост останавливается, когда δn_d/n_d ~ 0.3–1."),
    "gk": ("5. ИНКРЕМЕНТ γ(k)",
           "По горизонтали — волновое число k (рад/мм), по вертикали — инкремент γ (с⁻¹). "
           "Пунктир — без столкновений с газом (как модель разделов 3–4); сплошная — со "
           "столкновениями ионов (BGK [16, 17]) и трением пыли (Эпштейн [15]). γ < 0 — волна "
           "затухает. Кружки — волны ящика, зелёные точки — измерено в счёте. Оранжевая линия — "
           "волновое число волн, измеренное на МКС [13]."),
    "vph": ("6. СКОРОСТЬ ВОЛНЫ: ТЕОРИЯ, СЧЁТ, МКС",
            "Фазовая скорость v_ф = ω/k (мм/с) в зависимости от k. Сплошная — теория с газом, "
            "пунктир — без газа. Зелёные точки — расчёт частиц на линейной стадии; звезда — "
            "скорость острых гребней на нелинейной стадии (в системе облака). Оранжевый "
            "отрезок — измерено на МКС: 16–33 мм/с при k = 3.9 рад/мм (в разных частях облака, "
            "волны там нелинейные [13]). Точечная линия — формула пылевого звука ω_pd·λ_Di [14]."),
    "thr": ("7. ПОРОГ ПО ПОЛЮ",
            "Наибольший инкремент γ_max в зависимости от поля разряда E (В/см). Без газа "
            "(пунктир) волна растёт при любом поле — порога нет. С газом (сплошная) нужно "
            "E > E_пор: только тогда ионы приносят волне больше энергии, чем отнимает трение. "
            "Оранжевые линии — поле в эксперименте (2.4 В/см) и оценка порога авторами [13]."),
}
DUST_STAGE_TEXT = [
    ("СТАДИЯ 1. ЗАТРАВКА",
     "Облако пыли однородно и лишь слегка промодулировано: δn_d/n_d = 10⁻³. Ионы летят "
     "сквозь него со скоростью u_i = {ui}, пыль в среднем покоится. Сила тяжести на МКС не "
     "действует, поэтому облако висит в объёме разряда."),
    ("СТАДИЯ 2. ЛИНЕЙНЫЙ РОСТ",
     "Волна плотности пыли растёт как e^{{γt}}: измерено γ = {gm}, теория {g}. Механизм тот же, "
     "что у пучка: ионы обгоняют волну (u_i = {ui}, волна {vph}) и отдают ей энергию, а трение "
     "пыли о газ (ν_dn = {nu}) её отнимает. Лит.: [11, 14, 17]."),
    ("СТАДИЯ 3. ГРЕБНИ",
     "Волна стала нелинейной: пыль собирается в узкие плотные гребни (max n_d/n_d0 = {nmax}), "
     "между ними облако почти пустое. Гребни бегут быстрее линейной волны: {vc} против {vph}; "
     "на МКС измерено 16–33 мм/с [13]. Отклик ионов в модели линейный, поэтому форму "
     "гребней она передаёт качественно."),
    ("СТАДИЯ 4. НАСЫЩЕНИЕ",
     "Рост прекратился при δn_d/n_d = {As} (t = {ts}). Пылинки в гребнях разгоняются до {vmax} "
     "— почти до скорости гребня (график 1), — и волна больше не растёт: энергия, которую "
     "приносят ионы, уходит в трение пыли о газ. Скорость гребней {vc}."),
    ("СТАДИЯ 5. СЛИЯНИЕ ГРЕБНЕЙ",
     "Гребни бегут с разной скоростью, догоняют друг друга и сливаются: было {c0}, сейчас {c}. "
     "Рождение и слияние гребней наблюдали и на МКС [13]."),
]
DUST_NOTE = ("ПЫЛЕВАЯ ПЛАЗМА: ЭКСПЕРИМЕНТ PK-4 НА МКС",
             "Эксперимент «Плазменный кристалл-4» на МКС [12, 13]: разряд в неоне, облако "
             "пылинок диаметром 3.38 мкм, у каждой заряд −2200e. Поле разряда гонит ионы сквозь "
             "пыль, и по облаку бегут волны плотности. Это та же пучковая неустойчивость: вместо "
             "пучка — поток ионов, вместо электронов плазмы — пылинки. Параметры — из статьи [13], "
             "с её измерениями сравниваются графики 5–7 и таблица. Ползунки: поле E, давление p, "
             "концентрация и заряд пыли (n_e, T_e при этом не меняются — в разряде они "
             "зависели бы от p).")


class DustWindow(_Window):
    def __init__(self, params=None):
        import matplotlib.pyplot as plt
        from matplotlib.widgets import CheckButtons
        self.plt = plt
        self._style()
        self.params = params or DustParams()
        self.running, self.autopause = True, False
        self.explain, self.status, self._dirty = None, "", False
        self.fig = fig = plt.figure(figsize=(14.4, 8.1))
        try:
            fig.canvas.manager.set_window_title("Пылевая плазма: эксперимент PK-4 на МКС")
        except Exception:
            pass
        C = COLORS
        fig.text(0.012, 0.975, "Пылевая плазма: волны в облаке пыли (эксперимент PK-4 на МКС) · все величины в СИ",
                 fontsize=13, weight="bold", color=C["text"], va="center")
        self.t_sub = fig.text(0.012, 0.948, "", fontsize=7.8, color=C["text2"], va="center")
        self.t_status = fig.text(0.99, 0.975, "", fontsize=8, color=C["text2"], va="center", ha="right")
        # --- графики: слева портрет, концентрация, «камера»; справа четыре графика теории
        self.ax_ph = fig.add_axes([0.05, 0.655, 0.49, 0.245])
        self.ax_n = fig.add_axes([0.05, 0.505, 0.49, 0.105], sharex=self.ax_ph)
        self.ax_st = fig.add_axes([0.05, 0.30, 0.49, 0.16], sharex=self.ax_ph)
        self.ax_W = fig.add_axes([0.60, 0.725, 0.175, 0.175])
        self.ax_thr = fig.add_axes([0.60, 0.46, 0.175, 0.165])
        self.ax_gk = fig.add_axes([0.815, 0.725, 0.175, 0.175])
        self.ax_vp = fig.add_axes([0.815, 0.46, 0.175, 0.165])
        self.panels = {self.ax_ph: "phase", self.ax_n: "n", self.ax_st: "st", self.ax_W: "growth",
                       self.ax_gk: "gk", self.ax_vp: "vph", self.ax_thr: "thr"}
        for ax, t in ((self.ax_ph, "1. Фазовый портрет пыли"), (self.ax_n, "2. Концентрация пыли и поле"),
                      (self.ax_st, "3. Как видит камера: n_d(x, t)"), (self.ax_W, "4. Рост волны"),
                      (self.ax_gk, "5. Инкремент γ(k)"), (self.ax_vp, "6. Скорость волны и МКС"),
                      (self.ax_thr, "7. Порог по полю")):
            ax.set_title(t, loc="left")
        self.ax_ph.tick_params(labelbottom=False)
        self.ax_n.tick_params(labelbottom=False)
        self.ax_ph.set_ylabel("v, мм/с")
        self.ax_n.set_ylabel("n_d/n_d0")
        self.ax_st.set_xlabel("координата x, мм")
        self.ax_st.set_ylabel("t − t_сейчас, с")
        self.ax_st.grid(False)
        self.ax_W.set_yscale("log")
        self.ax_W.set_ylim(1e-5, 10)
        self.ax_W.set_xlabel("время t, с")
        self.ax_W.set_ylabel("δn_d/n_d")
        self.ax_gk.set_xlabel("волновое число k, рад/мм")
        self.ax_gk.set_ylabel("γ, с⁻¹")
        self.ax_vp.set_xlabel("волновое число k, рад/мм")
        self.ax_vp.set_ylabel("v_ф, мм/с")
        self.ax_thr.set_xlabel("поле разряда E, В/см")
        self.ax_thr.set_ylabel("γ_max, с⁻¹")
        self.im_ph = self.ax_ph.imshow(np.zeros((2, 2, 3)), origin="lower", aspect="auto",
                                       interpolation="nearest")
        self.ln_vph = self.ax_ph.axhline(0, color="white", ls="--", lw=1.0)
        for x, txt, col in ((0.54, "-- скорость волны v_ф", "white"), (0.40, "■ пылинки", C["beam"]),
                            (0.32, "→ поток ионов", C["text2"])):
            fig.text(x, 0.905, txt, color=col, fontsize=8, ha="right", va="bottom", weight="bold")
        self.ln_nd, = self.ax_n.plot([], [], color=C["beam"], lw=1.3, label="n_d/n_d0")
        self.ln_E, = self.ax_n.plot([], [], color=C["field"], lw=1.0, label="E(x), норм.")
        self.ax_n.axhline(1.0, color=C["text2"], lw=0.6, ls=":")
        self.ax_n.legend(loc="upper right", fontsize=7, ncol=2, framealpha=0.6)
        self.t_n = self.ax_n.text(0.005, 0.95, "", transform=self.ax_n.transAxes, fontsize=7,
                                  color=C["text2"], va="top")
        self.im_st = self.ax_st.imshow(np.zeros((2, 2)), origin="lower", aspect="auto", cmap="gray",
                                       vmin=0.0, vmax=3.0, interpolation="nearest")
        self.ln_Am, = self.ax_W.plot([], [], color=C["main"], lw=1.4, label="главная волна")
        self.ln_Aall, = self.ax_W.plot([], [], color=C["field"], lw=1.0, label="все волны")
        self.ln_Ath, = self.ax_W.plot([], [], "--", color=C["text2"], lw=1, label="теория e^{γt}")
        self.ax_W.legend(loc="lower right", fontsize=6.3, framealpha=0.85)
        self.ln_gk0, = self.ax_gk.plot([], [], "--", color=C["text2"], lw=1.2, label="без газа")
        self.ln_gk1, = self.ax_gk.plot([], [], color=C["main"], lw=1.4, label="с газом [15–17]")
        self.pt_box, = self.ax_gk.plot([], [], "o", mfc="none", mec=C["text2"], ms=4, label="волны области")
        self.pt_meas, = self.ax_gk.plot([], [], "o", color=C["field"], ms=5, label="расчёт частиц")
        self.ax_gk.axhline(0, color=C["text2"], lw=0.8)
        self.ax_gk.axvline(PK4_MEASURED["k"] * 1e-3, color=C["beam"], lw=1.2, ls="-.", label="МКС [13]")
        self.ax_gk.legend(loc="upper right", fontsize=6.0, framealpha=0.85)
        self.ln_vp0, = self.ax_vp.plot([], [], "--", color=C["text2"], lw=1.2, label="без газа")
        self.ln_vp1, = self.ax_vp.plot([], [], color=C["main"], lw=1.4, label="с газом")
        self.ln_C, = self.ax_vp.plot([], [], ":", color=C["text2"], lw=1.0, label="C = ω_pd λ_Di [14]")
        self.pt_vp, = self.ax_vp.plot([], [], "o", color=C["field"], ms=5, label="расчёт: линейная стадия")
        self.pt_vc, = self.ax_vp.plot([], [], "*", color="white", ms=10, label="расчёт: гребни")
        lo, hi = PK4_MEASURED["v_ph"]
        kx = PK4_MEASURED["k"] * 1e-3
        self.ax_vp.plot([kx, kx], [lo * 1e3, hi * 1e3], color=C["beam"], lw=4, solid_capstyle="butt",
                        label="МКС [13]")
        self.ax_vp.legend(loc="upper right", fontsize=6.0, framealpha=0.85)
        self.ln_thr0, = self.ax_thr.plot([], [], "--", color=C["text2"], lw=1.2, label="без газа")
        self.ln_thr1, = self.ax_thr.plot([], [], color=C["main"], lw=1.4, label="с газом")
        self.pt_thr, = self.ax_thr.plot([], [], "o", color="white", ms=5, label="порог E_пор")
        self.ln_Enow = self.ax_thr.axvline(1, color=C["field"], lw=1.2, label="поле в расчёте")
        self.ax_thr.axvline(PK4["E"] / 100, color=C["beam"], lw=1.2, ls="-.", label="поле на МКС [13]")
        self.ax_thr.axvline(PK4_MEASURED["E_cr"] / 100, color=C["beam"], lw=1.0, ls=":",
                            label="порог, оценка [13]")
        self.ax_thr.axhline(0, color=C["text2"], lw=0.8)
        self.ax_thr.legend(loc="upper left", fontsize=5.8, framealpha=0.9)
        # --- таблица чисел и пояснение
        info = fig.add_axes([0.58, 0.012, 0.41, 0.35], facecolor=C["panel"])
        info.set_xticks([])
        info.set_yticks([])
        info.axvline(0.54, color=C["grid"])
        self.t_num = fig.text(0.585, 0.355, "", family="DejaVu Sans Mono", fontsize=7.0,
                              color=C["text"], va="top", linespacing=1.28)
        self.t_exh = fig.text(0.808, 0.355, "", fontsize=8.3, weight="bold", color=C["text"], va="top")
        self.t_exp = fig.text(0.808, 0.318, "", fontsize=7.3, color=C["text2"], va="top", linespacing=1.35)
        # --- управление
        p = self.params
        xl, xr, w, h = 0.08, 0.33, 0.105, 0.02
        self.s_E = ListSlider(fig, [xl, 0.212, w, h], "поле E", sorted({*PK4["E_values"], p.E}), p.E,
                              lambda v: f"{v / 100:g} В/см")
        self.s_p = ListSlider(fig, [xr, 0.212, w, h], "давление p", sorted({*PK4["p_values"], p.p}), p.p,
                              lambda v: f"{v:g} Па")
        self.s_nd = ListSlider(fig, [xl, 0.18, w, h], "n_d", sorted({*PK4["n_d_values"], p.n_d}), p.n_d,
                               lambda v: f"{sci(v, 2)} м⁻³")
        self.s_Z = ListSlider(fig, [xr, 0.18, w, h], "заряд Z_d", sorted({*PK4["Z_d_values"], p.Z_d}), p.Z_d,
                              lambda v: f"{v:g} e")
        self.s_speed = ListSlider(fig, [xl, 0.148, w, h], "скорость", [1, 2, 5, 10, 20, 40], 10,
                                  lambda v: f"{v:g} шаг/кадр")
        for s_ in (self.s_E, self.s_p, self.s_nd, self.s_Z):
            s_.s.on_changed(lambda v: setattr(self, "_dirty", True))
        ax = fig.add_axes([0.012, 0.01, 0.2, 0.09], facecolor=C["panel"])
        ax.set_title("Показ и физика", fontsize=8, loc="left", color=C["text2"], pad=2)
        self.c_opts = CheckButtons(ax, ("столкновения с газом", "пауза на стадиях"), (p.collisions, False))
        for t in self.c_opts.labels:
            t.set_color(C["text"])
            t.set_fontsize(8.3)
        self.c_opts.on_clicked(self._on_check)
        self._buttons(((0.28, 0.06, 0.085, 0.042, "Пуск / пауза", self._toggle),
                       (0.37, 0.06, 0.085, 0.042, "Заново", self.reset),
                       (0.46, 0.06, 0.085, 0.042, "Шаг", self._single_step),
                       (0.28, 0.01, 0.085, 0.042, "Сохранить PNG", self.save_png),
                       (0.37, 0.01, 0.085, 0.042, "Литература", self.open_literature),
                       (0.46, 0.01, 0.085, 0.042, "Кристалл  →", self.open_crystal)))
        self.fast = [self.im_ph, self.ln_vph, self.ln_nd, self.ln_E, self.t_n, self.im_st, self.ln_Am,
                     self.ln_Aall, self.ln_Ath, self.pt_meas, self.pt_vp, self.pt_vc, self.t_status]
        self._connect()
        self.reset()
        self._start_timer()

    # ------------------------------------------------------------------ параметры
    def _current_params(self):
        return self.params.copy(E=self.s_E.val, p=self.s_p.val, n_d=self.s_nd.val, Z_d=self.s_Z.val,
                                collisions=self.c_opts.get_status()[0])

    def _on_check(self, label):
        st = self.c_opts.get_status()
        self.autopause = st[1]
        if st[0] != self.params.collisions:
            self.reset()

    # ------------------------------------------------------------------ запуск
    def reset(self):
        self._dirty = False
        p = self.params = self._current_params()
        s = self.sim = DustPIC(p)
        self.tr = DustTracker(s)
        d = s.d
        self.stage_seen, self.meas, self.frame = 0, None, 0
        self.explain = "note" if self.explain in (None, "note") else self.explain
        self.status = "" if s.gamma_ref > 0 else "ниже порога: волны затухают"
        kw = dict(p=p.p, n_d=p.n_d, Z_d=p.Z_d)
        self.E_thr = dust_threshold(**kw)
        self.assume = dust_applicability(d, s.k_max, s.omega_ref)
        # время показа: до насыщения (δn_d/n_d ≈ 0.3 от затравки 10⁻³) и ещё вдвое дольше
        t_sat = np.log(300.0) / s.gamma_ref if s.gamma_ref > 0 else 2.0
        self.T_view = min(max(2.5 * t_sat, t_sat + 1.0), 6.0)
        # фазовый портрет и концентрация
        vph = abs(s.v_phase) * 1e3
        self.vmin, self.vmax = -1.5 * vph, 3.5 * vph
        L = s.L * 1e3
        self.im_ph.set_extent([0, L, self.vmin, self.vmax])
        self.ax_ph.set_xlim(0, L)
        self.ax_ph.set_ylim(self.vmin, self.vmax)
        self.ln_vph.set_ydata([s.v_phase * 1e3] * 2)
        self.xg = np.arange(p.ng) * s.dx * 1e3
        self.ax_n.set_ylim(-0.2, 5.0)
        # «камера»: бегущая лента за последние T_cam секунд (за это время гребень проходит
        # область ~1.5 раза); строки — моменты времени (новые сверху), столбцы — точки по x
        self.NT, self.NX = 200, 256
        self.T_cam = 1.5 * s.L / max(abs(s.v_phase), 1e-6)
        self.st = np.zeros((self.NT, self.NX))
        self.cam_t = 0.0
        self.im_st.set_data(self.st)
        self.im_st.set_extent([0, L, -self.T_cam, 0])
        self.ax_st.set_ylim(-self.T_cam, 0)
        self.ax_st.set_title(f"3. Как видит камера: n_d(x, t) за последние {self.T_cam:.2f} с", loc="left")
        # рост волны
        self.ax_W.set_xlim(0, self.T_view)
        self.th_anchor = None
        # γ(k), v_ф(k): теория с газом и без него при тех же E, p, n_d, Z_d
        d1, d0 = dust_plasma(p.p, p.E, p.n_d, p.Z_d, True), dust_plasma(p.p, p.E, p.n_d, p.Z_d, False)
        k0 = dust_most_unstable(d0)[0]
        kk = np.linspace(0.02, 1.6, 300) * k0
        w1, w0 = dust_omega(kk, d1), dust_omega(kk, d0)
        self.ln_gk1.set_data(kk * 1e-3, w1.imag)
        self.ln_gk0.set_data(kk * 1e-3, w0.imag)
        km = s.k_modes[1:s.m_store + 1]
        self.pt_box.set_data(km * 1e-3, s.gamma_modes_th)
        self.pt_meas.set_data([], [])
        top = max(w0.imag.max(), w1.imag.max(), 1.0)
        self.ax_gk.set_xlim(0, kk[-1] * 1e-3)
        self.ax_gk.set_ylim(-0.6 * top, 1.3 * top)
        self.ln_vp1.set_data(kk * 1e-3, w1.real / kk * 1e3)
        self.ln_vp0.set_data(kk * 1e-3, w0.real / kk * 1e3)
        self.ln_C.set_data([0, kk[-1] * 1e-3], [d1["C_RSY"] * 1e3] * 2)
        self.pt_vp.set_data([], [])
        self.pt_vc.set_data([], [])
        self.ax_vp.set_xlim(0, kk[-1] * 1e-3)
        self.ax_vp.set_ylim(0, max(1.6 * PK4_MEASURED["v_ph"][1] * 1e3, 1.3 * np.nanmax(w0.real / kk) * 1e3))
        # порог: γ_max(E)
        Es = np.linspace(0.1, 4.5, 45) * 100
        g1 = [dust_most_unstable(dust_plasma(E=E, collisions=True, **kw), n=400)[1] for E in Es]
        g0 = [dust_most_unstable(dust_plasma(E=E, collisions=False, **kw), n=400)[1] for E in Es]
        self.ln_thr1.set_data(Es / 100, g1)
        self.ln_thr0.set_data(Es / 100, g0)
        self.pt_thr.set_data([self.E_thr / 100] if np.isfinite(self.E_thr) else [], [0.0] if np.isfinite(self.E_thr) else [])
        self.ln_Enow.set_xdata([p.E / 100] * 2)
        self.ax_thr.set_xlim(0, 4.5)
        self.ax_thr.set_ylim(min(min(g1), -0.1 * max(g0)), 1.15 * max(g0))
        # подзаголовок
        self.t_sub.set_text(
            f"Неон {p.p:g} Па · E = {p.E / 100:g} В/см · n_e = {sci(d['n_e'], 3)} м⁻³, T_e = {d['T_e'] / EV_K:.2f} эВ, "
            f"T_i = {d['T_i'] / EV_K:.3f} эВ · пыль: d = {d['d'] * 1e6:.2f} мкм, m_d = {sci(d['m_d'], 2)} кг, "
            f"Z_d = {p.Z_d:g}, n_d = {sci(p.n_d, 2)} м⁻³ · f_pd = {fmt(d['w_pd'] / 2 / np.pi, 'Гц')} · "
            f"λ_Di = {fmt(d['lambda_Di'], 'м')} · область L = {fmt(s.L, 'м')} · {s.N} макрочастиц · "
            f"Δt = {fmt(s.dt, 'с')} · газ {'учтён' if p.collisions else 'не учтён'}")
        self.update_artists(full=True)
        self.fig.canvas.draw_idle()

    # ------------------------------------------------------------------ кадр
    def tick(self):
        if self._dirty or not self.plt.fignum_exists(self.fig.number):
            return
        if self.running:
            self.sim.step(int(self.s_speed.val))
            st = self.tr.update()
            if st != self.stage_seen:
                self.stage_seen = st
                if self.explain != "note" or st >= 2:
                    self.explain = None
                if self.autopause:
                    self.running = False
                    self.status = "пауза: новая стадия (пробел — дальше)"
            if self.sim.t > self.T_view:                   # ось времени кончилась — расширяем
                self.T_view *= 1.5
                self.ax_W.set_xlim(0, self.T_view)
                self.fig.canvas.draw_idle()
            self.frame += 1
            texts = self.frame % 5 == 0
            self.update_artists(full=self.frame % 2 == 0, texts=texts)
            self.redraw(texts=texts)

    def _phase_image(self, nx=520, nv=200):
        s = self.sim
        img = np.empty((nv, nx, 3))
        img[:] = (0.137, 0.137, 0.133)
        ix = (s.x / s.L * nx).astype(int)
        iv = ((s.v * 1e3 - self.vmin) / (self.vmax - self.vmin) * nv).astype(int)
        ok = (iv >= 0) & (iv < nv) & (ix >= 0) & (ix < nx)
        hcount = np.bincount(iv[ok] * nx + ix[ok], minlength=nx * nv).reshape(nv, nx)
        a = np.sqrt(np.minimum(hcount * (nx * nv) / (s.N * 25.0), 1.0))[..., None]
        rgb = np.array([int(COLORS["beam"][i:i + 2], 16) / 255 for i in (1, 3, 5)])
        img += a * (rgb - img) * 0.95
        return (img * 255).astype(np.uint8)

    def update_artists(self, full=True, texts=True):
        s, tr = self.sim, self.tr
        n_rel = s.density()
        self.im_ph.set_data(self._phase_image())
        Emax = np.abs(s.E).max()
        self.ln_nd.set_data(self.xg, n_rel)
        self.ln_E.set_data(self.xg, s.E / max(Emax, 1e-300))
        self.t_n.set_text(f"max n_d/n_d0 = {n_rel.max():.2f}   max|E| = {fmt(Emax, 'В/м')}   "
                          f"гребней: {s.crests()}")
        self.t_status.set_text(("▶ идёт" if self.running else "‖ пауза") + f"   t = {fmt(s.t, 'с')}"
                               + f"   стадия {tr.stage + 1} из {tr.n_stages}"
                               + (f"   · {self.status}" if self.status else ""))
        dt_row = self.T_cam / self.NT                  # «камера»: сдвигаем ленту на новые строки
        new = min(int((s.t - self.cam_t) / dt_row), self.NT)
        if new > 0:
            prof = np.interp((np.arange(self.NX) + 0.5) * s.p.ng / self.NX, np.arange(s.p.ng), n_rel)
            self.st = np.roll(self.st, -new, axis=0)
            self.st[-new:] = prof
            self.cam_t += new * dt_row
            self.im_st.set_data(self.st)
        if not full:
            return
        n = s.h_n
        if n > 1:
            dd = max(1, n // 1500)
            t = s.h_t[:n:dd]
            self.ln_Am.set_data(t, np.abs(s.h_dk[:n:dd, s.m_main - 1]))
            self.ln_Aall.set_data(t, np.sqrt(0.5 * np.sum(np.abs(s.h_dk[:n:dd]) ** 2, axis=1)))
            if self.th_anchor is None and tr.stage >= 1:
                self.th_anchor = (s.t, s.main_amplitude())
            if self.th_anchor is not None:
                tt = np.linspace(0, self.T_view, 50)
                self.ln_Ath.set_data(tt, self.th_anchor[1] * np.exp(s.gamma_ref * (tt - self.th_anchor[0])))
        if tr.stage >= 2 and self.meas is None:
            self.meas = dust_measure_modes(s, tr)
            self.pt_meas.set_data([r["k"] * 1e-3 for r in self.meas], [r["g"] for r in self.meas])
            self.pt_vp.set_data([r["k"] * 1e-3 for r in self.meas], [r["w"] / r["k"] * 1e3 for r in self.meas])
        if tr.v_crest is not None and tr.stage >= 2:       # гребни: k по их числу в области
            self.pt_vc.set_data([2 * np.pi * max(s.crests(), 1) / s.L * 1e-3], [tr.v_crest * 1e3])
        if not texts:
            return
        self.t_num.set_text(self.numbers())
        head, body = self.explanation()
        self.t_exh.set_text("\n".join(textwrap.wrap(head, 36)[:1]))
        self.t_exp.set_text("\n".join(textwrap.wrap(body, 47)[:19]))

    def numbers(self):
        """Таблица: теория, расчёт частиц и измерения на МКС [13]."""
        s, tr, d = self.sim, self.tr, self.sim.d
        k_iss = PK4_MEASURED["k"]
        w_iss = complex(dust_omega(k_iss, d))
        lo, hi = PK4_MEASURED["v_ph"]
        thr = "нет" if self.E_thr == 0 else (f"{self.E_thr / 100:.2f} В/см" if np.isfinite(self.E_thr) else "> 50 В/см")
        L = [f"ПЛАЗМА  u_i = {d['u_i']:.0f} м/с = {d['u_i'] / d['v_Ti']:.2f}·v_Ti  f_pd = {d['w_pd'] / 2 / np.pi:.1f} Гц",
             f"  ν_in = {sci(d['nu_in'], 2)} с⁻¹   трение пыли ν_dn = {d['nu_dn']:.0f} с⁻¹",
             f"ТЕОРИЯ  λ = {fmt(2 * np.pi / s.k_modes[s.m_main], 'м')}  f = {s.omega_ref / 2 / np.pi:.1f} Гц"
             f"  γ = {s.gamma_ref:.1f} с⁻¹",
             f"  v_ф = {s.v_phase * 1e3:.1f} мм/с   порог E_пор = {thr}",
             f"СЧЁТ  t = {s.t:.2f} с"]
        if tr.gamma_meas is not None and s.gamma_ref > 0:
            L.append(f"  γ = {tr.gamma_meas:.1f} с⁻¹ ({(tr.gamma_meas / s.gamma_ref - 1) * 100:+.1f} %)"
                     f"  ω = {tr.omega_meas:.1f} с⁻¹ ({(tr.omega_meas / s.omega_ref - 1) * 100:+.1f} %)")
        else:
            L.append("  γ: ждём конца затравки" if s.gamma_ref > 0 else "  волны не растут")
        if tr.sat is not None:
            L.append(f"  насыщение δn_d/n_d = {tr.sat['A']:.2f} при t = {tr.sat['t']:.2f} с")
        vc = f"{tr.v_crest * 1e3:5.1f} мм/с" if (tr.v_crest is not None and tr.stage >= 2) else "    — мм/с"
        L += ["СРАВНЕНИЕ С МКС [13]      модель      МКС",
              f"  v_ф линейной волны   {w_iss.real / k_iss * 1e3:5.1f} мм/с  {lo * 1e3:.0f}–{hi * 1e3:.0f} мм/с",
              "    (теория, k = 3.9 рад/мм — как на МКС)",
              f"  скорость гребней     {vc}  {lo * 1e3:.0f}–{hi * 1e3:.0f} мм/с",
              f"  трение ν_dn          {d['nu_dn']:5.0f} с⁻¹   {PK4_MEASURED['nu_dn']:.0f} с⁻¹",
              f"  порог по полю        {thr:>9s}  ≈{PK4_MEASURED['E_cr'] / 100:.1f} В/см*",
              "  * оценка авторов [13] по простой формуле",
              "ДОПУЩЕНИЯ  (✓ выполнено, ! помнить, × нет)"]
        rows = dust_applicability(d, s.k_max, s.omega_ref, s.potential_max())
        items = [f"{st} {name} = {val}" for name, val, st, _ in rows]
        for j in range(0, len(items), 2):
            L.append("  " + "   ".join(items[j:j + 2]))
        return "\n".join(L)

    def explanation(self):
        if self.explain == "note":
            return DUST_NOTE
        if self.explain in DUST_PANEL_TEXT:
            return DUST_PANEL_TEXT[self.explain]
        s, tr = self.sim, self.tr
        head, body = DUST_STAGE_TEXT[tr.stage]
        sat = tr.sat or {}
        kw = dict(ui=f"{s.d['u_i']:.0f} м/с", g=f"{s.gamma_ref:.1f} с⁻¹",
                  gm=f"{tr.gamma_meas:.1f} с⁻¹" if tr.gamma_meas is not None else "(измеряется)",
                  vph=f"{s.v_phase * 1e3:.1f} мм/с", nu=f"{s.d['nu_dn']:.0f} с⁻¹",
                  nmax=f"{s.density().max():.1f}", As=f"{sat.get('A', 0.0):.2f}",
                  ts=f"{sat.get('t', 0.0):.2f} с", vmax=f"{np.abs(s.v).max() * 1e3:.0f} мм/с",
                  c0=f"{tr.crests0}", c=f"{s.crests()}",
                  vc=f"{tr.v_crest * 1e3:.0f} мм/с" if tr.v_crest is not None else "(измеряется)")
        return head, body.format(**kw)


# =============================================================================
# 8. ПЛАЗМЕННЫЙ КРИСТАЛЛ И ЕГО ПЛАВЛЕНИЕ ВОЛНАМИ (ОПЫТЫ PKE-NEFEDOV, PK-3 PLUS, PK-4 НА МКС)
#
#    Что показывают репортаж и книга [19]. В невесомости пылинки висят в объёме разряда
#    и сами выстраиваются в объёмный «плазменный кристалл» [20, 23, 32]; в нём находили
#    решётки ГЦК и ГПУ [24, 32]. При низком давлении или сильном поле по облаку бегут
#    волны, и порядок теряется [21, 24]. Кристалл предсказал Икэдзи [34], в лаборатории
#    его впервые получили в 1994 г. [35]. Обзор всей темы — Фортов и др. [10, 22].
#
#    Почему кристалл. Пылинки отталкиваются по закону Юкавы — это кулоновская сила,
#    экранированная ионами и электронами. Тот же отклик плазмы, что в разделе 7, при
#    u_i = 0 равен ε_s(k) = 1 + 1/(k²λ_D²); в координатах это
#        U(r) = (Z_d e)²/(4πε₀ r)·exp(−r/λ_D),   1/λ_D² = 1/λ_De² + 1/λ_Di²  [10, 22].
#    Порядок задают два числа [22, 25]: κ = Δ/λ_D и Γ = (Z_d e)²/(4πε₀ Δ k_B T_d),
#    где Δ = n_d^(−1/3), T_d — температура хаотического движения пыли. Критерий
#    Ваулиной и Храпака [25, 33]: кристалл при Γ* = Γ·(1 + κ + κ²/2)·e^(−κ) > 106. Он
#    совпадает с расчётами Хамагучи и др. [26] лучше 4 % (test_yukawa_melting_line).
#    Для PK-4 [13] при T_d = 300 К: κ = 3.4, Γ = 1250, Γ* = 420, то есть в 4 раза выше
#    порога. Без волн пыль была бы кристаллом; он расплавился бы при T_d ≈ 1200 К.
#
#    Почему «не увидишь на Земле». Вес пылинки m_d·g = 3.0·10⁻¹³ Н в 3.6 раза больше
#    силы поля разряда |q|E при 2.4 В/см. На Земле облако упало бы на стенку трубки;
#    в лаборатории его держит сильное поле у электрода, и кристалл получается почти
#    плоским [35]. На МКС сила тяжести в ~10⁶ раз меньше — кристалл объёмный [20, 32].
#
#    Модель — та же схема, что в разделах 4 и 7, но пылинки берутся по одной:
#      • каждая пылинка — настоящая частица, а не макрочастица: N = 1404 в периодическом
#        ящике 3.1 × 3.8 × 1.2 мм, концентрация как в PK-4 [13];
#      • сила между пылинками — Юкава, суммируется по парам до r_c = 7λ_D. Это метод P³M
#        [30]: вблизи — «частица–частица», вдали — «частица–сетка». Хвост силы за r_c
#        меньше 1 % и обрезан плавно: f(r) − f(r_c);
#      • дрейф ионов — та же сетка и БПФ, что в разделах 4 и 7, но берётся только
#        поправка к отклику ионов из-за их потока:
#            E_k = ρ_k/(ik ε₀)·[1/ε_п(k) − 1/ε_s(k)]   (ρ_k — заряд пыли, ε_п — раздел 7).
#        Учитываются волны вдоль потока ионов (k ∥ x, как в PK-4 [13]), косые — нет;
#      • трение о газ ν_dn (Эпштейн [15]) и случайные толчки атомов газа: уравнение
#        Ланжевена. Сила толчков задана флуктуационно-диссипационной теоремой, так что пыль
#        без волн остывает ровно до температуры газа. Схема — «чехарда» раздела 7 с толчками
#        (Грёнбек-Йенсен и Фараго [31]):
#          v^{n+½} = [(1 − νΔt/2)·v^{n−½} + (F/m)Δt + √(2ν k_B T Δt/m)·ξ]/(1 + νΔt/2),
#        где ξ — случайное число с нормальным распределением N(0, 1).
#
#    Теория волн в кристалле — наше расширение формулы раздела 7. Пылинку в решётке
#    возвращают на место соседи, поэтому пыль — не газ. Продольная решёточная волна
#    вдоль x имеет частоту (сумма по парам той же решётки, f(r) — сила Юкавы)
#        Ω_L²(k) = −(1/(m_d N))·Σ_{i≠j} K_xx(r_ij)·[1 − cos k x_ij],
#        K = f′(r)·r̂r̂ + (f/r)·(1 − r̂r̂).
#    Поток ионов добавляет к ней то же, что в разделе 7, и уравнение волны принимает вид
#        ω(ω + iν_dn) = Ω_L²(k) + ω_pd²·[1/ε_п(k) − 1/ε_s(k)].
#    Для «газа пыли» Ω_L² = ω_pd²/ε_s(k), и это ровно уравнение раздела 7. В кристалле Ω_L
#    на 22–34 % ниже: сильная связь уменьшает скорость звука [36, 37]. Поэтому волна
#    в кристалле растёт быстрее (γ_max = 21 вместо 13 с⁻¹ при 2.4 В/см) и она короче
#    (k = 8 вместо 6.4 рад/мм).
#
#    Что получается (эксперимент E9 и test_crystal_*):
#      • без потока ионов пыль остывает о газ ровно до 300 К, кристалл ГЦК или ГПУ стоит.
#        Если нагревать газ, при 0.84 T_пл кристалл стоит, при 1.7 T_пл и выше плавится
#        целиком (T_пл = 1190 К по [25]); идеальную решётку без дефектов можно немного
#        перегреть — при 1.26 T_пл плавится лишь часть пылинок;
#      • ниже порога (1 В/см) волны затухают, кристалл стоит;
#      • при 2.4 В/см волна вырастает из теплового шума. Частота совпадает с теорией
#        кристалла до 2 %, инкремент — 22 ± 3 с⁻¹ против 21 по теории (среднее по 6 расчётам
#        с разными толчками газа); по теории «газа пыли» было бы 13 с⁻¹;
#      • когда δn_d/n_d ~ 0.3, кристалл плавится (t ≈ 0.3 с): хаотическое движение нагревает
#        пыль до T_d ~ 2·10⁴ К, Γ* падает до ~6 — получается жидкость с волнами;
#      • при 1.5 В/см — между порогами кристалла (1.31 В/см) и «газа пыли» (1.68 В/см) —
#        теория раздела 7 волн не даёт, а в кристалле волна медленно растёт, и он плавится
#        через ~4 с. Это предсказание модели: кристалл менее устойчив к потоку ионов, чем
#        «газ пыли». Авторы PK-4 оценили порог в 1.5 В/см [13];
#      • структуру определяем так же, как в опытах на МКС [24, 27]: параметры порядка
#        q4, q6 [28] по 12 соседям и число «кристаллических» связей [29]. Пылинка
#        относится к ГЦК, ГПУ или жидкости.
#    Чего модель не повторяет:
#      • «войд» — пустоту в центре облака; для него нужны радиальная структура разряда
#        и сила ионного увлечения [22];
#      • цепочки пылинок — для них нужен ионный след за пылинкой, то есть косые k;
#      • саму кристаллизацию из жидкости: в газе пылинка смещается на Δ за время
#        Δ²/D ≈ 10–30 с (D = k_BT/(m_d ν_dn)) — это десятки минут счёта, поэтому начинаем
#        с готового кристалла;
#      • «сверхкоагуляцию» — эффект Батурина [32].
# =============================================================================
T_GAS = 300.0                    # температура газа и пыли без волн, К (как в PK4)
G_EARTH = 9.81                   # ускорение свободного падения, м/с²
GAMMA_STAR_MELT = 106.0          # Γ* при плавлении, критерий Ваулиной–Храпака [25]
HAMAGUCHI_MELT = ((1.0, 217.4), (2.0, 440.1), (3.0, 1185.0))   # (κ_a, Γ_m) по [26], a — радиус
                                 # Вигнера–Зейтца; для проверки критерия [25]
CRYSTAL_RC = 7.0                 # радиус обрезания силы Юкавы, в λ_D
CRYSTAL_SKIN = 0.15              # запас списка соседей (список Верле), в λ_D
CRYSTAL_K_FLAT, CRYSTAL_K_CUT = 16e3, 26e3   # сетка учитывает поток ионов для k < 16 рад/мм,
                                 # дальше плавно до нуля к 26 рад/мм (λ < Δ — это уже не волна)
LATTICE_Q = {"ГЦК": (0.191, 0.575), "ГПУ": (0.097, 0.485)}   # (q4, q6) идеальных решёток
                                 # по 12 соседям [27, 28]; проверено в test_crystal_lattice_order
SOLID_BOND, SOLID_MIN = 0.7, 7   # «кристаллическая» связь: q6·q6 соседей > 0.7; пылинка
                                 # кристаллическая, если таких связей ≥ 7 из 12 [29]
STRUCT_NAMES = ("ГЦК", "ГПУ", "искажённая решётка", "жидкость")


def yukawa_coupling(n_d, Z_d, lam, T):
    """Параметры сильной связи [22, 25]: Δ = n_d^(−1/3), κ = Δ/λ_D,
    Γ = (Z_d e)²/(4πε₀ Δ k_B T), Γ* = Γ(1 + κ + κ²/2)e^(−κ). Кристалл — при Γ* > 106."""
    D = n_d ** (-1.0 / 3.0)
    kap = D / lam
    G = (Z_d * E_CHARGE) ** 2 / (4 * np.pi * EPS0 * D * K_B * T)
    return dict(Delta=D, kappa=kap, Gamma=G, Gamma_star=G * (1 + kap + 0.5 * kap * kap) * np.exp(-kap))


def melting_gamma(kappa):
    """Γ на линии плавления при данном κ = Δ/λ_D (критерий [25])."""
    k = np.asarray(kappa, dtype=float)
    return GAMMA_STAR_MELT * np.exp(k) / (1 + k + 0.5 * k * k)


def close_packed_lattice(n_d, nx, ny, nl, kind="ГЦК"):
    """Плотноупакованные слои (как плоскости (111) ГЦК) в плоскости x–y, уложенные по z:
    ABCABC… — ГЦК, ABAB… — ГПУ. Ряд ближайших соседей идёт вдоль x (вдоль потока ионов).
    Возвращает (координаты (N, 3), размеры ящика (3,)); концентрация ровно n_d."""
    a = (4.0 / n_d) ** (1.0 / 3.0) / np.sqrt(2.0)      # расстояние до ближайшего соседа
    dz = a * np.sqrt(2.0 / 3.0)                         # расстояние между слоями
    order = "ABC" if kind == "ГЦК" else "AB"
    shift = {"A": (0.0, 0.0), "B": (0.5 * a, a / (2 * np.sqrt(3))), "C": (a, a / np.sqrt(3))}
    i, j = np.meshgrid(np.arange(nx), np.arange(ny), indexing="ij")
    cell = np.concatenate([np.c_[i.ravel() + u, (j.ravel() + v) * np.sqrt(3)] for u, v in ((0, 0), (0.5, 0.5))])
    pts = []
    for l in range(nl):
        sx, sy = shift[order[l % len(order)]]
        pts.append(np.c_[cell[:, 0] * a + sx, cell[:, 1] * a + sy, np.full(len(cell), (l + 0.5) * dz)])
    L = np.array([nx * a, ny * a * np.sqrt(3), nl * dz])
    return np.concatenate(pts) % L, L


def _wrap(x, L):
    """Координаты в ящик [0, L) (с защитой от x % L == L из-за округления)."""
    x %= L
    np.subtract(x, L, out=x, where=x >= L)
    return x


def bond_order(x, L, nb=12):
    """Структура вокруг каждой пылинки по 12 ближайшим соседям: параметры порядка
    Стейнхардта q4, q6 [28] (как в анализе опытов на МКС [24, 27]) и число «кристаллических»
    связей ten Wolde–Frenkel [29]: связь i–j кристаллическая, если нормированные векторы
    q6m(i) и q6m(j) сонаправлены (скалярное произведение > 0.7). → (q4, q6, n_связей)."""
    from scipy.spatial import cKDTree
    from scipy.special import lpmv
    xs = _wrap(x.copy(), L)
    _, idx = cKDTree(xs, boxsize=L).query(xs, k=nb + 1)
    nbr = idx[:, 1:]
    vec = xs[nbr] - xs[:, None, :]
    vec -= L * np.round(vec / L)
    r = np.sqrt(np.einsum("ijk,ijk->ij", vec, vec))
    ct, phi = vec[..., 2] / r, np.arctan2(vec[..., 1], vec[..., 0])
    res = {}
    for l in (4, 6):
        Q = np.empty((len(xs), l + 1), dtype=complex)
        for m in range(l + 1):          # Y_l,−m = (−1)^m·conj(Y_lm): достаточно m ≥ 0
            norm = math.sqrt((2 * l + 1) / (4 * math.pi) * math.factorial(l - m) / math.factorial(l + m))
            Q[:, m] = (norm * lpmv(m, l, ct) * np.exp(1j * m * phi)).mean(axis=1)
        w = np.r_[1.0, np.full(l, 2.0)]
        s2 = (np.abs(Q) ** 2 * w).sum(axis=1)
        res[l] = (Q, w, s2, np.sqrt(4 * math.pi / (2 * l + 1) * s2))
    Q, w, s2, q6 = res[6]
    S = (np.real(Q[:, None, :] * np.conj(Q[nbr])) * w).sum(axis=2) / np.sqrt(s2[:, None] * s2[nbr])
    return res[4][3], q6, (S > SOLID_BOND).sum(axis=1)


def classify_structure(q4, q6, n_solid):
    """0 — ГЦК, 1 — ГПУ, 2 — искажённая решётка, 3 — жидкость: кристаллические пылинки
    (≥ 7 связей [29]) относятся к ближайшей идеальной решётке на плоскости (q4, q6) [27]."""
    lab = np.full(q4.shape, 3)
    solid = n_solid >= SOLID_MIN
    d = np.array([np.hypot(q4 - a, q6 - b) for a, b in LATTICE_Q.values()])
    near = np.argmin(d, axis=0)
    lab[solid] = np.where(d.min(axis=0)[solid] < 0.07, near[solid], 2)
    return lab


class CrystalParams:
    """Параметры расчёта плазменного кристалла (все в СИ)."""

    def __init__(self, p=40.0, E=240.0, Z_d=2200.0, n_d=1.0e11, lattice="ГЦК", nx=13, ny=9, nl=6,
                 dt_wpd=0.1, ng=128, rng_seed=1, T_gas=T_GAS, ion_flow=True):
        self.p, self.E, self.Z_d, self.n_d = p, E, Z_d, n_d    # давление, поле, заряд, концентрация
        self.T_gas = T_gas          # температура газа (толчков), К; выше 300 К — проверка плавления
        self.ion_flow = ion_flow    # False — без потока ионов: только Юкава, трение и толчки
        self.lattice = lattice      # начальная решётка: "ГЦК" или "ГПУ"
        self.nx, self.ny, self.nl = nx, ny, nl   # ящик: nx соседей вдоль x, ny рядов, nl слоёв
        self.dt_wpd = dt_wpd        # шаг по времени в долях 1/ω_pd
        self.ng = ng                # узлов сетки вдоль x (для поправки от потока ионов)
        self.rng_seed = rng_seed    # зерно генератора случайных толчков

    def copy(self, **kw):
        q = CrystalParams(**self.__dict__)
        q.__dict__.update(kw)
        return q


class CrystalMD:
    """Пылинки по одной: сила Юкавы по парам + поправка от потока ионов на сетке (P³M [30])
    + трение и толчки газа (Ланжевен [31])."""

    def __init__(self, p: CrystalParams):
        self.p = p
        self.rng = np.random.default_rng(p.rng_seed)
        self.x, self.L = close_packed_lattice(p.n_d, p.nx, p.ny, p.nl, p.lattice)
        self.x_lat = self.x.copy()                    # идеальная решётка — для теории Ω_L(k)
        self.N = len(self.x)
        self.n0 = self.N / np.prod(self.L)            # = n_d
        self.ng = p.ng
        self.dx = self.L[0] / p.ng
        self.k_modes = 2 * np.pi * np.arange(p.ng // 2 + 1) / self.L[0]
        self.m_store = 12                             # волны 1…12: λ от L до L/12 ≈ 1.2Δ
        self.t = 0.0
        self.step_count = 0
        self.set_plasma(p.E, p.p, p.Z_d, first=True)
        self.v = self.rng.standard_normal((self.N, 3)) * np.sqrt(K_B * p.T_gas / self.m)
        self.v -= self.v.mean(axis=0)
        self._build()
        self.F = self._forces()
        cap = 4096
        self.h_n = 0
        self.h_t, self.h_T = np.zeros(cap), np.zeros(cap)
        self.h_dk = np.zeros((cap, self.m_store), dtype=complex)
        self.s_t, self.s_frac = [], []                # история структуры (считается реже)
        self.structure()

    # ---------------------------------------------------------------- плазма
    def set_plasma(self, E, p, Z_d, first=False):
        """Параметры разряда можно менять на ходу (как космонавт меняет режим на МКС):
        пылинки остаются на месте, пересчитываются силы, отклик ионов и теория."""
        self.p = self.p.copy(E=E, p=p, Z_d=Z_d)
        d = self.d = dust_plasma(p=p, E=E, n_d=self.p.n_d, Z_d=Z_d)
        self.q, self.m = -Z_d * E_CHARGE, d["m_d"]
        self.w_pd, self.nu = d["w_pd"], d["nu_dn"]
        self.lam = 1.0 / np.sqrt(d["lambda_De"] ** -2 + d["lambda_Di"] ** -2)   # λ_D
        self.C = self.q ** 2 / (4 * np.pi * EPS0)
        skin = CRYSTAL_SKIN * self.lam
        self.rc = min(CRYSTAL_RC * self.lam, 0.49 * self.L.min() - skin)
        self.skin = skin
        s = self.rc / self.lam
        self.Fc = self.C * np.exp(-s) * (1 + s) / self.rc ** 2          # f(r_c): сдвиг силы
        self.dt = self.p.dt_wpd / self.w_pd
        h = self.nu * self.dt
        self._a, self._b = (1 - 0.5 * h) / (1 + 0.5 * h), 1.0 / (1 + 0.5 * h)
        self._kick = np.sqrt(2 * self.nu * K_B * self.p.T_gas * self.dt / self.m)
        k = self.k_modes.copy()
        k[0] = 1.0
        eps_s = 1.0 + 1.0 / (k * self.lam) ** 2
        flat, cut = CRYSTAL_K_FLAT, CRYSTAL_K_CUT
        filt = np.where(k < flat, 1.0, np.where(k < cut, np.cos(0.5 * np.pi * (k - flat) / (cut - flat)) ** 2, 0.0))
        self._green = filt * (1.0 / dust_plasma_response(k, d) - 1.0 / eps_s) / (1j * k * EPS0)
        self._green[0] = 0.0
        if not self.p.ion_flow:
            self._green[:] = 0.0
        self._filt_diag = np.cos(0.5 * self.k_modes * self.dx) ** 16 * (self.k_modes < cut)
        self.coupling = yukawa_coupling(self.p.n_d, Z_d, self.lam, T_GAS)
        self.T_melt = T_GAS * self.coupling["Gamma_star"] / GAMMA_STAR_MELT   # T_d при Γ* = 106
        self._lattice_pairs()
        km = self.k_modes[1:self.m_store + 1]
        w = self.crystal_omega(km)
        self.omega_modes_th, self.gamma_modes_th = w.real, w.imag
        self.m_main = int(np.argmax(self.gamma_modes_th)) + 1
        self.gamma_ref = float(self.gamma_modes_th[self.m_main - 1])
        self.omega_ref = float(self.omega_modes_th[self.m_main - 1])
        if not first:
            self._build()
            self.F = self._forces()

    def _lattice_pairs(self):
        """Пары идеальной решётки ближе r_c: из них сумма для частоты Ω_L(k)."""
        from scipy.spatial import cKDTree
        P = cKDTree(self.x_lat, boxsize=self.L).query_pairs(self.rc, output_type="ndarray")
        dr = self.x_lat[P[:, 0]] - self.x_lat[P[:, 1]]
        dr -= self.L * np.round(dr / self.L)
        r = np.sqrt(np.einsum("ij,ij->i", dr, dr))
        s = r / self.lam
        f = self.C * np.exp(-s) * (1 + s) / r ** 2 - self.Fc           # сила, Н
        fp = -self.C * np.exp(-s) * (s * s + 2 * s + 2) / r ** 3        # её производная f′(r)
        c2 = (dr[:, 0] / r) ** 2
        self._lat_Kxx, self._lat_dx = fp * c2 + f / r * (1 - c2), dr[:, 0]

    def lattice_omega2(self, k):
        """Ω_L²(k) продольной решёточной волны вдоль x, рад²/с² (формула в начале раздела)."""
        k = np.atleast_1d(np.asarray(k, dtype=float))
        return np.array([-2.0 / (self.m * self.N) * np.sum(self._lat_Kxx * (1 - np.cos(kk * self._lat_dx)))
                         for kk in k])

    def crystal_omega(self, k, d=None):
        """Корень ω(ω + iν) = Ω_L² + ω_pd²[1/ε_п − 1/ε_s] — волна в кристалле, рад/с."""
        d = d or self.d
        k = np.atleast_1d(np.asarray(k, dtype=float))
        flow = 1.0 if self.p.ion_flow else 0.0
        W = self.lattice_omega2(k) + flow * d["w_pd"] ** 2 * (1 / dust_plasma_response(k, d) - 1 / (1 + 1 / (k * self.lam) ** 2))
        return -0.5j * d["nu_dn"] + np.sqrt(W - 0.25 * d["nu_dn"] ** 2 + 0j)

    def crystal_threshold(self):
        """Порог по полю для волн в кристалле (γ_max = 0), В/м."""
        from scipy.optimize import brentq
        kk = np.linspace(0.3, 30.0, 120) * 1e3

        def g(E):
            return float(self.crystal_omega(kk, dust_plasma(p=self.p.p, E=E, n_d=self.p.n_d, Z_d=self.p.Z_d)).imag.max())
        lo, hi = 1.0, 2000.0
        if g(lo) > 0:
            return 0.0
        return brentq(g, lo, hi, xtol=0.5) if g(hi) > 0 else np.inf

    # ---------------------------------------------------------------- силы
    def _build(self):
        """Список пар ближе r_c + запас (список Верле): пересобирается, только когда
        какая-то пылинка сместилась больше чем на половину запаса."""
        from scipy.spatial import cKDTree
        self.x = _wrap(self.x, self.L)
        self._x_build = self.x.copy()
        P = cKDTree(self.x, boxsize=self.L).query_pairs(self.rc + self.skin, output_type="ndarray")
        self._pi, self._pj = P[:, 0], P[:, 1]

    def _pair_forces(self):
        """Сила Юкавы по парам [10, 22]: f(r) = C·e^(−r/λ)(1 + r/λ)/r² − f(r_c), C = q²/(4πε₀)."""
        dr = self.x[self._pi] - self.x[self._pj]
        dr -= self.L * np.round(dr / self.L)
        r2 = np.einsum("ij,ij->i", dr, dr)
        r = np.sqrt(r2)
        s = r / self.lam
        f = np.where(r < self.rc, (self.C * np.exp(-s) * (1 + s) / r2 - self.Fc) / r, 0.0)
        fv = dr * f[:, None]
        F = np.empty_like(self.x)
        for c in range(3):
            F[:, c] = np.bincount(self._pi, fv[:, c], self.N) - np.bincount(self._pj, fv[:, c], self.N)
        return F

    def _mesh_force(self):
        """Поправка от потока ионов [30]: концентрация пыли вдоль x методом CIC (раздел 4),
        E_k = ρ_k/(ikε₀)·[1/ε_п − 1/ε_s], поле в точке пылинки теми же весами. Средняя сила
        (перенос импульса облаку в целом) убирается: смотрим в системе облака, как в [13]."""
        xi = self.x[:, 0] * (1.0 / self.dx)
        i = xi.astype(np.int64)
        np.minimum(i, self.ng - 1, out=i)
        f = xi - i
        c = np.bincount(i, 1.0 - f, self.ng + 1) + np.bincount(i + 1, f, self.ng + 1)
        c[0] += c[self.ng]
        self.n_grid = c[:self.ng] / (self.dx * self.L[1] * self.L[2])      # n_d в узлах, м⁻³
        self.dn = np.fft.rfft(self.n_grid / self.n0 - 1.0)
        self.Ek = self.q * self.n0 * self.dn * self._green
        self.E = np.fft.irfft(self.Ek, self.ng)                            # поле волны, В/м
        Ee = np.append(self.E, self.E[0])
        Fx = self.q * (Ee[i] + f * (Ee[i + 1] - Ee[i]))
        return Fx - Fx.mean()

    def _forces(self):
        F = self._pair_forces()
        F[:, 0] += self._mesh_force()
        return F

    # ---------------------------------------------------------------- шаг
    def step(self, n=1):
        """n шагов «чехарды» с трением и толчками газа [31]."""
        dt = self.dt
        for _ in range(n):
            self._record()
            self.v *= self._a
            self.v += self._b * (self.F * (dt / self.m) + self._kick * self.rng.standard_normal(self.v.shape))
            self.x += self.v * dt
            d = self.x - self._x_build
            d -= self.L * np.round(d / self.L)
            if np.einsum("ij,ij->i", d, d).max() > (0.5 * self.skin) ** 2:
                self._build()
            else:
                _wrap(self.x, self.L)
            self.F = self._forces()
            self.t += dt
            self.step_count += 1

    def temperature(self, nb=32):
        """Температура пыли T_d, К: хаотическая часть скорости — за вычетом средней скорости
        пыли в слое по x (то есть без движения в волне)."""
        ib = (self.x[:, 0] * (nb / self.L[0])).astype(np.int64) % nb
        cnt = np.maximum(np.bincount(ib, minlength=nb), 1)
        mv = np.stack([np.bincount(ib, self.v[:, c], nb) / cnt for c in range(3)], axis=1)
        dv = self.v - mv[ib]
        # вычитание средней скорости слоя забирает nb из N степеней свободы по каждой оси
        return self.m * np.einsum("ij,ij->", dv, dv) / (3 * K_B * (self.N - nb))

    def _record(self):
        if self.h_n >= self.h_t.size:
            for name in ("h_t", "h_T", "h_dk"):
                a = getattr(self, name)
                b = np.zeros((2 * a.shape[0],) + a.shape[1:], dtype=a.dtype)
                b[:a.shape[0]] = a
                setattr(self, name, b)
        j = self.h_n
        self.h_t[j] = self.t
        self.h_T[j] = self.temperature() if self.step_count % 5 == 0 else np.nan
        self.h_dk[j] = 2.0 * self.dn[1:self.m_store + 1] / self.ng          # амплитуды δn_d/n_d
        self.h_n += 1

    # ---------------------------------------------------------------- диагностика
    def main_amplitude(self):
        return 2.0 * abs(self.dn[self.m_main]) / self.ng

    def density(self):
        """n_d/n_d0 вдоль x (усреднено по сечению, сглажено от дискретности пылинок)."""
        return 1.0 + np.fft.irfft(self.dn * self._filt_diag, self.ng)

    def structure(self):
        """Параметры порядка и тип структуры каждой пылинки; доли — в историю."""
        q4, q6, nb = bond_order(self.x, self.L)
        self.q4, self.q6, self.n_solid = q4, q6, nb
        self.label = classify_structure(q4, q6, nb)
        frac = np.bincount(self.label, minlength=4) / self.N
        self.s_t.append(self.t)
        self.s_frac.append(frac)
        return frac

    def crystal_fraction(self):
        return float(1.0 - self.s_frac[-1][3])

    def pair_correlation(self, r_max=2.5, nbin=75):
        """Парная корреляционная функция g(r), r в единицах Δ."""
        from scipy.spatial import cKDTree
        D = self.coupling["Delta"]
        rm = min(r_max * D, 0.499 * self.L.min())
        P = cKDTree(_wrap(self.x.copy(), self.L), boxsize=self.L).query_pairs(rm, output_type="ndarray")
        dr = self.x[P[:, 0]] - self.x[P[:, 1]]
        dr -= self.L * np.round(dr / self.L)
        h, e = np.histogram(np.sqrt(np.einsum("ij,ij->i", dr, dr)), bins=nbin, range=(0.0, rm))
        shell = 4.0 / 3.0 * np.pi * (e[1:] ** 3 - e[:-1] ** 3)
        return 0.5 * (e[1:] + e[:-1]) / D, 2.0 * h / (self.N * self.n0 * shell)

    def slice_mask(self, layer=None, width=0.75):
        """Пылинки в «лазерном ноже»: слой толщиной 0.75 межслойного расстояния вокруг
        середины ящика по z — как плоскость, которую освещает лазер в PK-3 Plus и PK-4 [23, 12]."""
        dz = self.L[2] / self.p.nl
        z0 = (self.p.nl // 2 + 0.5) * dz if layer is None else layer
        dzz = np.abs(self.x[:, 2] - z0)
        return np.minimum(dzz, self.L[2] - dzz) < 0.5 * width * dz


class CrystalTracker:
    """Стадии: 0 кристалл (тепловой шум) → 1 волна растёт → 2 плавление → 3 жидкость
    с волнами; 4 — волн нет, а кристалла тоже нет (переохлаждённая жидкость: если поле
    понизили после плавления). Стадия определяется по текущему состоянию."""
    n_stages = 5

    def __init__(self, sim: CrystalMD):
        self.sim = sim
        self.stage = 0
        self.meas = None                      # γ и ω волн на линейной стадии
        self.melt_t = None
        self.frame = 0

    def update(self, struct_every=5):
        s = self.sim
        self.frame += 1
        if self.frame % struct_every == 0:
            s.structure()
        fc = s.crystal_fraction()
        A = s.main_amplitude()
        Amax = 2.0 * np.abs(s.dn[1:s.m_store + 1]).max() / s.ng
        if fc > 0.8:
            st = 0 if Amax < 0.03 else 1
        elif fc > 0.1:
            st = 2 if Amax >= 0.05 else 4
        else:
            st = 3 if Amax >= 0.05 else 4
        if st >= 2 and self.melt_t is None and fc < 0.5:
            self.melt_t = s.t
        if self.meas is None and Amax > 0.05 and s.gamma_ref > 0:
            self.meas = crystal_measure_modes(s)
        self.stage = st
        self.A = A
        return st


def crystal_measure_modes(sim: CrystalMD, min_frac=0.5, level=2.5, min_efolds=1.5):
    """γ и ω растущих волн по линейной стадии. Начало — момент, после которого амплитуда
    волны больше не опускается ниже level × тепловой шум; конец — когда какая-то волна
    дошла до δn_d/n_d = 0.05 (дальше — нелинейность). Берутся волны, выросшие за это
    время хотя бы в e^min_efolds раз. Волна растёт из теплового шума всего в 10–20 раз,
    поэтому отдельный расчёт даёт γ с разбросом ±20 %; среднее по нескольким расчётам
    с разными толчками газа — точнее (эксперимент E9)."""
    n = sim.h_n
    t, Z = sim.h_t[:n], sim.h_dk[:n]
    big = np.nonzero(np.abs(Z).max(axis=1) > 0.05)[0]
    i_end = big[0] if big.size else n
    out = []
    for m in range(1, sim.m_store + 1):
        if sim.gamma_modes_th[m - 1] < min_frac * sim.gamma_ref or i_end < 30:
            continue
        a = np.abs(Z[:i_end, m - 1])
        noise = np.median(a[:max(10, a.size // 10)])
        below = np.nonzero(a < level * noise)[0]
        i0 = below[-1] + 1 if below.size else 0
        if i_end - i0 < 20 or np.log(a[-1] / a[i0]) < min_efolds:
            continue
        g = fit_exp(t[i0:i_end], a[i0:i_end])[0]
        w = -float(np.polyfit(t[i0:i_end], np.unwrap(np.angle(Z[i0:i_end, m - 1])), 1)[0])
        out.append(dict(m=m, k=sim.k_modes[m], g=g, w=w, g_th=sim.gamma_modes_th[m - 1],
                        w_th=sim.omega_modes_th[m - 1], efolds=float(np.log(a[-1] / a[i0]))))
    return out


# -----------------------------------------------------------------------------
#    Окно «Плазменный кристалл». Открывается кнопкой из главного окна и окна пылевой
#    плазмы или командой  python3 beam_plasma.py --preset crystal.  Устроено как другие
#    окна: восемь графиков, таблица чисел, пояснение; щелчок по графику — пояснение.
#    Ползунки E, p, Z_d меняют разряд на ходу, не сбрасывая пылинки — как космонавт
#    меняет режим установки во время опыта.
# -----------------------------------------------------------------------------
STRUCT_COLORS = ("#ef5350", "#22b07d", "#e8c34b", "#4b93e8")   # ГЦК, ГПУ, искажённая, жидкость
CAMERA_COLOR = ("#5cff9d", "#e6fff0")                             # «камера»: ореол и ядро точки

CRYSTAL_PANEL_TEXT = {
    "cam": ("1. КАМЕРА: СРЕЗ ОБЛАКА ЛАЗЕРНЫМ НОЖОМ",
            "Так снимают облако на МКС: лазер освещает тонкий слой (здесь 0.15 мм), камера видит "
            "пылинки в нём [12, 23]. По горизонтали — x (вдоль потока ионов), по вертикали — y, "
            "в мм. Каждая точка — одна пылинка (диаметр 3.38 мкм, заряд −2200e). В кристалле "
            "видны ровные ряды: каждая пылинка окружена шестью соседями — плотноупакованный слой "
            "решёток ГЦК и ГПУ. Цвет — структура вокруг пылинки, как на снимках PK-3 Plus [32]: "
            "красный — ГЦК, зелёный — ГПУ, жёлтый — решётка, искажённая волной, синий — жидкость. "
            "Галочка «как камера» — однотонные точки, как в видео."),
    "n": ("2. ВОЛНА ПЛОТНОСТИ ВДОЛЬ ПОТОКА",
          "Оранжевая — концентрация пыли n_d/n_d0 вдоль x (усреднена по сечению ящика), зелёная — "
          "поле волны (полный размах — когда волна дошла до δn_d/n_d ≈ 0.3; тепловой шум "
          "в начале поэтому почти не виден). Это та же волна, что в окне пылевой плазмы: "
          "поток ионов её раскачивает, в гребнях пыль сжимается."),
    "pd": ("3. ФАЗОВАЯ ДИАГРАММА ЮКАВЫ",
           "По горизонтали — κ = Δ/λ_D (во сколько раз расстояние между пылинками больше "
           "дебаевского радиуса), по вертикали — Γ: отношение энергии отталкивания соседей "
           "к k_B T_d. Над линией Γ* = 106 (критерий Ваулиной–Храпака [25]) — кристалл, под ней — "
           "жидкость. Кружки — плавление по расчётам Хамагучи и др. [26]. Ромб — PK-4 при "
           "температуре газа. Звезда — состояние в расчёте сейчас (Γ по температуре T_d "
           "хаотического движения), линия — её путь: волна нагревает пыль, и звезда уходит вниз."),
    "W": ("4. ВОЛНА И ПОРЯДОК",
          "Левая ось (лог.) — амплитуда волны δn_d/n_d: фиолетовая — главная волна ящика, "
          "зелёная — все волны вместе, пунктир — теория кристалла e^{γt}. Правая ось — доля "
          "кристаллических пылинок (белая; красная — ГЦК). Когда волна доходит до δn_d/n_d ~ 0.3, "
          "кристалл плавится."),
    "gk": ("5. ИНКРЕМЕНТ γ(k)",
           "Сплошная — теория волн в кристалле: решёточная частота Ω_L(k) плюс поток ионов "
           "(формула в разделе 8 программы). Пунктир — теория «газа пыли» из раздела 7 [11, 17]. "
           "Кружки — волны ящика, зелёные точки — измерено в расчёте на линейной стадии "
           "(разброс ±20 %: волна растёт из теплового шума всего в 10–20 раз). Расчёт идёт по "
           "теории кристалла: в решётке звук медленнее [36, 37], и волна растёт быстрее."),
    "T": ("6. ТЕМПЕРАТУРА ПЫЛИ",
          "T_d — температура хаотического движения пылинок (без движения в волне), лог. шкала. "
          "Точечная — температура газа (300 К): до неё пыль остывает трением о газ. Пунктир — "
          "плавление: при этой T_d Γ* = 106 [25]. Волна раскачивает пылинки, T_d растёт в десятки "
          "раз — кристалл плавится."),
    "g": ("7. ПАРНАЯ КОРРЕЛЯЦИОННАЯ ФУНКЦИЯ g(r)",
          "Во сколько раз чаще, чем в беспорядке, на расстоянии r от пылинки встречается другая "
          "(r в единицах Δ = n_d^(−1/3)). Пунктир — в начале: острые пики решётки. В жидкости "
          "пики размываются, остаются один-два горба. Эту функцию строят и по снимкам с МКС [20, 24]."),
    "q": ("8. ОТПЕЧАТКИ РЕШЁТОК (q4, q6)",
          "Для каждой пылинки — параметры порядка Стейнхардта q4 и q6 [28] по 12 ближайшим "
          "соседям: у каждой решётки свои значения (крупные метки — идеальные ГЦК и ГПУ). Так "
          "определяли структуру кристаллов на МКС [24, 27]. Пылинка кристаллическая, если "
          "≥ 7 из 12 её связей «кристаллические» [29]. В жидкости точки сползают вниз и влево."),
}
CRYSTAL_STAGE_TEXT = [
    ("КРИСТАЛЛ",
     "Пылинки стоят в узлах решётки {lat} и дрожат около них с температурой газа T_d = {T}. "
     "Γ* = {Gs} — намного больше 106: это кристалл [25]. Поток ионов (u_i = {ui}) раскачивает "
     "волны плотности, но пока они на уровне теплового шума (δn_d/n_d ≈ {A}). {thr}"),
    ("ВОЛНА РАСТЁТ",
     "Как пучок электронов в разделе 3, поток ионов раскачивает волну — теперь решёточную. "
     "Теория кристалла: γ = {g}; по теории «газа пыли» было бы {gf}. В решётке звук медленнее, "
     "поэтому волна растёт быстрее. δn_d/n_d = {A}; кристалл пока цел ({fc})."),
    ("ПЛАВЛЕНИЕ",
     "Волна стала нелинейной (δn_d/n_d = {A}): в гребнях пыль сжата, между ними разрежена, "
     "пылинки срываются с узлов. Хаотическое движение растёт: T_d = {T}, Γ* = {Gs}. "
     "Кристаллических пылинок {fc} (график 4). Так плавились кристаллы на МКС при сильном "
     "поле или низком давлении [21, 24]."),
    ("ЖИДКОСТЬ С ВОЛНАМИ",
     "Кристалл расплавлен: T_d = {T} — в {r} раз выше температуры газа, Γ* = {Gs} < 106. По "
     "облаку бегут нелинейные волны, как в PK-4 (окно пылевой плазмы, [13]). Энергию на "
     "нагрев приносит поток ионов — как пучок нагревал плазму в разделе 3. Уменьшите поле E "
     "ниже порога ({thrv}): волны затухнут."),
    ("ВОЛН НЕТ — ПЕРЕОХЛАЖДЁННАЯ ЖИДКОСТЬ",
     "Волны затухли, пыль остыла до {T} (Γ* = {Gs} > 106), но решётка сама не вернулась. "
     "В газе пылинка смещается на Δ за Δ²/D ≈ {tdiff} (D = k_BT/(m_d ν_dn)), поэтому "
     "кристаллизация займёт десятки секунд — на МКС её тоже ждут [24]. Кнопка «Заново» — "
     "снова кристалл."),
]
CRYSTAL_NOTE = ("ПЛАЗМЕННЫЙ КРИСТАЛЛ НА МКС",
                "То, что показано в репортаже: в невесомости пылинки сами выстраиваются в объёмный "
                "кристалл [20, 23]. На Земле так нельзя: вес пылинки в 3.6 раза больше силы поля "
                "разряда, облако упало бы. Здесь — ~1400 пылинок в кусочке облака PK-4 [13]: "
                "сила Юкавы между ними, трение и толчки газа, поток ионов (окно пылевой плазмы). "
                "Начинаем с готового кристалла ГЦК. При поле 2.4 В/см, как на МКС, растёт та же "
                "пучковая неустойчивость и кристалл плавится. Ниже порога — кристалл стоит. "
                "Ползунки меняют разряд на ходу. Щёлкните по графику — пояснение.")


class CrystalWindow(_Window):
    def __init__(self, params=None):
        import matplotlib.pyplot as plt
        from matplotlib.widgets import CheckButtons, RadioButtons
        self.plt = plt
        self._style()
        self.params = params or CrystalParams()
        self.running, self.autopause, self.color_struct = True, False, True
        self.explain, self.status, self._dirty, self._live = None, "", False, False
        self.fig = fig = plt.figure(figsize=(14.4, 8.1))
        try:
            fig.canvas.manager.set_window_title("Плазменный кристалл: пылинки по одной")
        except Exception:
            pass
        C = COLORS
        fig.text(0.012, 0.975, "Плазменный кристалл и его плавление волнами (опыты PKE-Nefedov, PK-3 Plus, "
                 "PK-4 на МКС) · все величины в СИ", fontsize=13, weight="bold", color=C["text"], va="center")
        self.t_sub = fig.text(0.012, 0.948, "", fontsize=7.8, color=C["text2"], va="center")
        self.t_status = fig.text(0.99, 0.975, "", fontsize=8, color=C["text2"], va="center", ha="right")
        # --- графики
        self.ax_cam = fig.add_axes([0.04, 0.42, 0.235, 0.48], facecolor="#050807")
        self.ax_n = fig.add_axes([0.04, 0.315, 0.235, 0.07], sharex=self.ax_cam)
        cols, w = (0.335, 0.565, 0.805), 0.175
        self.ax_pd = fig.add_axes([cols[0], 0.70, w, 0.20])
        self.ax_W = fig.add_axes([cols[1], 0.70, w, 0.20])
        self.ax_gk = fig.add_axes([cols[2], 0.70, w, 0.20])
        self.ax_T = fig.add_axes([cols[0], 0.435, w, 0.19])
        self.ax_g = fig.add_axes([cols[1], 0.435, w, 0.19])
        self.ax_q = fig.add_axes([cols[2], 0.435, w, 0.19])
        self.ax_W2 = self.ax_W.twinx()
        self.panels = {self.ax_cam: "cam", self.ax_n: "n", self.ax_pd: "pd", self.ax_W: "W", self.ax_W2: "W",
                       self.ax_gk: "gk", self.ax_T: "T", self.ax_g: "g", self.ax_q: "q"}
        for ax, t in ((self.ax_cam, "1. Камера: срез облака лазером"), (self.ax_n, "2. Волна вдоль потока ионов"),
                      (self.ax_pd, "3. Фазовая диаграмма"), (self.ax_W, "4. Волна и порядок"),
                      (self.ax_gk, "5. Инкремент γ(k)"), (self.ax_T, "6. Температура пыли"),
                      (self.ax_g, "7. Корреляция g(r)"), (self.ax_q, "8. Отпечатки решёток")):
            ax.set_title(t, loc="left")
        # 1. камера
        ax = self.ax_cam
        ax.grid(False)
        ax.set_aspect("equal", adjustable="box", anchor="NW")
        ax.tick_params(labelbottom=False)
        ax.set_ylabel("y, мм")
        for sp in ax.spines.values():
            sp.set_color("#3a3a37")
        self.sc_halo = ax.scatter([], [], s=70, lw=0, alpha=0.20)
        self.sc_core = ax.scatter([], [], s=9, lw=0)
        self.t_rec = ax.text(0.03, 0.965, "● REC", transform=ax.transAxes, color="#ff4040", fontsize=8.5,
                             weight="bold", va="top", visible=False)
        self.t_tc = ax.text(0.97, 0.03, "", transform=ax.transAxes, color="#d8e8dc", fontsize=8.5,
                            family="DejaVu Sans Mono", ha="right", va="bottom")
        box = dict(facecolor="#050807", alpha=0.75, lw=0, pad=1.5)          # подложка: точки не закрывают надписи
        self.t_rec.set_bbox(box)
        self.t_tc.set_bbox(box)
        self.t_flow = ax.text(0.97, 0.965, "поток ионов →", transform=ax.transAxes, color=C["text2"], fontsize=7.5,
                              ha="right", va="top", bbox=box)
        self.ln_scale, = ax.plot([], [], color="white", lw=2)
        self.t_scale = ax.text(0, 0, "1 мм", color="white", fontsize=7, ha="center", va="bottom", bbox=box)
        # 2. концентрация
        self.ax_n.set_ylabel("n_d/n_d0")
        self.ax_n.set_xlabel("координата x, мм")
        self.ax_n.set_ylim(0.0, 2.6)
        self.ln_nd, = self.ax_n.plot([], [], color=C["beam"], lw=1.3)
        self.ln_E, = self.ax_n.plot([], [], color=C["field"], lw=0.9)
        self.ax_n.axhline(1.0, color=C["text2"], lw=0.6, ls=":")
        # 3. фазовая диаграмма
        ax = self.ax_pd
        kk = np.linspace(0.0, 6.0, 200)
        ax.fill_between(kk, melting_gamma(kk), 2e4, color=C["main"], alpha=0.16, lw=0)
        ax.plot(kk, melting_gamma(kk), color=C["main"], lw=1.4, label="плавление Γ* = 106 [25]")
        f = (4 * np.pi / 3) ** (1 / 3)                 # a — радиус Вигнера–Зейтца, Δ = f·a
        ax.plot([f * k for k, _ in HAMAGUCHI_MELT], [g / f for _, g in HAMAGUCHI_MELT], "o", mfc="none",
                mec=C["text"], ms=5, label="плавление, МД [26]")
        self.pt_iss, = ax.plot([], [], "D", color=C["beam"], ms=6, label="PK-4 при 300 К")
        self.ln_trail, = ax.plot([], [], color="white", lw=0.8, alpha=0.6)
        self.pt_now, = ax.plot([], [], "*", color="white", ms=12, label="сейчас")
        ax.text(4.2, 6e3, "кристалл", color=C["text"], fontsize=8, weight="bold")
        ax.text(0.25, 12, "жидкость", color=C["text"], fontsize=8, weight="bold")
        ax.set(xlim=(0, 6), ylim=(5, 3e4), yscale="log", xlabel="κ = Δ/λ_D", ylabel="Γ")
        ax.legend(loc="upper left", fontsize=5.8, framealpha=0.85)
        # 4. волна и порядок
        ax = self.ax_W
        ax.set(yscale="log", ylim=(3e-4, 3), xlabel="время t, с", ylabel="δn_d/n_d")
        self.ln_Am, = ax.plot([], [], color=C["main"], lw=1.4, label="главная волна")
        self.ln_Aall, = ax.plot([], [], color=C["field"], lw=1.0, label="все волны")
        self.ln_Ath, = ax.plot([], [], "--", color=C["text2"], lw=1, label="теория e^{γt}")
        ax2 = self.ax_W2
        ax2.set_ylim(0, 1.05)
        ax2.set_ylabel("доля кристалла", color=C["text"])
        ax2.grid(False)
        ax2.tick_params(colors=C["text2"], labelsize=7.5)
        self.ln_fc, = ax2.plot([], [], color="white", lw=1.6, label="доля кристалла →")
        self.ln_fcc, = ax2.plot([], [], color=STRUCT_COLORS[0], lw=1.0, label="доля ГЦК →")
        ax2.legend(handles=[self.ln_Am, self.ln_Aall, self.ln_Ath, self.ln_fc, self.ln_fcc], loc="center right",
                   fontsize=5.6, framealpha=0.85)
        # 5. γ(k)
        ax = self.ax_gk
        self.ln_gk_f, = ax.plot([], [], "--", color=C["text2"], lw=1.2, label="газ пыли (разд. 7)")
        self.ln_gk_c, = ax.plot([], [], color=C["main"], lw=1.5, label="кристалл")
        self.pt_box, = ax.plot([], [], "o", mfc="none", mec=C["text2"], ms=4, label="волны ящика")
        self.pt_meas, = ax.plot([], [], "o", color=C["field"], ms=5, label="расчёт")
        ax.axhline(0, color=C["text2"], lw=0.8)
        ax.set(xlabel="волновое число k, рад/мм", ylabel="γ, с⁻¹")
        ax.legend(loc="lower left", fontsize=5.8, framealpha=0.85)
        # 6. температура
        ax = self.ax_T
        ax.set(yscale="log", ylim=(100, 3e5), xlabel="время t, с", ylabel="T_d, К")
        self.ln_T, = ax.plot([], [], color=C["ion"], lw=1.3, label="T_d пыли")
        ax.axhline(T_GAS, color=C["text2"], ls=":", lw=1, label="газ 300 К")
        self.ln_Tm = ax.axhline(1, color="white", ls="--", lw=1, label="плавление [25]")
        ax.legend(loc="upper left", fontsize=5.8, framealpha=0.85)
        # 7. g(r)
        ax = self.ax_g
        self.ln_g0, = ax.plot([], [], "--", color=C["text2"], lw=0.9, label="в начале")
        self.ln_g, = ax.plot([], [], color="white", lw=1.3, label="сейчас")
        ax.axhline(1.0, color=C["text2"], lw=0.6, ls=":")
        ax.set(xlim=(0, 2.5), ylim=(0, 6), xlabel="r/Δ", ylabel="g(r)")
        ax.legend(loc="upper right", fontsize=5.8, framealpha=0.85)
        # 8. q4–q6
        ax = self.ax_q
        self.sc_q = ax.scatter([], [], s=3, lw=0, alpha=0.6)
        for (name, (q4, q6)), col in zip(LATTICE_Q.items(), STRUCT_COLORS):
            ax.plot(q4, q6, "s", color=col, ms=8, mec="white", mew=0.8)
            ax.text(q4 + 0.008, q6 + 0.012, name, color=col, fontsize=7.5, weight="bold")
        ax.set(xlim=(0, 0.3), ylim=(0.15, 0.65), xlabel="q4", ylabel="q6")
        for x, name, col in zip((0.04, 0.075, 0.11, 0.2), STRUCT_NAMES, STRUCT_COLORS):   # подписи цветов
            fig.text(x, 0.252, "■ " + name, color=col, fontsize=7.3, weight="bold", va="center")
        # --- таблица и пояснение
        info = fig.add_axes([0.335, 0.012, 0.655, 0.345], facecolor=C["panel"])
        info.set_xticks([])
        info.set_yticks([])
        info.axvline(0.50, color=C["grid"])
        self.t_num = fig.text(0.34, 0.35, "", family="DejaVu Sans Mono", fontsize=7.0, color=C["text"],
                              va="top", linespacing=1.28)
        self.t_exh = fig.text(0.667, 0.35, "", fontsize=8.3, weight="bold", color=C["text"], va="top")
        self.t_exp = fig.text(0.667, 0.315, "", fontsize=7.3, color=C["text2"], va="top", linespacing=1.35)
        # --- управление
        p = self.params
        xs, w_, h_ = 0.085, 0.19, 0.017
        self.s_E = ListSlider(fig, [xs, 0.222, w_, h_], "поле E", sorted({100.0, 150.0, 200.0, 240.0, 300.0, 400.0, p.E}),
                              p.E, lambda v: f"{v / 100:g} В/см")
        self.s_p = ListSlider(fig, [xs, 0.198, w_, h_], "давление p", sorted({30.0, 40.0, 50.0, 60.0, 80.0, p.p}), p.p,
                              lambda v: f"{v:g} Па")
        self.s_Z = ListSlider(fig, [xs, 0.174, w_, h_], "заряд Z_d", sorted({1500.0, 2200.0, 3000.0, p.Z_d}), p.Z_d,
                              lambda v: f"{v:g} e")
        self.s_speed = ListSlider(fig, [xs, 0.150, w_, h_], "скорость", [1, 2, 5, 10, 20], 10,
                                  lambda v: f"{v:g} шаг/кадр")
        for s_ in (self.s_E, self.s_p, self.s_Z):
            s_.s.on_changed(lambda v: setattr(self, "_live", True))
        ax = fig.add_axes([0.012, 0.01, 0.085, 0.07], facecolor=C["panel"])
        ax.set_title("Начальная решётка", fontsize=7.5, loc="left", color=C["text2"], pad=2)
        self.r_lat = RadioButtons(ax, ("ГЦК", "ГПУ"), active=0 if p.lattice == "ГЦК" else 1)
        ax = fig.add_axes([0.103, 0.01, 0.13, 0.07], facecolor=C["panel"])
        ax.set_title("Показ", fontsize=7.5, loc="left", color=C["text2"], pad=2)
        self.c_opts = CheckButtons(ax, ("как камера", "пауза на стадиях"), (False, False))
        for wdg in (self.r_lat, self.c_opts):
            for t in wdg.labels:
                t.set_color(C["text"])
                t.set_fontsize(8.0)
        self.r_lat.on_clicked(lambda lab: self.reset())
        self.c_opts.on_clicked(self._on_check)
        self._buttons(((0.012, 0.104, 0.075, 0.032, "Пуск/пауза", self._toggle),
                       (0.092, 0.104, 0.06, 0.032, "Заново", self.reset),
                       (0.157, 0.104, 0.05, 0.032, "Шаг", self._single_step),
                       (0.212, 0.104, 0.063, 0.032, "PNG", self.save_png),
                       (0.24, 0.01, 0.088, 0.035, "Литература", self.open_literature),
                       (0.24, 0.05, 0.088, 0.035, "Пыль: волны →", self.open_dust)))
        self.fast = [self.sc_halo, self.sc_core, self.ln_scale, self.t_scale, self.t_flow, self.t_tc, self.t_rec, self.ln_nd, self.ln_E, self.pt_now,
                     self.ln_trail, self.ln_Am, self.ln_Aall, self.ln_Ath, self.ln_fc, self.ln_fcc, self.pt_meas,
                     self.ln_T, self.ln_g, self.sc_q, self.t_status]
        self._connect()
        fig.canvas.mpl_connect("button_release_event", lambda e: self._live and self.apply_live())
        self.reset()
        self._start_timer()

    def open_dust(self):
        """Окно пылевой плазмы (раздел 7) — те же волны, но пыль как газ."""
        self.running = False
        self.status = "открыто окно пылевой плазмы"
        self.dust_window = DustWindow(DustParams(E=self.params.E, p=self.params.p, Z_d=self.params.Z_d))
        try:
            self.dust_window.fig.show()
        except Exception:
            pass
        return self.dust_window

    def _on_check(self, label):
        st = self.c_opts.get_status()
        self.color_struct, self.autopause = not st[0], st[1]
        self.t_rec.set_visible(st[0])
        self.update_artists()
        self.redraw()

    # ------------------------------------------------------------------ запуск
    def reset(self):
        self._dirty, self._live = False, False
        p = self.params = self.params.copy(E=self.s_E.val, p=self.s_p.val, Z_d=self.s_Z.val,
                                           lattice=self.r_lat.value_selected)
        s = self.sim = CrystalMD(p)
        self.tr = CrystalTracker(s)
        self.stage_seen, self.frame = 0, 0
        self.explain = "note" if self.explain in (None, "note") else self.explain
        self.status = ""
        self.T_view = 1.0
        self.g0 = s.pair_correlation()
        self.ln_g0.set_data(*self.g0)
        self.trail = []
        self._setup_plasma_dependent()
        L = s.L * 1e3
        ax = self.ax_cam
        ax.set_xlim(0, L[0])
        ax.set_ylim(0, L[1])
        y0 = 0.06 * L[1]
        self.ln_scale.set_data([0.1 * L[0], 0.1 * L[0] + 1.0], [y0, y0])
        self.t_scale.set_position((0.1 * L[0] + 0.5, y0 + 0.03 * L[1]))
        self.xg = (np.arange(s.ng) + 0.5) * s.dx * 1e3
        for a in (self.ax_W, self.ax_T):
            a.set_xlim(0, self.T_view)
        self.update_artists(full=True)
        self.fig.canvas.draw_idle()

    def apply_live(self):
        """Новые E, p, Z_d — без сброса пылинок."""
        self._live = False
        s = self.sim
        s.set_plasma(self.s_E.val, self.s_p.val, self.s_Z.val)
        self.params = self.params.copy(E=self.s_E.val, p=self.s_p.val, Z_d=self.s_Z.val)
        self.tr.meas = None if s.gamma_ref > 0 else self.tr.meas
        self.status = f"разряд изменён при t = {s.t:.2f} с"
        self._setup_plasma_dependent()
        self.update_artists(full=True)
        self.fig.canvas.draw_idle()

    def _setup_plasma_dependent(self):
        """Всё, что зависит от E, p, Z_d: теория γ(k), порог, линия плавления, подписи."""
        s, p = self.sim, self.params
        d = s.d
        self.E_thr = s.crystal_threshold()
        self.E_thr_fluid = dust_threshold(p=p.p, n_d=p.n_d, Z_d=p.Z_d)
        kk = np.linspace(0.3, 26.0, 200) * 1e3
        wc, wf = s.crystal_omega(kk), dust_omega(kk, d)
        self.ln_gk_c.set_data(kk * 1e-3, wc.imag)
        self.ln_gk_f.set_data(kk * 1e-3, wf.imag)
        self.pt_box.set_data(s.k_modes[1:s.m_store + 1] * 1e-3, s.gamma_modes_th)
        self.pt_meas.set_data([], [])
        top = max(wc.imag.max(), wf.imag.max(), 5.0)
        self.ax_gk.set_xlim(0, 26)
        self.ax_gk.set_ylim(-1.2 * top, 1.3 * top)
        self.ln_Tm.set_ydata([s.T_melt] * 2)
        self.E_ref = 0.3 * abs(s.q * s.n0 * s._green[s.m_main]) + 1e-300   # поле волны при δn_d/n_d = 0.3
        cp = s.coupling
        self.pt_iss.set_data([cp["kappa"]], [cp["Gamma"]])
        self.th_anchor = None
        mg = d["m_d"] * G_EARTH / (p.Z_d * E_CHARGE * p.E)
        self.t_sub.set_text(
            f"Неон {p.p:g} Па · E = {p.E / 100:g} В/см · u_i = {d['u_i']:.0f} м/с · пыль: d = {d['d'] * 1e6:.2f} мкм, "
            f"Z_d = {p.Z_d:g}, n_d = {sci(p.n_d, 2)} м⁻³ · Δ = {fmt(cp['Delta'], 'м')}, λ_D = {fmt(s.lam, 'м')} · "
            f"{s.N} пылинок в ящике {s.L[0] * 1e3:.2f}×{s.L[1] * 1e3:.2f}×{s.L[2] * 1e3:.2f} мм · "
            f"Δt = {fmt(s.dt, 'с')} · вес/сила поля = {mg:.1f}")

    # ------------------------------------------------------------------ кадр
    def tick(self):
        if self._dirty or not self.plt.fignum_exists(self.fig.number):
            return
        if self.running:
            self.sim.step(int(self.s_speed.val))
            st = self.tr.update()
            if st != self.stage_seen:
                self.stage_seen = st
                if self.explain != "note" or st >= 1:
                    self.explain = None
                if self.autopause:
                    self.running = False
                    self.status = "пауза: новая стадия (пробел — дальше)"
            if self.sim.t > self.T_view:
                self.T_view *= 1.5
                for a in (self.ax_W, self.ax_T):
                    a.set_xlim(0, self.T_view)
                self.fig.canvas.draw_idle()
            self.frame += 1
            texts = self.frame % 5 == 0
            self.update_artists(full=self.frame % 2 == 0, texts=texts)
            self.redraw(texts=texts)

    def _rgba(self, hexcol, n, alpha=1.0):
        c = [int(hexcol[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        out = np.empty((n, 4))
        out[:, :3] = c
        out[:, 3] = alpha
        return out

    def update_artists(self, full=True, texts=True):
        s, tr = self.sim, self.tr
        m = s.slice_mask()
        xy = s.x[m, :2] * 1e3
        self.sc_core.set_offsets(xy)
        self.sc_halo.set_offsets(xy)
        if self.color_struct:
            cols = np.array([[int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)] for c in STRUCT_COLORS])
            rgb = cols[s.label[m]]
            self.sc_core.set_facecolor(np.c_[rgb, np.ones(len(rgb))])
            self.sc_halo.set_facecolor(np.c_[rgb, np.full(len(rgb), 0.25)])
        else:
            self.sc_core.set_facecolor(self._rgba(CAMERA_COLOR[1], len(xy)))
            self.sc_halo.set_facecolor(self._rgba(CAMERA_COLOR[0], len(xy), 0.25))
        cs = int(s.t * 100) % 100
        self.t_tc.set_text(f"00:00:{int(s.t):02d}.{cs:02d}")
        nrel = s.density()
        self.ln_nd.set_data(self.xg, nrel)
        Emax = max(np.abs(s.E).max(), self.E_ref)
        self.ln_E.set_data(self.xg, 1.0 + 0.9 * s.E / Emax)
        self.t_status.set_text(("▶ идёт" if self.running else "‖ пауза") + f"   t = {s.t:.2f} с"
                               + f"   стадия: {CRYSTAL_STAGE_TEXT[tr.stage][0].lower()}"
                               + (f"   · {self.status}" if self.status else ""))
        if not full:
            return
        n = s.h_n
        Tn = s.h_T[:n]
        ok = np.isfinite(Tn)
        T_now = float(Tn[ok][-1]) if ok.any() else T_GAS
        cp = yukawa_coupling(s.p.n_d, s.p.Z_d, s.lam, T_now)
        self.trail.append((cp["kappa"], cp["Gamma"]))
        tr_ = np.array(self.trail[-400:])
        self.ln_trail.set_data(tr_[:, 0], tr_[:, 1])
        self.pt_now.set_data([cp["kappa"]], [cp["Gamma"]])
        self.cp_now, self.T_now = cp, T_now
        if n > 1:
            dd = max(1, n // 1500)
            t = s.h_t[:n:dd]
            self.ln_Am.set_data(t, np.maximum(np.abs(s.h_dk[:n:dd, s.m_main - 1]), 1e-6))
            self.ln_Aall.set_data(t, np.sqrt(0.5 * np.sum(np.abs(s.h_dk[:n:dd]) ** 2, axis=1)))
            ti, Ti = s.h_t[:n][ok], Tn[ok]
            ee = max(1, ti.size // 1500)
            self.ln_T.set_data(ti[::ee], Ti[::ee])
            if self.th_anchor is None and s.gamma_ref > 0 and tr.stage >= 1:
                self.th_anchor = (s.t, s.main_amplitude())
            if self.th_anchor is not None:
                tt = np.linspace(max(0.0, self.th_anchor[0] - 0.3), self.T_view, 60)
                self.ln_Ath.set_data(tt, self.th_anchor[1] * np.exp(s.gamma_ref * (tt - self.th_anchor[0])))
            else:
                self.ln_Ath.set_data([], [])
        st_t = np.array(s.s_t)
        fr = np.array(s.s_frac)
        self.ln_fc.set_data(st_t, 1.0 - fr[:, 3])
        self.ln_fcc.set_data(st_t, fr[:, 0])
        if self.frame % 4 == 0 or not hasattr(self, "_g"):
            self._g = s.pair_correlation()
        self.ln_g.set_data(*self._g)
        self.sc_q.set_offsets(np.c_[s.q4, s.q6])
        cols = np.array([[int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)] for c in STRUCT_COLORS])
        self.sc_q.set_facecolor(np.c_[cols[s.label], np.full(s.N, 0.6)])
        if tr.meas:
            self.pt_meas.set_data([r["k"] * 1e-3 for r in tr.meas], [r["g"] for r in tr.meas])
        if not texts:
            return
        self.t_num.set_text(self.numbers())
        head, body = self.explanation()
        self.t_exh.set_text("\n".join(textwrap.wrap(head, 44)[:1]))
        self.t_exp.set_text("\n".join(textwrap.wrap(body, 58)[:17]))

    def numbers(self):
        s, tr, d, p = self.sim, self.tr, self.sim.d, self.params
        cp, T = getattr(self, "cp_now", s.coupling), getattr(self, "T_now", T_GAS)
        fr = s.s_frac[-1] * 100
        thr = (f"{self.E_thr / 100:.2f}" if np.isfinite(self.E_thr) else "—")
        thr_f = (f"{self.E_thr_fluid / 100:.2f}" if np.isfinite(self.E_thr_fluid) else "—")
        kf = dust_most_unstable(d)
        L = [f"ПЫЛЬ  Δ = {cp['Delta'] * 1e6:.0f} мкм  λ_D = {s.lam * 1e6:.0f} мкм  κ = {cp['kappa']:.2f}",
             f"  T_d = {T:7.0f} К   Γ = {cp['Gamma']:7.1f}   Γ* = {cp['Gamma_star']:6.1f}",
             f"  плавление [25]: Γ* = 106, T_пл = {s.T_melt:.0f} К",
             f"  структура: ГЦК {fr[0]:3.0f} %  ГПУ {fr[1]:3.0f} %  иск. {fr[2]:3.0f} %  жидк. {fr[3]:3.0f} %",
             "ВОЛНЫ          кристалл    газ пыли (разд. 7)",
             f"  k_max, рад/мм  {s.k_modes[s.m_main] * 1e-3:6.1f}      {kf[0] * 1e-3:6.1f}",
             f"  γ_max, с⁻¹     {s.gamma_ref:6.1f}      {kf[1]:6.1f}",
             f"  f, Гц          {s.omega_ref / 2 / np.pi:6.1f}      {kf[2] / 2 / np.pi:6.1f}",
             f"  порог E, В/см  {thr:>6s}      {thr_f:>6s}   (оценка [13]: 1.5)"]
        if tr.meas:
            r = min(tr.meas, key=lambda q: abs(q["m"] - s.m_main))
            L.append(f"  расчёт: γ = {r['g']:.1f} с⁻¹ ({(r['g'] / r['g_th'] - 1) * 100:+.0f} %), "
                     f"ω = {r['w']:.0f} с⁻¹ ({(r['w'] / r['w_th'] - 1) * 100:+.0f} %)")
        else:
            L.append(f"  расчёт: δn_d/n_d = {s.main_amplitude():.3f} (γ — после роста волны)")
        mg, qE = d["m_d"] * G_EARTH, p.Z_d * E_CHARGE * p.E
        L += [f"ЗЕМЛЯ  вес m_d g = {sci(mg, 2)} Н, сила поля |q|E = {sci(qE, 2)} Н",
              f"  вес больше в {mg / qE:.1f} раза: облако упало бы; на МКС g в ~10⁶ раз меньше",
              f"СЧЁТ  t = {s.t:.2f} с, шагов {s.step_count}, пар соседей {s._pi.size}"]
        if tr.melt_t is not None:
            L.append(f"  кристалл расплавился (доля < 50 %) при t = {tr.melt_t:.2f} с")
        return "\n".join(L)

    def explanation(self):
        if self.explain == "note":
            return CRYSTAL_NOTE
        if self.explain in CRYSTAL_PANEL_TEXT:
            return CRYSTAL_PANEL_TEXT[self.explain]
        s, tr = self.sim, self.tr
        head, body = CRYSTAL_STAGE_TEXT[tr.stage]
        cp, T = getattr(self, "cp_now", s.coupling), getattr(self, "T_now", T_GAS)
        fc = s.crystal_fraction()
        D = K_B * T / (s.m * s.nu)                            # коэффициент диффузии пылинки в газе
        thr = ("Поле ниже порога для кристалла ({:.2f} В/см): волны затухают, кристалл устойчив.".format(self.E_thr / 100)
               if s.gamma_ref <= 0 else "Поле выше порога ({:.2f} В/см): одна из волн растёт.".format(self.E_thr / 100))
        kw = dict(lat=s.p.lattice, T=f"{T:.0f} К", Gs=f"{cp['Gamma_star']:.0f}", ui=f"{s.d['u_i']:.0f} м/с",
                  A=f"{s.main_amplitude():.3f}", thr=thr, g=f"{s.gamma_ref:.1f} с⁻¹",
                  gf=f"{dust_most_unstable(s.d)[1]:.1f} с⁻¹", fc=f"{fc * 100:.0f} %", r=f"{T / T_GAS:.0f}",
                  thrv=f"{self.E_thr / 100:.2f} В/см", tdiff=f"{cp['Delta'] ** 2 / D:.0f} с")
        return head, body.format(**kw)

# =============================================================================
# 9. ВЫЧИСЛИТЕЛЬНЫЕ ЭКСПЕРИМЕНТЫ:  python3 beam_plasma.py --experiments
#    Таблицы печатаются в консоль и сохраняются в results/*.csv, графики — results/*.png.
#    E1 γ(k): расчёт частиц против теории        E5 точность численной схемы
#    E2 насыщение в зависимости от n_b/n_p        E6 подвижные ионы и каверны
#    E3 насыщение в зависимости от v_b (до 0.9c)  E7 одноволновая модель: константа C = 3.12
#    E4 переход в турбулентный режим,             E8 пылевая плазма PK-4 на МКС: γ, скорость волн
#       сравнение с квазилинейной теорией            и порог против теории и измерений [13]
#    F1 фазовые портреты на четырёх стадиях       E9 плазменный кристалл: устойчивость, плавление
#                                                    волнами, γ против теории, нагрев [20–37]
#    Только E9 (около минуты):  python3 beam_plasma.py --experiments E9
# =============================================================================
RESULTS = os.path.join(HERE, "results")


def _job(args):
    """Один счёт до насыщения (для параллельного запуска)."""
    pd, tag, factor = args
    sim, tr, r = run_to_saturation(PICParams(**pd), factor)
    r["tag"] = tag
    if tag.startswith("E1"):      # волны с γ < 0.6·γ_max за линейную стадию не выделяются из шума
        r["modes"] = measure_modes(sim, min_frac=0.6)
    return r


def _job_ions(args):
    """Длинный счёт с подвижными ионами H⁺ или без них: энергия поля, нагрев плазмы
    и карта δn_i(x, t)."""
    pd, tag, t_end = args
    s = PIC(PICParams(**pd))
    tr = StageTracker(s)
    T, NI = [], []
    t_cav = np.nan
    while s.t * s.wpe < t_end:
        s.step(50)
        tr.update()
        T.append(s.t)
        NI.append(s.ion_perturbation()[::s.p.ng // 256].astype(np.float32))
        if tr.stage == 4 and not np.isfinite(t_cav):
            t_cav = s.t
    h = s.hist
    dm = h["diag"]
    tot = h["WE"][dm] + h["K"][dm].sum(1)
    WE = h["WE"]
    jd = s.last_diag()
    return dict(tag=tag, t=h["t"][::20], WE=WE[::20] / s.K0_beam, T=np.array(T), NI=np.array(NI),
                L=s.L, wpe=s.wpe, t_cav=t_cav, dn_min=float(np.min(NI)), drop=float(WE.max() / WE[-500:].mean()),
                heat_e=float(h["K"][jd, 0] - h["K"][0, 0]) / s.K0_beam,     # нагрев электронов плазмы
                dx_lD=s.dx / s.lambda_D,
                energy_err=float(np.abs(tot - tot[0]).max() / s.K0_beam))


def _job_dust(args):
    """Счёт пылевой волны (раздел 7) до t_end: γ, ω, скорость гребней, насыщение;
    для основного случая — ещё и картина n_d(x, t)."""
    kw, tag, t_end = args
    s = DustPIC(DustParams(**kw))
    tr = DustTracker(s)
    rows, T = [], []
    while s.t < t_end:
        s.step(10)
        tr.update()
        if tag == "PK-4":
            rows.append(s.density().astype(np.float32))
            T.append(s.t)
    d = s.d
    w_iss = complex(dust_omega(PK4_MEASURED["k"], d))
    nan = float("nan")
    return dict(tag=tag, E=kw.get("E", PK4["E"]), p=kw.get("p", PK4["p"]), gas="да" if d["collisions"] else "нет",
                g_th=s.gamma_ref, g=tr.gamma_meas if tr.gamma_meas is not None else nan,
                w_th=s.omega_ref, w=tr.omega_meas if tr.omega_meas is not None else nan,
                v_lin=w_iss.real / PK4_MEASURED["k"] * 1e3,
                v_crest=tr.v_crest * 1e3 if (tr.v_crest is not None and tr.stage >= 2) else nan,
                A_sat=tr.sat["A"] if tr.sat else nan, n_max=float(s.density().max()),
                modes=dust_measure_modes(s, tr), L=s.L, T=np.array(T), ND=np.array(rows))


def _job_crystal(args):
    """Счёт плазменного кристалла (раздел 8) до t_end: доля кристалла, T_d, рост волны,
    момент плавления; для основного случая — ещё срезы облака и g(r) в начале и в конце."""
    kw, tag, t_end = args
    s = CrystalMD(CrystalParams(**kw))
    tr = CrystalTracker(s)
    snap = tag.startswith("PK-4") and kw.get("rng_seed", 1) == 1
    first = None
    if snap:
        m = s.slice_mask()
        first = dict(xy=s.x[m, :2] * 1e3, lab=s.label[m].copy(), g=s.pair_correlation())
    while s.t < t_end:
        s.step(10)
        tr.update()
    n = s.h_n
    T = s.h_T[:n]
    ok = np.isfinite(T)
    t_T, T_ok = s.h_t[:n][ok], T[ok]
    late = t_T > s.t - 0.2
    modes = tr.meas or []
    main = [r for r in modes if r["m"] == s.m_main]
    nan = float("nan")
    out = dict(tag=tag, E=s.p.E, p=s.p.p, lattice=s.p.lattice, T_gas=s.p.T_gas, flow=s.p.ion_flow,
               seed=s.p.rng_seed, k_main=s.k_modes[s.m_main], g_th=s.gamma_ref, w_th=s.omega_ref,
               g_fluid=dust_most_unstable(s.d)[1], E_thr=s.crystal_threshold(), T_melt=s.T_melt,
               g=main[0]["g"] if main else nan, w=main[0]["w"] if main else nan, modes=modes,
               melt_t=tr.melt_t if tr.melt_t is not None else nan, fc_end=s.crystal_fraction(),
               fcc_end=float(s.s_frac[-1][0]), T_end=float(T_ok[late].mean()) if late.any() else nan,
               A_max=float(np.abs(s.h_dk[:n]).max()), t=s.h_t[:n:10], A=np.abs(s.h_dk[:n:10, s.m_main - 1]),
               tT=t_T[::4], T=T_ok[::4], st=np.array(s.s_t), sf=np.array(s.s_frac))
    if snap:
        m = s.slice_mask()
        out.update(first=first, last=dict(xy=s.x[m, :2] * 1e3, lab=s.label[m].copy(), g=s.pair_correlation()),
                   L=s.L * 1e3, k_th=np.linspace(0.3, 26.0, 200) * 1e3)
        out["gk_c"] = s.crystal_omega(out["k_th"]).imag
        out["gk_f"] = dust_omega(out["k_th"], s.d).imag
    return out


def _experiment_crystal(plt, workers=None):
    """E9. Плазменный кристалл (раздел 8): устойчивость, плавление волнами, нагрев."""
    from concurrent.futures import ProcessPoolExecutor
    seeds = range(1, 7)
    jobs = [(dict(rng_seed=k), f"PK-4, 2.4 В/см, зерно {k}", 0.8) for k in seeds]
    jobs += [(dict(E=100.0), "E = 1.0 В/см (ниже порога)", 2.0),
             (dict(E=150.0), "E = 1.5 В/см (между порогами)", 6.0),
             (dict(E=300.0), "E = 3 В/см", 0.8), (dict(p=30.0), "p = 30 Па", 0.8),
             (dict(lattice="ГПУ"), "начало — ГПУ, 2.4 В/см", 0.8)]
    jobs += [(dict(ion_flow=False, T_gas=T), f"без потока ионов, газ {T:g} К", 2.0)
             for T in (300.0, 1000.0, 1500.0, 2000.0, 3000.0)]
    with ProcessPoolExecutor(max_workers=workers or os.cpu_count() or 2) as ex:
        res = list(ex.map(_job_crystal, jobs))
    pk = [r for r in res if r["tag"].startswith("PK-4")]
    cases = [r for r in res if not r["tag"].startswith(("PK-4", "без"))]
    heat = [r for r in res if r["tag"].startswith("без")]
    r0 = pk[0]
    # γ и ω по шести расчётам с разными толчками газа: среднее и разброс
    gm = np.array([r["g"] for r in pk])
    wm = np.array([r["w"] for r in pk])
    by_m = {}
    for r in pk:
        for q in r["modes"]:
            by_m.setdefault(q["m"], []).append(q)
    # ------------------------------------------------------------ рисунок
    C = ["#2a78d6", "#eb6834", "#1f9d6b", "#9a62d6", "#d6455d", "#8a8a8a"]
    fig, axs = plt.subplots(2, 4, figsize=(19, 8.4))
    ax = axs[0, 0]
    for r, c in zip([r0] + cases, C):
        ax.plot(r["st"], 1 - r["sf"][:, 3], color=c, label=r["tag"].replace(", зерно 1", ""))
    ax.set(title="Доля кристаллических пылинок", xlabel="t, с", ylabel="доля", ylim=(-0.03, 1.05), xlim=(0, 6.0))
    ax.legend(fontsize=7)
    ax = axs[0, 1]
    for r, c in zip([r0] + cases, C):
        ax.semilogy(r["tT"], r["T"], color=c, lw=0.9)
    ax.axhline(r0["T_melt"], color="k", ls="--", lw=1, label=f"плавление Γ* = 106 [25]: {r0['T_melt']:.0f} К")
    ax.axhline(T_GAS, color="k", ls=":", lw=1, label="газ 300 К")
    ax.set(title="Температура пыли T_d", xlabel="t, с", ylabel="T_d, К", xlim=(0, 6.0))
    ax.legend(fontsize=7)
    ax = axs[0, 2]
    for r, c in zip([r0] + cases, C):
        ax.semilogy(r["t"], r["A"], color=c, lw=0.9)
        if r["g_th"] > 0 and np.isfinite(r["melt_t"]):
            pass
    tt = np.linspace(0, 0.3, 30)
    ax.semilogy(tt, 2e-3 * np.exp(r0["g_th"] * tt), "k--", lw=1, label=f"e^(γt), γ = {r0['g_th']:.1f} с⁻¹ (кристалл)")
    ax.semilogy(tt, 2e-3 * np.exp(r0["g_fluid"] * tt), "k:", lw=1, label=f"γ = {r0['g_fluid']:.1f} с⁻¹ (газ пыли)")
    ax.set(title="Главная волна ящика δn_d/n_d", xlabel="t, с", ylim=(5e-4, 2), xlim=(0, 6.0))
    ax.legend(fontsize=7)
    ax = axs[0, 3]
    ax.plot(r0["k_th"] * 1e-3, r0["gk_c"], color="#9a62d6", label="теория кристалла (разд. 8)")
    ax.plot(r0["k_th"] * 1e-3, r0["gk_f"], "--", color="#8a8a8a", label="теория газа пыли (разд. 7)")
    for m, lst in sorted(by_m.items()):
        g = np.array([q["g"] for q in lst])
        ax.errorbar(lst[0]["k"] * 1e-3, g.mean(), yerr=g.std(), fmt="o", color="#1f9d6b", ms=5, capsize=3,
                    label="расчёт: среднее ± разброс (6 зёрен)" if m == min(by_m) else None)
    ax.axhline(0, color="k", lw=0.8)
    ax.set(title="Инкремент γ(k) при 2.4 В/см", xlabel="k, рад/мм", ylabel="γ, с⁻¹", xlim=(0, 26))
    ax.legend(fontsize=7)
    ax = axs[1, 0]
    for r, c in zip(heat, C):
        ax.plot(r["st"], 1 - r["sf"][:, 3], color=c, label=f"газ {r['T_gas']:g} К = {r['T_gas'] / r['T_melt']:.2f} T_пл")
    ax.set(title="Нагрев без потока ионов (T_пл по [25])", xlabel="t, с", ylabel="доля кристалла", ylim=(-0.03, 1.05))
    ax.legend(fontsize=7)
    ax = axs[1, 1]
    ax.plot(*r0["first"]["g"], "--", color="#8a8a8a", label="в начале (ГЦК)")
    ax.plot(*r0["last"]["g"], color="k", label="t = 0.8 с (после волн)")
    ax.axhline(1, color="k", lw=0.5, ls=":")
    ax.set(title="Парная корреляция g(r)", xlabel="r/Δ", ylabel="g(r)", ylim=(0, 6), xlim=(0, 2.5))
    ax.legend(fontsize=7)
    cols = np.array([[int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)] for c in STRUCT_COLORS])
    for ax, key, title in ((axs[1, 2], "first", "Срез облака: t = 0, кристалл ГЦК"),
                           (axs[1, 3], "last", "Срез облака: t = 0.8 с, жидкость с волнами")):
        sn = r0[key]
        ax.set_facecolor("#050807")
        ax.scatter(sn["xy"][:, 0], sn["xy"][:, 1], s=14, c=cols[sn["lab"]], lw=0)
        ax.set(title=title, xlabel="x, мм (поток ионов →)", ylabel="y, мм", xlim=(0, r0["L"][0]), ylim=(0, r0["L"][1]))
        ax.set_aspect("equal")
        ax.grid(False)
    for j, (name, c) in enumerate(zip(STRUCT_NAMES, STRUCT_COLORS)):
        axs[1, 3].text(1.03, 0.95 - 0.07 * j, "■ " + name, color=c, transform=axs[1, 3].transAxes, fontsize=8,
                       weight="bold")
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, "E9_crystal.png"), dpi=150)
    plt.close(fig)
    # ------------------------------------------------------------ таблицы
    rows = [r0] + cases
    for r in rows + heat:
        r["fc_pct"] = 100 * r["fc_end"]
        r["err_g"] = (r["g"] / r["g_th"] - 1) * 100 if r["g_th"] > 0 else float("nan")
    _csv("E9_crystal.csv", rows + heat, ["tag", "E", "p", "lattice", "T_gas", "g_th", "g_fluid", "g", "w_th", "w",
                                        "melt_t", "fc_end", "T_end", "A_max"])
    gstd = gm.std()
    out = ["E9. Плазменный кристалл (раздел 8): 1404 пылинки, сила Юкавы, поток ионов, газ [20–37]",
           _table(rows, [("случай", "tag", "{}"), ("γ кристалл, с⁻¹", "g_th", "{:.1f}"),
                         ("γ газ пыли", "g_fluid", "{:.1f}"), ("γ расчёт", "g", "{:.1f}"),
                         ("ω теория, с⁻¹", "w_th", "{:.0f}"), ("ω расчёт", "w", "{:.0f}"),
                         ("плавление, с", "melt_t", "{:.2f}"), ("кристалл в конце, %", "fc_pct", "{:.0f}"),
                         ("T_d в конце, К", "T_end", "{:.0f}")]),
           f"Главная волна при 2.4 В/см (k = {r0['k_main'] * 1e-3:.1f} рад/мм), 6 расчётов с разными толчками газа: "
           f"γ = {gm.mean():.1f} ± {gstd:.1f} с⁻¹ (теория кристалла {r0['g_th']:.1f}, газа пыли — для своей самой "
           f"быстрой волны {r0['g_fluid']:.1f}); ω = {wm.mean():.0f} ± {wm.std():.0f} с⁻¹ (теория {r0['w_th']:.0f}).",
           "Остальные волны ящика (среднее по зёрнам, только выросшие в e^1.5 раз): " +
           "; ".join(f"k = {lst[0]['k'] * 1e-3:.0f}: {np.mean([q['g'] for q in lst]):.1f} (теория {lst[0]['g_th']:.1f})"
                     for m, lst in sorted(by_m.items())),
           f"Порог по полю: кристалл {r0['E_thr'] / 100:.2f} В/см, газ пыли {dust_threshold() / 100:.2f} В/см "
           f"(оценка авторов PK-4 [13]: 1.5 В/см). Плавление кристалла в опытах на МКС при сильном поле — [21, 24].",
           _table(heat, [("нагрев без потока ионов", "tag", "{}"), ("T_d в конце, К", "T_end", "{:.0f}"),
                         ("кристалл через 2 с, %", "fc_pct", "{:.0f}")]),
           f"Критерий [25]: T_пл = {r0['T_melt']:.0f} К. Идеальный кристалл без дефектов можно перегреть: "
           "при 1.3 T_пл он плавится частично, при 1.7 T_пл и выше — целиком.", ""]
    return out


def _table(rows, cols):
    """Таблица для консоли: cols = [(заголовок, ключ, формат)]."""
    def cell(v, f):
        if isinstance(v, (float, np.floating)) and not np.isfinite(v):
            return "—"
        return f.format(v)
    out = [" | ".join(c[0] for c in cols)]
    for r in rows:
        out.append(" | ".join(cell(r[c[1]], c[2]) for c in cols))
    return "\n".join(out)


def _csv(name, rows, keys):
    with open(os.path.join(RESULTS, name), "w", encoding="utf-8-sig") as f:
        f.write(";".join(keys) + "\n")
        for r in rows:
            f.write(";".join(f"{r[k]:.6g}" if isinstance(r[k], (float, np.floating)) else str(r[k])
                             for k in keys) + "\n")


def run_experiments(workers=None, only=None):
    from concurrent.futures import ProcessPoolExecutor
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"axes.grid": True, "grid.alpha": 0.3, "axes.titlesize": 10,
                         "axes.titleweight": "bold", "axes.labelsize": 9, "legend.fontsize": 8})
    os.makedirs(RESULTS, exist_ok=True)
    t_start = time.time()
    if only == "E9":                                   # только плазменный кристалл
        print("\n".join(_experiment_crystal(plt, workers)))
        print(f"Готово за {time.time() - t_start:.0f} с. Таблицы и графики — в папке results/.")
        return
    N = 65536
    base = PICParams(npart=N).__dict__
    VB, NP = 1.0e7, 1.0e16
    alphas = [0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1]
    vbs = [5e6, 1e7, 2e7, 5e7, 1e8, 1.5e8, 2e8, 2.4e8, 2.7e8]
    jobs = [(dict(base, alpha=0.01, seed_other=1.0), "E1 пучок", 1.2),
            (dict(base, scenario="two_stream", seed_other=1.0), "E1 встречные", 1.2),
            (dict(base, alpha=0.01, vb=2.4e8, seed_other=1.0), "E1 0.8c", 1.2)]
    jobs += [(dict(base, alpha=a), "E2", 3.5) for a in alphas]
    jobs += [(dict(base, vb=v), "E3", 2.0) for v in vbs]
    jobs += [(dict(base, alpha=a), "E4", 6.0) for a in (0.002, 0.005, 0.01, 0.02, 0.05, 0.1)]
    jobs += [(dict(base, dt_wp=d), f"E5 ω_pΔt = {d}", 2.5) for d in (0.05, 0.1, 0.2, 0.4)]
    jobs += [(dict(base, ng=g), f"E5 N_g = {g}", 2.5) for g in (256, 512, 1024, 2048)]
    jobs += [(dict(base, npart=n), f"E5 N = {n}", 2.5) for n in (8192, 16384, 32768, 65536, 131072)]
    ion_jobs = [(dict(base, ion="none"), "ионы неподвижны", 2000), (dict(base, ion="H+"), "ионы H⁺", 2000),
                (dict(base, ion="H+", ng=2048), "ионы H⁺, сетка вдвое мельче (контроль)", 2000)]
    dust_jobs = [(dict(), "PK-4", 3.0), (dict(E=300.0), "E = 3 В/см", 3.0), (dict(E=400.0), "E = 4 В/см", 3.0),
                 (dict(p=30.0), "p = 30 Па", 3.0), (dict(E=150.0), "E = 1.5 В/см (ниже порога)", 2.0),
                 (dict(collisions=False), "без газа", 1.5)]
    print(f"Запуск {len(jobs) + len(ion_jobs) + len(dust_jobs)} расчётов…", flush=True)
    with ProcessPoolExecutor(max_workers=workers or os.cpu_count() or 2) as ex:
        f_ion = [ex.submit(_job_ions, j) for j in ion_jobs]
        f_dust = [ex.submit(_job_dust, j) for j in dust_jobs]
        res = list(ex.map(_job, jobs))
        res_ion = [f.result() for f in f_ion]
        res_dust = [f.result() for f in f_dust]
    by = lambda pre: [r for r in res if r["tag"].startswith(pre)]
    for r in res:
        r["err"] = (r["gamma_meas"] / r["gamma_th"] - 1) * 100
    out = []

    # ---------------------------------------------------------------- E1
    fig, axs = plt.subplots(1, 3, figsize=(14, 3.8))
    rows1 = []
    for ax, r, title in zip(axs, by("E1"), ("пучок в плазме, n_b/n_p = 0.01, v_b = 10⁷ м/с",
                                            "встречные пучки ±v_b/2", "релятивистский пучок, v_b = 0.8c")):
        sp = (two_stream_species(NP, VB) if "встречные" in r["tag"] else
              beam_plasma_species(NP, 0.01, r["vb"], 3e4))
        k = np.linspace(0.02, 2.6, 400) * r["k_main"]
        _, g = fluid_growth(k, cold(sp))           # на рисунке — уравнение из задания;
        ax.plot(k, g, color="#6250d6", label="теория (уравнение [1])")   # в таблице — точная теория
        ax.plot([m["k"] for m in r["modes"]], [m["g"] for m in r["modes"]], "o", color="#1baf7a",
                label="расчёт частиц (PIC)")
        ax.set(title=title, xlabel="волновое число k, рад/м", ylabel="инкремент γ, с⁻¹")
        ax.legend()
        for m in r["modes"]:
            rows1.append(dict(case=r["tag"][3:], k=m["k"], g_th=m["g_th"], g=m["g"],
                              err=(m["g"] / m["g_th"] - 1) * 100))
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, "E1_gamma_k.png"), dpi=150)
    plt.close(fig)
    _csv("E1_gamma_k.csv", rows1, ["case", "k", "g_th", "g", "err"])
    out += ["E1. Инкремент γ(k): расчёт частиц против теории",
            _table(rows1, [("случай", "case", "{}"), ("k, рад/м", "k", "{:.1f}"), ("γ теория, с⁻¹", "g_th", "{:.4e}"),
                           ("γ PIC, с⁻¹", "g", "{:.4e}"), ("ошибка, %", "err", "{:+.2f}")]), ""]

    # ---------------------------------------------------------------- E2
    r2 = sorted(by("E2"), key=lambda r: r["alpha"])
    _csv("E2_saturation_alpha.csv", r2, ["alpha", "gamma_th", "gamma_meas", "err", "t_sat", "g_tsat", "ln_ratio",
                                         "E_sat", "E_trap", "wB_over_g", "energy_err"])
    a = np.array([r["alpha"] for r in r2])
    Es = np.array([r["E_sat"] for r in r2])
    slope = np.polyfit(np.log(a), np.log(Es), 1)[0]
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.8))
    axs[0].loglog(a, Es, "o", color="#1baf7a", label="расчёт частиц (PIC)")
    axs[0].loglog(a, [r["E_trap"] for r in r2], "-", color="#6250d6", label="теория захвата [3]")
    axs[0].set(title="Поле насыщения", xlabel="n_b/n_p", ylabel="E_sat, В/м")
    axs[0].legend()
    axs[1].semilogx(a, [r["wB_over_g"] for r in r2], "o-", color="#eb6834")
    axs[1].axhline(np.sqrt(C_TRAP), ls="--", color="gray", label="1.77")
    axs[1].set(title="Отношение ω_B/γ при насыщении", xlabel="n_b/n_p", ylabel="ω_B/γ", ylim=(1, 2.5))
    axs[1].legend()
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, "E2_saturation_alpha.png"), dpi=150)
    plt.close(fig)
    out += ["E2. Таблица амплитуд насыщения (n_p = 10¹⁶ м⁻³, v_b = 10⁷ м/с)",
            _table(r2, [("n_b/n_p", "alpha", "{:g}"), ("γ теория, с⁻¹", "gamma_th", "{:.3e}"),
                        ("γ PIC, с⁻¹", "gamma_meas", "{:.3e}"), ("ошибка γ, %", "err", "{:+.2f}"),
                        ("t_sat, с", "t_sat", "{:.3g}"), ("γ·t_sat", "g_tsat", "{:.1f}"),
                        ("ln(E_sat/E₀)", "ln_ratio", "{:.1f}"), ("E_sat PIC, В/м", "E_sat", "{:.0f}"),
                        ("E_sat захват, В/м", "E_trap", "{:.0f}"), ("ω_B/γ", "wB_over_g", "{:.2f}"),
                        ("невязка энергии", "energy_err", "{:.1e}")]),
            f"Закон: E_sat ∝ (n_b/n_p)^{slope:.2f}. Время до насыщения задано затравкой 10⁻⁴: "
            f"γ·t_sat того же порядка, что ln(E_sat/E₀) ≈ 10–12 (с точностью до нескольких единиц "
            f"из-за начального переходного процесса).", ""]

    # ---------------------------------------------------------------- E3
    r3 = sorted(by("E3"), key=lambda r: r["vb"])
    for r in r3:
        r["beta"] = r["vb"] / C_LIGHT
        r["gb"] = float(lorentz_gamma(r["vb"]))
        r["ggb"] = r["gamma_meas"] * r["gb"] / r["wpe"]
    _csv("E3_saturation_vb.csv", r3, ["vb", "beta", "gb", "gamma_th", "gamma_meas", "err", "ggb", "E_sat", "E_trap"])
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.8))
    v = np.array([r["vb"] for r in r3])
    axs[0].semilogx(v, [r["gamma_meas"] for r in r3], "o", color="#1baf7a", label="расчёт частиц")
    axs[0].semilogx(v, [r["gamma_th"] for r in r3], "-", color="#6250d6", label="теория (с mγ_b³ [4])")
    axs[0].set(title="Инкремент падает при v_b → c", xlabel="скорость пучка v_b, м/с", ylabel="γ, с⁻¹")
    axs[0].legend()
    axs[1].loglog(v, [r["E_sat"] for r in r3], "o", color="#1baf7a", label="расчёт частиц")
    axs[1].loglog(v, [r["E_trap"] for r in r3], "-", color="#6250d6", label="теория захвата [3]")
    axs[1].set(title="Поле насыщения", xlabel="скорость пучка v_b, м/с", ylabel="E_sat, В/м")
    axs[1].legend()
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, "E3_saturation_vb.png"), dpi=150)
    plt.close(fig)
    out += ["E3. Скорость пучка до 0.9c (n_b/n_p = 0.01)",
            _table(r3, [("v_b, м/с", "vb", "{:.2e}"), ("v_b/c", "beta", "{:.3f}"), ("γ_b", "gb", "{:.3f}"),
                        ("γ теория, с⁻¹", "gamma_th", "{:.3e}"), ("γ PIC, с⁻¹", "gamma_meas", "{:.3e}"),
                        ("ошибка, %", "err", "{:+.2f}"), ("γ·γ_b/ω_p", "ggb", "{:.4f}"),
                        ("E_sat PIC, В/м", "E_sat", "{:.3e}"), ("E_sat захват, В/м", "E_trap", "{:.3e}")]), ""]

    # ---------------------------------------------------------------- E4
    r4 = sorted(by("E4"), key=lambda r: r["alpha"])
    for r in r4:
        r["ratio"] = r["WE_ql_frac"] / r["WE_end_frac"]
        r["sat_pc"], r["end_pc"] = 100 * r["main_sat"], 100 * r["main_end"]
    _csv("E4_turbulence_quasilinear.csv", r4, ["alpha", "sat_pc", "end_pc", "v1", "v2", "WE_end_frac",
                                               "WE_ql_frac", "ratio"])
    fig, axs = plt.subplots(1, 2, figsize=(12, 3.8))
    a = np.array([r["alpha"] for r in r4])
    ax = axs[0]
    ax.semilogx(a, [r["sat_pc"] for r in r4], "o-", color="#6250d6", label="в момент насыщения")
    ax.semilogx(a, [r["end_pc"] for r in r4], "s-", color="#eb6834", label="в конце счёта (6·t_sat)")
    ax.set(title="Доля энергии поля в главной волне", xlabel="n_b/n_p", ylabel="%", ylim=(0, 105))
    ax.legend()
    ax = axs[1]
    ax.semilogx(a, [r["WE_end_frac"] for r in r4], "o-", color="#1baf7a", label="расчёт частиц: поле в конце")
    ax.semilogx(a, [r["WE_ql_frac"] for r in r4], "s--", color="#6250d6", label="квазилинейная теория [6]")
    ax.set(title="Энергия поля после насыщения", xlabel="n_b/n_p", ylabel="W_E / K_b0 (доля энергии пучка)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, "E4_turbulence_quasilinear.png"), dpi=150)
    plt.close(fig)
    s_pc, e_pc = [r["sat_pc"] for r in r4], [r["end_pc"] for r in r4]
    out += ["E4. Переход в турбулентный режим и квазилинейная теория (W_E — энергия поля, "
            "K_b0 — начальная энергия пучка)",
            _table(r4, [("n_b/n_p", "alpha", "{:g}"), ("в главной волне при насыщении, %", "sat_pc", "{:.0f}"),
                        ("в главной волне в конце, %", "end_pc", "{:.0f}"),
                        ("v₁, м/с", "v1", "{:.3e}"), ("v₂, м/с", "v2", "{:.3e}"),
                        ("W_E/K_b0 PIC", "WE_end_frac", "{:.4f}"), ("W_E/K_b0 теория", "WE_ql_frac", "{:.4f}"),
                        ("теория/PIC", "ratio", "{:.2f}")]),
            f"При насыщении в главной волне {min(s_pc):.0f}–{max(s_pc):.0f} % энергии поля: одна волна "
            f"захватила пучок (вихри на фазовом портрете). К концу счёта в ней {min(e_pc):.0f}–{max(e_pc):.0f} %: "
            f"энергия разошлась по многим волнам — это переход в турбулентный режим. Пучок при этом "
            f"расплывается в плато f(v) от v₁ до v₂ — его и описывает квазилинейная теория [6].", ""]

    # ---------------------------------------------------------------- E5
    r5 = by("E5")
    for r in r5:
        r["param"] = r["tag"][3:]
    _csv("E5_numerics.csv", r5, ["param", "gamma_meas", "err", "E_sat", "energy_err", "wall"])
    out += ["E5. Точность численной схемы (меняется один параметр; база: ω_pΔt = 0.1, N_g = 1024, N = 65536)",
            _table(r5, [("вариант", "param", "{}"), ("γ PIC, с⁻¹", "gamma_meas", "{:.4e}"),
                        ("ошибка γ, %", "err", "{:+.2f}"), ("E_sat, В/м", "E_sat", "{:.0f}"),
                        ("невязка энергии", "energy_err", "{:.1e}")]), ""]

    # ---------------------------------------------------------------- E6
    fig, axs = plt.subplots(1, 2, figsize=(12, 3.9))
    for r, col, ls in zip(res_ion, ("#2a78d6", "#c2407a", "black"), ("-", "-", ":")):
        axs[0].semilogy(r["t"] * r["wpe"], r["WE"], ls, color=col, label=r["tag"])
    axs[0].set(title="Энергия поля: с ионами она падает", xlabel="время t·ω_p", ylabel="W_E / K_b0")
    axs[0].legend()
    ri = res_ion[1]
    im = axs[1].imshow(ri["NI"].T * 100, origin="lower", aspect="auto", cmap="RdBu_r", vmin=-25, vmax=25,
                       extent=[ri["T"][0] * ri["wpe"], ri["T"][-1] * ri["wpe"], 0, ri["L"] * 1e3])
    axs[1].set(title="Концентрация ионов δn_i/n_i, %: синие полосы — каверны", xlabel="время t·ω_p",
               ylabel="координата x, мм")
    axs[1].grid(False)
    fig.colorbar(im, ax=axs[1], label="δn_i/n_i, %")
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, "E6_ions_cavitons.png"), dpi=150)
    plt.close(fig)
    out += ["E6. Подвижные ионы H⁺ и каверны (n_b/n_p = 0.01, счёт до 2000/ω_p)"]
    for r in res_ion:
        cav = f"t·ω_p = {r['t_cav'] * r['wpe']:.0f}" if np.isfinite(r["t_cav"]) else "не появились"
        out.append(f"  {r['tag']} (Δx = {r['dx_lD']:.2f} λ_D): энергия поля упала в {r['drop']:.1f} раза; "
                   f"нагрев электронов плазмы {r['heat_e']:.3f} K_b0; самая глубокая яма концентрации "
                   f"{r['dn_min'] * 100:+.0f} %; каверны: {cav}; невязка энергии {r['energy_err']:.1e}")
    out.append("")

    # ---------------------------------------------------------------- E7
    rows7 = []
    for al in (0.001, 0.01, 0.1):
        for a0 in (1e-7, 1e-9):
            C, wbg, gt = single_wave_saturation(al, a0=a0)
            rows7.append(dict(alpha=al, a0=a0, C=C, wbg=wbg, gt=gt))
    _csv("E7_single_wave.csv", rows7, ["alpha", "a0", "C", "wbg", "gt"])
    out += ["E7. Одноволновая модель [3]: константа насыщения C = (ω_B/γ)²",
            _table(rows7, [("n_b/n_p", "alpha", "{:g}"), ("затравка a₀", "a0", "{:.0e}"),
                           ("C", "C", "{:.4f}"), ("ω_B/γ", "wbg", "{:.4f}"), ("γ·t_sat", "gt", "{:.1f}")]),
            "C не зависит ни от n_b/n_p, ни от затравки; γ·t_sat от затравки зависит.", ""]

    # ---------------------------------------------------------------- E8
    lo, hi = PK4_MEASURED["v_ph"]
    for r in res_dust:
        r["err_g"] = (r["g"] / r["g_th"] - 1) * 100 if r["g_th"] > 0 else float("nan")
        r["err_w"] = (r["w"] / r["w_th"] - 1) * 100 if r["g_th"] > 0 else float("nan")
    _csv("E8_dust_pk4.csv", res_dust, ["tag", "E", "p", "gas", "g_th", "g", "err_g", "w_th", "w", "err_w",
                                       "v_lin", "v_crest", "A_sat", "n_max"])
    thr = [dict(p=p_, E_thr=dust_threshold(p=p_) / 100) for p_ in PK4["p_values"]]
    _csv("E8_threshold.csv", thr, ["p", "E_thr"])
    r0 = res_dust[0]
    fig, axs = plt.subplots(1, 4, figsize=(18, 4.0))
    ax = axs[0]
    win = (r0["T"] >= 0.3) & (r0["T"] <= 1.3)              # секунда вокруг насыщения
    ax.imshow(r0["ND"][win], origin="lower", aspect="auto", cmap="gray", vmin=0, vmax=3,
              extent=[0, r0["L"] * 1e3, r0["T"][win][0], r0["T"][win][-1]])
    ax.set(title="n_d(x, t): «как видит камера», PK-4", xlabel="координата x, мм", ylabel="время t, с")
    ax.grid(False)
    d1, d0 = dust_plasma(), dust_plasma(collisions=False)
    kk = np.linspace(0.02, 1.6, 300) * dust_most_unstable(d0)[0]
    w1, w0 = dust_omega(kk, d1), dust_omega(kk, d0)
    ax = axs[1]
    ax.plot(kk * 1e-3, w0.imag, "--", color="0.5", label="теория без газа")
    ax.plot(kk * 1e-3, w1.imag, color="#6250d6", label="теория с газом [15–17]")
    ax.plot([m["k"] * 1e-3 for m in r0["modes"]], [m["g"] for m in r0["modes"]], "o", color="#1baf7a",
            label="расчёт частиц")
    ax.axhline(0, color="k", lw=0.8)
    ax.set(title="Инкремент γ(k), E = 2.4 В/см, 40 Па", xlabel="k, рад/мм", ylabel="γ, с⁻¹")
    ax.legend()
    ax = axs[2]
    ax.plot(kk * 1e-3, w1.real / kk * 1e3, color="#6250d6", label="линейная теория с газом")
    ax.plot(kk * 1e-3, w0.real / kk * 1e3, "--", color="0.5", label="линейная теория без газа")
    ax.plot([PK4_MEASURED["k"] * 1e-3] * 2, [lo * 1e3, hi * 1e3], color="#eb6834", lw=5, label="МКС [13]")
    for r in res_dust:
        if np.isfinite(r["v_crest"]) and r["gas"] == "да":
            ax.plot(PK4_MEASURED["k"] * 1e-3 + 0.3, r["v_crest"], "*", ms=10, label=f"гребни: {r['tag']}")
    ax.set(title="Скорость волны: теория, расчёт, МКС", xlabel="k, рад/мм", ylabel="v_ф, мм/с", ylim=(0, 45))
    ax.legend(fontsize=7)
    ax = axs[3]
    Es = np.linspace(0.1, 4.5, 60) * 100
    for p_, c in ((30.0, "#1baf7a"), (40.0, "#6250d6"), (60.0, "#eb6834")):
        ax.plot(Es / 100, [dust_most_unstable(dust_plasma(p=p_, E=E_), n=400)[1] for E_ in Es], color=c,
                label=f"с газом, {p_:g} Па")
    ax.plot(Es / 100, [dust_most_unstable(dust_plasma(E=E_, collisions=False), n=400)[1] for E_ in Es], "--",
            color="0.5", label="без газа")
    ax.axvline(PK4["E"] / 100, color="#eb6834", ls="-.", label="поле на МКС [13]")
    ax.axvline(PK4_MEASURED["E_cr"] / 100, color="#eb6834", ls=":", label="порог, оценка [13]")
    ax.axhline(0, color="k", lw=0.8)
    ax.set(title="Порог по полю: γ_max(E)", xlabel="E, В/см", ylabel="γ_max, с⁻¹")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, "E8_dust_pk4.png"), dpi=150)
    plt.close(fig)
    out += ["E8. Пылевая плазма PK-4 на МКС: расчёт частиц против теории и измерений [13]",
            _table(res_dust, [("случай", "tag", "{}"), ("газ", "gas", "{}"), ("γ теория, с⁻¹", "g_th", "{:.2f}"),
                              ("γ PIC", "g", "{:.2f}"), ("ошибка, %", "err_g", "{:+.1f}"),
                              ("ω теория, с⁻¹", "w_th", "{:.1f}"), ("ω PIC", "w", "{:.1f}"),
                              ("v_ф лин. (k=3.9/мм), мм/с", "v_lin", "{:.1f}"),
                              ("v гребней, мм/с", "v_crest", "{:.1f}"), ("max n_d/n_d0", "n_max", "{:.1f}")]),
            f"Измерено на МКС [13]: v_ф = {lo * 1e3:.0f}–{hi * 1e3:.0f} мм/с при k = 3.9 рад/мм, "
            f"трение ν_dn = {PK4_MEASURED['nu_dn']:.0f} с⁻¹ (в модели {d1['nu_dn']:.0f}), порог по полю ≈ "
            f"{PK4_MEASURED['E_cr'] / 100:.2f} В/см (оценка авторов), поле в опыте {PK4['E'] / 100:g} В/см.",
            "Порог по полю в модели (с газом), В/см: " +
            ", ".join(f"{r['p']:g} Па → " + (f"{r['E_thr']:.2f}" if np.isfinite(r["E_thr"]) else "нет до 50")
                      for r in thr), ""]

    # ---------------------------------------------------------------- E9
    out += _experiment_crystal(plt, workers)

    # ---------------------------------------------------------------- F1
    s = PIC(PICParams(npart=N))
    tr = StageTracker(s)
    fig, axs = plt.subplots(1, 4, figsize=(16, 3.6), sharey=True)
    marks = iter([(20, "1. Затравка"), (55, "2. Линейный рост"), (72, "3. Захват"), (140, "4. Насыщение, вихри")])
    t_want, title = next(marks)
    want = 1
    while True:
        s.step(10)
        tr.update()
        if s.t * s.wpe >= t_want:
            ax = axs[want - 1]
            for sort, col, ms in ((0, "#2a78d6", 0.05), (1, "#eb6834", 0.15)):
                ax.plot(s.x[s.sl[sort]][::2] * 1e3, s.v[s.sl[sort]][::2] / 1e6, ",", color=col, ms=ms)
            ax.set(title=f"{title}: t = {s.t * 1e9:.1f} нс", xlabel="координата x, мм", ylim=(-6, 17.5))
            try:
                t_want, title = next(marks)
                want += 1
            except StopIteration:
                break
    axs[0].set_ylabel("скорость v, 10⁶ м/с")
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, "F1_stages.png"), dpi=150)
    plt.close(fig)
    print("\n".join(out))
    print(f"Готово за {time.time() - t_start:.0f} с. Таблицы и графики — в папке results/.")


# =============================================================================
# 10. АВТОМАТИЧЕСКИЕ ПРОВЕРКИ:  python3 beam_plasma.py --test
# =============================================================================
N_P, VB = 1.0e16, 1.0e7
WP = float(plasma_frequency(N_P))


def test_plasma_parameters():
    """Справочные формулы [9]: f_p = 8.98·√n Гц, λ_D = 69·√(T/n) м, ν_ei."""
    assert abs(WP / (2 * np.pi) / (8.9787 * np.sqrt(N_P)) - 1) < 1e-3
    assert abs(debye_length(N_P, 3e4) / (69.01 * np.sqrt(3e4 / N_P)) - 1) < 1e-3
    T_eV = 3e4 * K_B / E_CHARGE
    nrl = 2.91e-12 * N_P * coulomb_logarithm(N_P, 3e4) / T_eV ** 1.5
    assert abs(collision_frequency_ei(N_P, 3e4) / nrl - 1) < 5e-3
    assert fmt(8.98e8, "Гц") == "898 МГц" and fmt(1.2e-4, "м") == "120 мкм"


def test_roots_satisfy_dispersion_relation():
    """Каждый из 4 корней обращает уравнение в ноль (и для релятивистского пучка)."""
    for vb in (1e7, 2.5e8):
        sp = beam_plasma_species(N_P, 0.01, vb)
        gb = float(lorentz_gamma(vb))
        k = np.array([0.5, 1.0, 1.5]) * WP / vb
        r = fluid_roots(k, sp)
        for i in range(k.size):
            w = r[i]
            D = 1 - WP ** 2 / w ** 2 - 0.01 * WP ** 2 / gb ** 3 / (w - k[i] * vb) ** 2
            assert np.abs(D).max() < 1e-8


def test_weak_beam_formula():
    """Формула слабого пучка [3] сходится к точному решению при n_b/n_p → 0;
    оценка из подсказки отличается от точного решения множителем 2^{1/3} (на 26 %)."""
    for a in (1e-6, 1e-5):
        g = most_unstable(beam_plasma_species(N_P, a, VB))[1]
        assert abs(gamma_weak_beam(a, WP) / g - 1) < 0.01
        assert abs(gamma_hint(a, WP) / g - 2 ** (1 / 3)) < 0.02


def test_known_value():
    """n_b/n_p = 0.01: γ_max/ω_p = 0.1365 (по точному решению)."""
    assert abs(most_unstable(beam_plasma_species(N_P, 0.01, VB))[1] / WP - 0.1365) < 5e-4


def test_relativistic_growth():
    """Релятивистский пучок [4]: γ_max·γ_b почти не зависит от v_b."""
    g = [most_unstable(beam_plasma_species(N_P, 0.01, v))[1] * float(lorentz_gamma(v)) for v in (1e7, 2e8, 2.7e8)]
    assert max(g) / min(g) < 1.05


def test_two_stream():
    """Встречные пучки: γ_max = ω_p1/2, где ω_p1 — плазменная частота одного пучка
    (по полной плотности это ω_p,полн/(2√2))."""
    g = most_unstable(two_stream_species(N_P, VB))[1]
    assert abs(g / (WP / 2) - 1) < 1e-3


def test_kinetic_equals_fluid_for_cold_beam():
    """Функция Z [5]: при малой температуре кинетическая теория совпадает с холодной."""
    sp = beam_plasma_species(N_P, 0.01, VB, T_e=10.0)
    k, g, _ = most_unstable(cold(sp))
    gk = kinetic_growth_curve(np.array([0.99, 1.0, 1.01]) * k, sp)[1][1]
    assert abs(gk / g - 1) < 1e-3


def test_charge_deposit():
    """Взвешивание CIC [7] сохраняет заряд: плазма в целом нейтральна."""
    s = PIC(PICParams(npart=4096))
    assert abs(s.rho.sum()) * s.dx < 1e-9 * E_CHARGE * N_P * s.L
    ne = (s.dens_grid[0] + s.dens_grid[1]).sum() * s.dx
    assert abs(ne / ((s.dens[0] + s.dens[1]) * s.L) - 1) < 1e-12


def test_pic_growth_and_conservation():
    """Расчёт частиц: γ — в пределах 2 % от теории; импульс сохраняется точно,
    энергия — лучше 1 %; насыщение около 19 кВ/м, как в теории захвата [3];
    в момент насыщения больше 90 % энергии поля — в главной волне."""
    s = PIC(PICParams(npart=16384))
    tr = StageTracker(s)
    while s.t * s.wpe < 130:
        s.step(20)
        tr.update()
    assert abs(tr.gamma_meas / s.gamma_ref - 1) < 0.02
    h = s.hist
    dm = h["diag"]                         # энергия и импульс посчитаны раз в 5 шагов
    assert dm.sum() >= h["t"].size // 5
    P = h["P"][dm].sum(1)
    assert np.abs(P - P[0]).max() < 1e-9 * abs(h["P"][0, 1])
    tot = h["WE"][dm] + h["K"][dm].sum(1)
    assert np.abs(tot - tot[0]).max() / s.K0_beam < 0.01
    assert tr.sat is not None and 0.9 < tr.sat["A"] / tr.A_trap < 1.3 and 1e4 < tr.sat["A"] < 3e4
    assert EPS0 * tr.sat["A"] ** 2 / 4 / tr.sat["WE"] > 0.9    # при насыщении поле — в одной волне


def test_pic_relativistic():
    """v_b = 0.67c: γ совпадает с теорией (с mγ³ [4]), скорости не превышают c."""
    s = PIC(PICParams(npart=16384, vb=2.0e8))
    tr = StageTracker(s)
    while s.t * s.wpe < 170:
        s.step(20)
        tr.update()
    assert abs(tr.gamma_meas / s.gamma_ref - 1) < 0.03 and np.abs(s.v).max() < C_LIGHT


def test_separatrix():
    """Сепаратриса при v ≪ c: полуширина ямы 2√(eE₀/(mk))."""
    E0, k = 1e4, 600.0
    vu, vd = separatrix(np.array([-np.pi / 2 / k]), E0, k, 0.0, 1e7)
    assert abs((vu[0] - vd[0]) / 2 / (2 * np.sqrt(E_CHARGE * E0 / (M_E * k))) - 1) < 1e-3


def test_ions_make_cavities():
    """Подвижные ионы H⁺: после насыщения в концентрации появляются ямы (каверны)."""
    s = PIC(PICParams(npart=16384, ion="H+"))
    tr = StageTracker(s)
    while s.t * s.wpe < 700 and tr.stage < 4:
        s.step(50)
        tr.update()
    assert tr.stage == 4 and s.ion_perturbation().min() < -0.05


def test_single_wave_constant():
    """Одноволновая модель [3] даёт C = (ω_B/γ)² ≈ 3.12 (±1 %), и записанная в программе
    константа C_TRAP совпадает с ней; от n_b/n_p число не зависит."""
    C, wbg, _ = single_wave_saturation(0.01)
    assert abs(C / 3.12 - 1) < 0.01 and abs(C - C_TRAP) < 1e-3 and abs(wbg - 1.767) < 0.005
    assert abs(single_wave_saturation(0.1, n=2048)[0] / C - 1) < 1e-3


def test_window():
    """Окно создаётся и считает; окно «Литература» открывается;
    кнопка открывает окно пылевой плазмы, оно считает, ниже порога волны не растут."""
    import matplotlib
    matplotlib.use("Agg")
    w = MainWindow(PICParams(npart=8192))
    for _ in range(30):
        w.tick()
    for key in PANEL_TEXT:
        w.explain = key
        w.update_artists()
    w.c_opts.set_active(2)                       # ионы подвижны
    assert w.sim.m_i and w.params.n_p == 1e16 and w.params.alpha == 0.01
    for _ in range(10):
        w.tick()
    assert "ν_ei/γ" in w.numbers(w.sim.main_amplitude())
    w.r_scen.set_active(1)                       # встречные пучки
    assert w.params.scenario == "two_stream"
    assert len(w.open_literature().texts) > len(REFERENCES)
    d = w.open_dust()                            # окно пылевой плазмы
    assert not w.running
    d.params = d.params.copy(npart=8192)
    d.reset()
    for _ in range(30):
        d.tick()
    for key in DUST_PANEL_TEXT:
        d.explain = key
        d.update_artists()
    assert "МКС" in d.numbers()
    d.c_opts.set_active(0)                       # без столкновений с газом
    assert not d.params.collisions and d.sim.gamma_ref > 0
    d.s_E.s.set_val(d.s_E.index(100.0))          # 1 В/см — ниже порога
    d.reset()
    assert d.sim.gamma_ref > 0                   # без газа порога нет
    d.c_opts.set_active(0)                       # снова с газом
    assert d.params.collisions and d.sim.gamma_ref < 0 and "порога" in d.status
    c = w.open_crystal()                         # окно «Плазменный кристалл» из главного окна
    for _ in range(20):
        c.tick()
    for key in CRYSTAL_PANEL_TEXT:
        c.explain = key
        c.update_artists()
    assert "МКС" in c.numbers() and c.sim.N == 1404 and c.sim.t > 0
    c.s_E.s.set_val(c.s_E.index(100.0))          # поле ниже порога — на ходу, без сброса пылинок
    t_before = c.sim.t
    c.apply_live()
    assert c.sim.p.E == 100.0 and c.sim.gamma_ref < 0 and c.sim.t == t_before
    c.r_lat.set_active(1)                        # начать с ГПУ
    assert c.sim.p.lattice == "ГПУ" and c.sim.t == 0
    c.c_opts.set_active(0)                       # «как камера»
    c.tick()
    assert d.open_crystal().params.E == d.params.E


def test_dust_parameters():
    """PK-4 [13]: при n_e → 0 скорость пылевого звука Z_d·√(kT_i/m_d) = 17.1 мм/с, как в [13];
    дрейф ионов 190 м/с при 50 Па и 2.2 В/см [18]; трение Эпштейна [15] отличается от
    измеренного 105 с⁻¹ меньше чем на 10 %."""
    assert abs(dust_plasma(n_e=1e6)["C_RSY"] / PK4_MEASURED["C_RSY"] - 1) < 0.02
    assert abs(dust_plasma(p=50.0, E=220.0)["u_i"] / 190.0 - 1) < 0.01
    assert abs(dust_plasma()["nu_dn"] / PK4_MEASURED["nu_dn"] - 1) < 0.1


def test_dust_quasistatic():
    """Упрощение «ω = 0 в отклике ионов»: корень полного уравнения ε(ω, k) = 0, найденный
    методом Ньютона (ω стоит и в χ_i), совпадает с формулой dust_omega лучше 10⁻³."""
    d = dust_plasma()

    def eps(w, k):
        s_ = np.sqrt(2.0) * k * d["v_Ti"]
        z = (w - k * d["u_i"] + 1j * d["nu_in"]) / s_
        Z = 1j * np.sqrt(np.pi) * wofz(z)
        chi_i = (1 + z * Z) / (1 + 1j * d["nu_in"] / s_ * Z) / (k * d["lambda_Di"]) ** 2
        return 1 + 1 / (k * d["lambda_De"]) ** 2 + chi_i - d["w_pd"] ** 2 / (w * (w + 1j * d["nu_dn"]))
    for k in (2e3, 6.4e3, 1.5e4):
        w = z = complex(dust_omega(k, d))
        for _ in range(30):
            h = 1e-6 * abs(z)
            z -= eps(z, k) * h / (eps(z + h, k) - eps(z, k))
        assert abs(z / w - 1) < 1e-3


def test_dust_threshold():
    """С газом порог по полю 1.5–2 В/см (в опыте поле 2.4 В/см, оценка порога в [13] — 1.5 В/см);
    без газа волна растёт при любом поле — порога нет."""
    assert 150.0 < dust_threshold() < 200.0
    assert dust_most_unstable(dust_plasma(E=100.0))[1] < 0
    assert dust_most_unstable(dust_plasma(E=50.0, collisions=False))[1] > 0


def test_dust_pic_growth():
    """Расчёт частиц для пыли: инкремент и частота главной волны — в пределах 3 % и 1 % от
    теории; на нелинейной стадии гребни бегут со скоростью из диапазона, измеренного на
    МКС: 16–33 мм/с [13]."""
    s = DustPIC(DustParams(npart=16384))
    tr = DustTracker(s)
    while s.t < 1.5:
        s.step(20)
        tr.update()
    assert abs(tr.gamma_meas / s.gamma_ref - 1) < 0.03 and abs(tr.omega_meas / s.omega_ref - 1) < 0.01
    lo, hi = PK4_MEASURED["v_ph"]
    assert tr.stage >= 3 and lo < tr.v_crest < hi


def test_crystal_lattice_order():
    """Идеальные решётки ящика: q4, q6 совпадают с табличными для ГЦК и ГПУ [27, 28], все
    пылинки «кристаллические» [29] и отнесены к своей решётке; первый пик g(r) — у ближайшего
    соседа r = 2^(1/6)·Δ (плотная упаковка при концентрации n_d)."""
    for kind, lab in (("ГЦК", 0), ("ГПУ", 1)):
        x, L = close_packed_lattice(1e11, 13, 9, 6, kind)
        assert abs(len(x) / np.prod(L) / 1e11 - 1) < 1e-9
        q4, q6, nb = bond_order(x, L)
        assert np.allclose(q4, LATTICE_Q[kind][0], atol=2e-3) and np.allclose(q6, LATTICE_Q[kind][1], atol=2e-3)
        assert (nb == 12).all() and (classify_structure(q4, q6, nb) == lab).all()
    s = CrystalMD(CrystalParams())
    r, g = s.pair_correlation()
    assert abs(r[np.argmax(g)] / 2 ** (1 / 6) - 1) < 0.03


def test_yukawa_melting_line():
    """Критерий плавления Ваулиной–Храпака [25] Γ* = 106 совпадает с расчётами Хамагучи
    и др. [26] при κ_a = 1, 2, 3 лучше 4 % (пересчёт: Δ = (4π/3)^(1/3)·a). Для PK-4 Γ* ≈ 420 —
    кристалл, как и наблюдают на МКС [20, 24]."""
    f = (4 * np.pi / 3) ** (1 / 3)
    for ka, gm in HAMAGUCHI_MELT:
        assert abs(melting_gamma(f * ka) * f / gm - 1) < 0.04
    s = CrystalMD(CrystalParams())
    assert 3.2 < s.coupling["kappa"] < 3.6 and 380 < s.coupling["Gamma_star"] < 460
    assert 1100 < s.T_melt < 1300


def test_crystal_wave_theory():
    """Теория волн раздела 8: если вместо решёточной частоты взять «газ пыли»
    Ω_L² = ω_pd²/ε_s, уравнение совпадает с уравнением раздела 7 (dust_omega). В кристалле
    Ω_L ниже на 15–40 % [36, 37], поэтому γ_max и порог по полю — выше и ниже соответственно."""
    s = CrystalMD(CrystalParams())
    d = s.d
    k = np.array([2e3, 6.4e3, 1.2e4])
    keep = s.lattice_omega2
    s.lattice_omega2 = lambda kk: d["w_pd"] ** 2 / (1 + 1 / (np.asarray(kk) * s.lam) ** 2)
    w_fluid = s.crystal_omega(k)
    s.lattice_omega2 = keep
    assert np.allclose(w_fluid, dust_omega(k, d), rtol=1e-6)
    k = np.linspace(4e3, 12e3, 5)
    ratio = np.sqrt(s.lattice_omega2(k) * (1 + 1 / (k * s.lam) ** 2)) / d["w_pd"]
    assert ((ratio > 0.6) & (ratio < 0.85)).all()
    assert s.gamma_ref > dust_most_unstable(d)[1] and s.crystal_threshold() < dust_threshold()


def test_crystal_stable_below_threshold():
    """Ниже порога (1 В/см) кристалл стоит: волны не растут, пыль остывает о газ ровно до
    300 К (толчки по флуктуационно-диссипационной теореме [31]), доля кристалла > 95 %."""
    s = CrystalMD(CrystalParams(E=100.0))
    while s.t < 0.6:
        s.step(50)
    s.structure()
    n = s.h_n
    T = s.h_T[:n][s.h_t[:n] > 0.2]
    assert abs(np.nanmean(T) / T_GAS - 1) < 0.05
    assert s.crystal_fraction() > 0.95 and np.abs(s.h_dk[:n]).max() < 0.02


def test_crystal_melts_by_waves():
    """При 2.4 В/см (как в PK-4 [13]) поток ионов раскачивает волну в кристалле: её частота
    совпадает с теорией кристалла до 5 %, инкремент — до 30 % (рост из теплового шума всего
    в ~20 раз; среднее по 6 расчётам — в эксперименте E9). Затем кристалл плавится
    (t ≈ 0.3 с), пыль нагревается выше температуры плавления по [25]."""
    s = CrystalMD(CrystalParams())
    tr = CrystalTracker(s)
    while s.t < 0.6:
        s.step(10)
        tr.update()
    r = [q for q in tr.meas if q["m"] == s.m_main][0]
    assert abs(r["w"] / r["w_th"] - 1) < 0.05 and abs(r["g"] / r["g_th"] - 1) < 0.3
    assert 0.15 < tr.melt_t < 0.5 and tr.stage == 3
    assert np.nanmean(s.h_T[s.h_n - 200:s.h_n]) > 5 * s.T_melt


def run_tests():
    names = [n for n in globals() if n.startswith("test_")]
    ok = fail = 0
    for n in names:
        t0 = time.time()
        try:
            globals()[n]()
            ok += 1
            print(f"  OK    {n}  ({time.time() - t0:.1f} с)")
        except Exception as e:
            fail += 1
            print(f"  FAIL  {n}: {type(e).__name__} {e}")
    print(f"\nпройдено {ok}, ошибок {fail}")
    return fail == 0


# =============================================================================
# 11. ЗАПУСК
# =============================================================================
def main():
    import argparse
    ap = argparse.ArgumentParser(description="Пучково-плазменная неустойчивость (И11), всё в СИ")
    ap.add_argument("--preset", default="lab", choices=["lab", "pk4", "crystal"],
                    help="lab — пучок в лабораторной плазме (по умолчанию), "
                         "pk4 — пылевая плазма (эксперимент PK-4 на МКС), "
                         "crystal — плазменный кристалл и его плавление (опыты на МКС)")
    ap.add_argument("--test", action="store_true", help="автоматические проверки")
    ap.add_argument("--experiments", nargs="?", const="all", choices=["all", "E9"],
                    help="все вычислительные эксперименты; E9 — только плазменный кристалл")
    ap.add_argument("--np", type=float, default=1.0e16, help="концентрация плазмы n_p, м⁻³")
    ap.add_argument("--Te", type=float, default=3.0e4, help="температура электронов T_e, К")
    ap.add_argument("--alpha", type=float, default=0.01, help="n_b/n_p")
    ap.add_argument("--vb", type=float, default=1.0e7, help="скорость пучка v_b, м/с")
    ap.add_argument("--ions", action="store_true", help="подвижные ионы")
    ap.add_argument("--npart", type=int, default=65536, help="макрочастиц каждого сорта (пыли)")
    a = ap.parse_args()
    if a.test:
        sys.exit(0 if run_tests() else 1)
    if a.experiments:
        run_experiments(only=a.experiments)
        return None
    if a.preset == "crystal":
        w = CrystalWindow()
        print("Окно «Плазменный кристалл» открыто. Закройте его, чтобы завершить программу.")
        w.plt.show()
        return w
    if a.preset == "pk4":
        w = DustWindow(DustParams(npart=a.npart))
        print("Окно пылевой плазмы открыто (эксперимент PK-4 на МКС). Закройте его, чтобы завершить программу.")
        w.plt.show()
        return w
    p = PICParams(n_p=a.np, T_e=a.Te, alpha=a.alpha, vb=a.vb, ion="H+" if a.ions else "none", npart=a.npart)
    s = PIC(p.copy(npart=1024))
    print(applicability_text(applicability(a.np, a.Te, a.vb, a.alpha, s.gamma_ref, s.dx)))
    w = MainWindow(p)
    print("Окно модели открыто. Закройте его, чтобы завершить программу.")
    w.plt.show()
    return w


if __name__ == "__main__":
    main()
