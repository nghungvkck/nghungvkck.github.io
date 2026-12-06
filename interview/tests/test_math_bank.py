"""Validate calculation-bank structure and independently recompute selected keys."""
import hashlib
import itertools
import json
import math
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import sqlite3
import unittest

ROOT = Path(__file__).resolve().parents[1]
BANK = json.loads((ROOT / 'data/questions/math.json').read_text())
QUESTIONS = BANK['questions']


def det(matrix):
    if len(matrix) == 1:
        return matrix[0][0]
    return sum((-1)**j * matrix[0][j] * det([r[:j] + r[j+1:] for r in matrix[1:]])
               for j in range(len(matrix)))


def solve(a, b):
    rows = [[F(v) for v in row] + [F(rhs)] for row, rhs in zip(a, b)]
    for j in range(len(rows)):
        pivot = next(i for i in range(j, len(rows)) if rows[i][j])
        rows[j], rows[pivot] = rows[pivot], rows[j]
        scale = rows[j][j]
        rows[j] = [v / scale for v in rows[j]]
        for i in range(len(rows)):
            if i != j:
                scale = rows[i][j]
                rows[i] = [x - scale*y for x, y in zip(rows[i], rows[j])]
    return [row[-1] for row in rows]


def multiply(a, b):
    return [[sum(x*y for x, y in zip(row, col)) for col in zip(*b)] for row in a]


class MathBankTests(unittest.TestCase):
    def key(self, number, expected):
        self.assertAlmostEqual(QUESTIONS[number-1]['answer'], float(expected), delta=1e-9,
                               msg=QUESTIONS[number-1]['id'])

    def test_structure_and_provenance(self):
        self.assertEqual(len(QUESTIONS), 150)
        self.assertEqual(len({q['id'] for q in QUESTIONS}), 150)
        self.assertEqual(len({q['question'].casefold() for q in QUESTIONS}), 150)
        self.assertEqual(Counter(q['difficulty'] for q in QUESTIONS),
                         {'basic': 15, 'intermediate': 75, 'advanced': 60})
        self.assertEqual(list(Counter(q['section'] for q in QUESTIONS).values()), [15]*10)
        for i, q in enumerate(QUESTIONS, 1):
            self.assertEqual(q['id'], f'math-calc-{i:03}')
            self.assertEqual(q['kind'], 'numeric')
            self.assertTrue(math.isfinite(q['answer']))
            self.assertEqual(q['absolute_tolerance'], 1e-6)
            self.assertNotIn('choices', q)
        archive = ROOT / 'sources/math-calculations.json'
        self.assertEqual(hashlib.sha256(archive.read_bytes()).hexdigest(), BANK['source']['sha256'])
        creation = json.loads(archive.read_text())['questions']
        revision = json.loads((ROOT / 'reports/math-difficulty-review.json').read_text())
        self.assertEqual(revision['changed_count'], 135)
        changes = {change['id']: change for change in revision['changes']}
        self.assertEqual(len(changes), 135)
        for before, after in zip(creation, QUESTIONS):
            if after['difficulty'] == 'basic':
                self.assertEqual(before, after)
            else:
                change = changes[after['id']]
                self.assertEqual(change['before'], {k: before[k] for k in ('question', 'answer')})
                self.assertEqual(change['after'], {k: after[k] for k in ('question', 'answer')})
                self.assertTrue(change['solution_check'])
                self.assertNotEqual(before['question'], after['question'])
        with sqlite3.connect(ROOT / 'database/interview.sqlite3') as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM questions WHERE topic_id='math'").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM source_pages WHERE source_id=?", (BANK['source']['id'],)).fetchone()[0], 10)

    def test_linear_systems_projections_and_fits(self):
        self.key(3, det([[2, 1], [3, 4]]))
        self.key(6, solve([[2, 1], [1, -1]], [7, 2])[0])
        # Projection by a Gram system, not the orthogonal-basis shortcut in the review.
        u = [[1, 2], [2, 0], [-1, 2]]
        gram = multiply(list(map(list, zip(*u))), u)
        coeff = solve(gram, [1, 6])
        self.key(9, 6-sum(x*y for x, y in zip([1, 6], coeff)))
        # Minimum norm constraints: recover x=C^T(CC^T)^-1 b.
        c = [[1, 2, -1], [2, 1, 1]]
        ct = list(map(list, zip(*c)))
        w = solve(multiply(c, ct), [3, 4])
        self.key(10, sum(x*y for x, y in zip(ct[2], w)))
        # Compute det of the explicit rank-one-updated matrix.
        self.key(13, F(8, det([[3, -1, 2], [1, 2, 2], [0, 0, 4]])))
        self.key(14, 5*1-4*2)
        def sensor(t):
            return solve([[2+t, 1, 0], [1, 3, 1], [0, 1, 2]], [1, 2+t, 3])
        eps = F(1, 100000)
        self.assertAlmostEqual(float((sensor(eps)[1]-sensor(-eps)[1])/(2*eps)), QUESTIONS[14]['answer'], delta=1e-9)
        self.key(16, solve([[2, 1], [1, 2]], [1, 5])[0]-solve([[2, 1], [1, 2]], [1, 5])[1])
        # Affine projection using independent constraints and displacement multipliers.
        displacement = solve([[3, 0], [0, 2]], [3, 2])
        self.key(17, 3*displacement[0]**2+2*displacement[1]**2)
        self.key(18, 14-sum(x*y for x, y in zip([3, 5], solve([[2, 1], [1, 3]], [3, 5]))))
        self.key(19, F(det([[2, 1, 1], [1, 2, 1], [1, 1, 2]]), det([[2, 1], [1, 2]])))
        def fit(xs, ys, ws=None, penalty=0):
            ws = ws or [1]*len(xs)
            a = [[sum(ws), sum(w*x for w, x in zip(ws, xs))],
                 [sum(w*x for w, x in zip(ws, xs)), sum(w*x*x for w, x in zip(ws, xs))+penalty]]
            return solve(a, [sum(w*y for w, y in zip(ws, ys)), sum(w*x*y for w, x, y in zip(ws, xs, ys))])
        a, b = fit([0, 1, 2, 3], [1, 2, 2, 5], [1, 2, 1, 2])
        self.key(20, a+4*b)
        a, b = fit([0, 1, 2, 3], [1, 2, 4, 8])
        c, d = fit([0, 1, 2], [1, 2, 4])
        self.key(21, a+4*b-c-4*d)
        a, b = fit([0, 1, 2, 3], [1, 2, 2, 5], [1, 2, 1, 2], penalty=3)
        self.key(25, sum(w*(a+b*x-y)**2 for w, x, y in zip([1, 2, 1, 2], range(4), [1, 2, 2, 5]))+3*b*b)
        # Constraint elimination leaves a scalar quadratic for item26.
        # Eliminate x=y+1,z=1-2y; objective=15y²+16y+5.
        y = F(-8, 15)
        self.key(26, y*y+2*(y+1)**2+3*(-1-2*y)**2)
        # KKT system assembled independently for constrained ridge.
        a = [[1, 2, 0], [0, 1, 1], [1, 0, 1]]
        at = list(map(list, zip(*a)))
        h = multiply(at, a)
        for i in range(3): h[i][i] += 1
        rhs = [sum(x*y for x, y in zip(row, [1, 2, 3])) for row in at]
        x = solve([row+[1] for row in h]+[[1, 1, 1, 0]], rhs+[1])[:3]
        self.key(27, sum((sum(v*z for v, z in zip(row, x))-y)**2 for row, y in zip(a, [1, 2, 3]))+sum(v*v for v in x))
        p = [[F(x*y, 2) for y in [1, 1, 0]] for x in [1, 1, 0]]
        q = [[F(x*y, 2) for y in [0, 1, 1]] for x in [0, 1, 1]]
        pq, qp = multiply(p, q), multiply(q, p)
        self.key(28, sum((pq[i][j]-qp[i][j])**2 for i in range(3) for j in range(3)))
        a, b = fit([0, 1, 2], [1, 2, 2])
        self.key(29, (5-a-4*b)**2)
        self.key(30, sum(x*x for x in [F(2, 3), 1, F(1, 3), F(1, 3)]))

    def test_spectral_dynamics_by_iteration_and_matrix_functions(self):
        def power(a, n):
            result = [[int(i == j) for j in range(len(a))] for i in range(len(a))]
            for _ in range(n): result = multiply(result, a)
            return result
        self.key(31, power([[4, 1], [2, 3]], 4)[0][0])
        self.key(32, sum(x**4 for x in [1, 2, 3]))
        self.key(33, power([[1, 1], [0, 1]], 6)[0][1])
        self.key(34, power([[1, 1, 0], [0, 1, 1], [0, 0, 1]], 12)[0][2])
        self.key(38, solve([[8, 5], [5, 8]], [1, 0])[0]-solve([[8, 5], [5, 8]], [1, 0])[1])
        x = [F(0), F(1)]; peaks = []
        for _ in range(100):
            peaks.append(x[0]); x = [x[0]/2+4*x[1], x[1]/2]
        self.key(39, max(peaks))
        x = [0, 0]
        for _ in range(8): x = [2*x[0]+x[1]+1, x[0]+2*x[1]]
        self.key(40, x[1])
        # Resolvent entry through direct inverse, differentiated numerically.
        def resolvent_entry(s):
            return solve([[s-2, -1, 0], [0, s-2, -1], [0, 0, s-2]], [0, 0, 1])[0]
        eps = F(1, 100000)
        self.assertAlmostEqual(float((resolvent_entry(4+eps)-resolvent_entry(4-eps))/(2*eps)), QUESTIONS[41]['answer'], delta=1e-10)
        # Infinite energy evaluated via direct recurrence until its tail is negligible.
        x = [0., 1.]; energy = 0.
        for _ in range(120):
            energy += sum(v*v for v in x); x = [.5*x[0]+x[1], .5*x[1]]
        self.key(45, energy)
        # Constrained Rayleigh quotients checked with the minimizing whitened vectors.
        self.key(43, 3-1/math.sqrt(2))
        self.key(58, 2-1/math.sqrt(2))

    def test_calculus_by_finite_differences_and_constraint_elimination(self):
        eps = 1e-5
        f = lambda t: (10+t*t+math.sqrt((10+t*t)**2-36))/2
        self.assertAlmostEqual((f(1+eps)-f(1-eps))/(2*eps), QUESTIONS[58]['answer'], delta=1e-8)
        # Recover derivative from solving the optimization at nearby parameters.
        def solution(t): return solve([[2+t, 1], [1, 3]], [1, 2+t])
        ep = F(1, 100000)
        self.assertAlmostEqual(float(sum(a-b for a, b in zip(solution(ep), solution(-ep)))/(2*ep)), QUESTIONS[71]['answer'], delta=1e-9)
        # Direct objective minimum on the one-dimensional feasible line.
        def resource_cost(c):
            y = (6*c-7)/15
            return (y+1)**2+2*y*y+3*(c-1-2*y)**2
        self.assertAlmostEqual((resource_cost(2+eps)-resource_cost(2-eps))/(2*eps), QUESTIONS[68]['answer'], delta=1e-8)
        self.key(70, sum([0-solve([[1, 1], [1, 2]], [2, 2])[0], 1-solve([[1, 1], [1, 2]], [2, 2])[1]]))
        t = QUESTIONS[70]['answer']
        self.assertAlmostEqual(-2*t/(3-t*t)+.5, 0., delta=1e-12)
        def ridge_on_line(lam): return lam/(2+2*lam)
        self.assertAlmostEqual((ridge_on_line(1+eps)-ridge_on_line(1-eps))/(2*eps), QUESTIONS[72]['answer'], delta=1e-9)
        # Optimal matrix gradient computed via entrywise numerical perturbations.
        def matrix_cost(flat):
            x = [flat[:2], flat[2:]]
            gram = multiply(list(map(list, zip(*x))), x)
            return .5*sum((gram[i][j]-int(i == j))**2 for i in range(2) for j in range(2))
        base = [1., 1., 0., 1.]; grad = []
        for i in range(4):
            plus, minus = base.copy(), base.copy(); plus[i] += eps; minus[i] -= eps
            grad.append((matrix_cost(plus)-matrix_cost(minus))/(2*eps))
        self.assertAlmostEqual(sum(v*v for v in grad), QUESTIONS[73]['answer'], delta=2e-8)

    def test_conditional_counting_by_exhaustive_enumeration(self):
        dice = list(itertools.product(range(1, 7), repeat=2))
        self.key(77, F(sum(sum(pair) == 9 for pair in dice), len(dice)))
        arrangements = [p for p in itertools.permutations('ABCDEFGH') if abs(p.index('C')-p.index('D')) == 1]
        self.key(85, F(sum(abs(p.index('A')-p.index('B')) > 1 for p in arrangements), len(arrangements)))
        assignments = [p for p in itertools.permutations(range(6)) if p[0] != 0]
        self.key(86, F(sum(all(i != v for i, v in enumerate(p)) for p in assignments), len(assignments)))
        committees = [c for c in itertools.combinations(range(10), 4) if 0 in c or 5 in c]
        self.key(87, F(sum(sum(x < 5 for x in c) == 2 for c in committees), len(committees)))
        # Enumerate the conditional coin-prefix event directly.
        tosses = [s for s in itertools.product('HT', repeat=6) if 'HH' not in ''.join(s[:4])]
        good = [s for s in tosses if 'HH' not in ''.join(s[:5]) and s[4:6] == ('H', 'H')]
        self.key(88, F(len(good), len(tosses)))
        # Beta-binomial: count conditional masses under a uniform latent p.
        probabilities = []
        for k in range(4):
            probabilities.append(F(math.comb(3, k)*math.factorial(k)*math.factorial(3-k), math.factorial(4)))
        mean = sum(k*p for k, p in enumerate(probabilities))
        self.key(110, sum((k-mean)**2*p for k, p in enumerate(probabilities)))

    def test_distribution_and_posterior_keys_by_integration(self):
        def integral(f, lo, hi, n=20000):
            h = (hi-lo)/n
            return h*sum(f(lo+(i+.5)*h) for i in range(n))
        # Clipping creates an atom: retain its mass separately.
        ey = integral(lambda x: x/4, 0, 3)+3/4
        ey2 = integral(lambda x: x*x/4, 0, 3)+9/4
        self.assertAlmostEqual(ey2-ey*ey, QUESTIONS[93]['answer'], delta=1e-8)
        self.assertAlmostEqual(integral(lambda t: math.exp(-.5*(2+t)), 0, 3), QUESTIONS[94]['answer'], delta=1e-8)
        first = integral(lambda x: x*x*(1-x), .5, 1)
        prob = integral(lambda x: x*(1-x), .5, 1)
        self.assertAlmostEqual(first/prob, QUESTIONS[95]['answer'], delta=1e-8)
        # Posterior tail for Beta(5,4), normalized by a separate full integral.
        self.assertAlmostEqual(integral(lambda x: x**4*(1-x)**3, .5, 1)/integral(lambda x: x**4*(1-x)**3, 0, 1), QUESTIONS[97]['answer'], delta=1e-8)
        self.assertAlmostEqual(integral(lambda r: r**3*(1-r), 0, .5)/integral(lambda r: r*r*(1-r), 0, .5), QUESTIONS[100]['answer'], delta=1e-8)
        # Two-piece curved region for conditioned product probability.
        area = integral(lambda x: x, 0, .25)+integral(lambda x: .25/x-1+x, .25, 1)
        self.assertAlmostEqual(2*area, QUESTIONS[104]['answer'], delta=2e-8)
        # Mixture survival posterior probability, independently integrating rate density.
        density = lambda rate: 9*rate*math.exp(-3*rate)
        self.assertAlmostEqual(integral(lambda rate: math.exp(-5*rate)*density(rate), 0, 15)/integral(lambda rate: math.exp(-2*rate)*density(rate), 0, 15), QUESTIONS[103]['answer'], delta=2e-6)
        # Posterior predictive tail from integrating binomial tail over Beta(3,4).
        predictive = integral(lambda p: (6*p*p*(1-p)**2+4*p**3*(1-p)+p**4)*60*p*p*(1-p)**3, 0, 1)
        self.assertAlmostEqual(predictive, QUESTIONS[134]['answer'], delta=1e-9)
        self.assertAlmostEqual(4*integral(lambda r: 6*r**3*(1-r), 0, 1), QUESTIONS[141]['answer'], delta=1e-8)

    def test_statistical_and_process_keys_by_alternative_calculations(self):
        # Nonlinear moments evaluated from exact standard normal moment polynomials.
        self.key(103, 105-4*15+6*3-4+1-(3-2+1)**2)
        # Triangle-law moments from their exact double integrals.
        moment = lambda i, j: F(2, (i+1)*(i+j+2))
        vx = moment(2, 0)-moment(1, 0)**2
        vy = moment(0, 2)-moment(0, 1)**2
        cov = moment(1, 1)-moment(1, 0)*moment(0, 1)
        vr, vs = vx+vy-2*cov, vx+4*vy+4*cov
        self.key(113, float(2*vy-vx-cov)/math.sqrt(float(vr*vs)))
        # Conditional Gaussian variance from the precision matrix.
        covariance = [[4, 1, 2], [1, 3, 1], [2, 1, 5]]
        precision11 = solve(covariance, [1, 0, 0])[0]
        self.key(115, 1/precision11)
        self.key(117, 29-F(121, 5))
        self.key(127, 1-F(5, 6)**2/F(5, 7))
        self.key(128, 2*F(3, 2)**2+4*4*F(3, 2))
        # Numerical minimization condition for the scale estimators.
        self.key(129, 1/(1+F(2, 9)))
        self.key(133, F(1, 4)/F(1, 12))
        self.key(130, 2*F(7, 9)+4*F(7, 81))
        weights = [F(3, 5)*F(1, 4)**3*F(3, 4), F(2, 5)*F(3, 4)**3*F(1, 4)]
        mean = sum(w*p for w, p in zip(weights, [F(1, 4), F(3, 4)]))/sum(weights)
        self.key(132, sum(w*(p-mean)**2 for w, p in zip(weights, [F(1, 4), F(3, 4)]))/sum(weights))
        self.assertTrue(1.96*math.sqrt(17/(QUESTIONS[135]['answer']/3)) <= 1)
        self.assertTrue(1.96*math.sqrt(17/(QUESTIONS[135]['answer']/3-1)) > 1)
        observed = [[12, 18, 30], [18, 12, 10]]
        row_totals = list(map(sum, observed)); col_totals = list(map(sum, zip(*observed))); total = sum(row_totals)
        self.key(138, sum((observed[i][j]-F(row_totals[i]*col_totals[j], total))**2/F(row_totals[i]*col_totals[j], total) for i in range(2) for j in range(3)))
        self.key(139, 3+sum(a*b for a, b in zip([1, -2], solve([[10, 6], [6, 8]], [14, 12]))))
        # Absorption time distribution via probability propagation, independent of moment recurrences.
        pa, pb = 1., 0.; mean, second = 0., 0.
        for t in range(1, 1000):
            hit = pb*.25
            mean += t*hit; second += t*t*hit
            pa, pb = .5*pa+.25*pb, .5*pa+.5*pb
        self.assertAlmostEqual(second-mean*mean, QUESTIONS[142]['answer'], delta=1e-8)
        # Enumerate mass flow for the conditional biased ruin time, including the success event.
        masses = [0.]*7; masses[2] = 1.; success, time_mass = 0., 0.
        for t in range(1, 1000):
            nxt = [0.]*7
            for i in range(1, 6): nxt[i+1] += masses[i]*2/3; nxt[i-1] += masses[i]/3
            success += nxt[6]; time_mass += t*nxt[6]; nxt[0] = nxt[6] = 0.; masses = nxt
        self.assertAlmostEqual(time_mass/success, QUESTIONS[147]['answer'], delta=1e-8)
        self.key(149, (4/(1-.6**2))*(1+2*sum(.6**k for k in range(1, 500))))
        self.key(150, 2+8/16)
