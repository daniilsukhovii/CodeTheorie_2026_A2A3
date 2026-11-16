"""Generic simulated annealing — interface types (agent) and student kernels K16-K18.

SPEC.md §3.8, §7.3-7.4. Generic over the state type ``S`` so that Opgaven 1, 3 and 4
can reuse it with other keys [S C4]. Convention: HIGHER score = BETTER.
"""
import math
import random
from cmath import exp
from collections.abc import Callable, Sequence
from dataclasses import dataclass

type Schedule = Sequence[tuple[float, int]]
"""Temperature steps: (temperature, number of iterations at that temperature)."""


@dataclass(frozen=True, slots=True)
class StepInfo:
    """Passed to ``on_step`` once after every temperature step (progress output)."""

    step: int  # 0-based index of the step that just finished
    temperature: float
    current_score: float
    best_score: float
    iterations_done: int  # total iterations so far, over all steps
    accepted: int  # total accepted candidates so far


@dataclass(frozen=True, slots=True)
class AnnealResult[S]:
    best_state: S
    best_score: float
    final_state: S
    final_score: float
    iterations: int  # number of candidates generated and scored (= Σ iterations of schedule)
    accepted: int  # number of candidates accepted (became the current state)
    improvements: int  # number of times best_state was replaced


# STUDENT KERNEL
def accept(delta: float, temperature: float, rng: random.Random) -> bool:
    """K16 — Metropolis acceptance rule.

    Contract
        delta       : score(candidate) − score(current), in the units of the score
                      (for Playfair: nats of a 597-term 4-gram sum). delta ≥ 0 = not worse.
        temperature : T > 0, same units as delta.
        rng         : the run's random.Random (explicit seed!) — never the module-level
                      random functions.
        returns     : True  if delta ≥ 0;
                      otherwise True with probability exp(delta / T), i.e. iff
                      u < exp(delta / T) with u = rng.random() drawn once.
    Invariants
        - never accepts when exp(delta/T) is (numerically) 0, always accepts delta ≥ 0;
        - with delta = −T·ln 2 the acceptance frequency is ≈ 0.5 (tested, SPEC §11.9).

    Pseudocode
        IF delta ≥ 0 THEN RETURN true
        u ← next uniform number in [0, 1) from rng
        RETURN u < e^(delta ÷ T)

    """
    if delta >= 0:
        return True

    u = rng.uniform(0,1)
    return u < math.exp(delta / temperature)

    """

    Hints
        - Draw u only in the "worse" branch, as in the pseudocode. Drawing it on every call
          is also correct, but it changes the random stream, so a seed then reproduces a
          different (equally valid) run; the tests only check frequencies.
        - delta is negative in the interesting branch, so exp(delta/T) ∈ (0, 1); there is
          no overflow risk. Do not swap the sign (exp(−delta/T) would accept almost all
          worse moves).
        - The temperature must have the SAME scale as delta: with the 600-letter SUM, a
          typical one-swap worsening is a few to a few hundred nats, which is why T starts
          at 46 (SPEC §7.4, [M §8]).

    Complexity: O(1).
    References: SPEC.md §3.8, §7.3, §11.9; docs/PLAYFAIR_MODEL.md §8 ("acceptance exp(Δ/T)").
    """
    raise NotImplementedError("student kernel: accept")


# STUDENT KERNEL
def linear_schedule(t0: float, t_step: float, iterations_per_step: int) -> list[tuple[float, int]]:
    """K17 — linear cooling schedule.

    Contract
        returns [(T_0, m), (T_1, m), …, (T_{K−1}, m)] with T_k = t0 − k·t_step,
        K = round(t0 / t_step) steps and m = iterations_per_step.
        Defaults (SPEC §7.4): t0 = 46.0, t_step = 0.46, m = 3000 → K = 100 steps,
        T_0 = 46.0, T_99 = 0.46, total 300 000 iterations.
        Requires t0 > 0, t_step > 0, iterations_per_step ≥ 1 (ValueError otherwise).
    Invariants
        - strictly decreasing temperatures, all > 0 (the schedule never reaches 0:
          with K = t0/t_step the last value is t0 − (K−1)·t_step = t_step);
        - linear_schedule(0.46, 0.46, 1) == [(0.46, 1)] (used by the preflight, §8.7).

    Pseudocode
        IF t0 ≤ 0 OR t_step ≤ 0 OR iterations_per_step < 1 THEN FAIL with ValueError
        K ← nearest integer to t0 ÷ t_step
        result ← empty list
        FOR k FROM 0 TO K − 1 DO
            append ( t0 − k · t_step , iterations_per_step ) to result
        END
        RETURN result
    """

    if t0 <= 0 or t_step <= 0 or iterations_per_step < 1:
        raise ValueError("strictly decreasing temperatures")
    k = round(t0/t_step)

    result = []
    for k in range(k):
        result.append((t0-k*t_step, iterations_per_step))
    return result



    """
    Hints
        - Floating point: t0 ÷ t_step is not always an exact integer (46 ÷ 0.46 happens to
          give 100.0, but other pairs give e.g. 99.99999999999999), so take the NEAREST
          integer; truncating would lose a step.
        - Compute T_k as t0 − k·t_step (not by repeated subtraction, which accumulates
          rounding error); the test allows an absolute tolerance of 1e-9.
        - The scale of t0 is tied to the score: changing the log base, using an average
          instead of a sum, or scoring more letters requires new t0/t_step [M §8].
          The geometric schedule 10 → 0.05 froze in a wrong key in the planning
          experiment (0/3 solved) — the linear one solved 4/4 [M §8].

    Complexity: O(K).
    References: SPEC.md §3.8, §7.4, §11.9; ASSUMPTIONS.md B3; docs/PLAYFAIR_MODEL.md §8.
    """
    raise NotImplementedError("student kernel: linear_schedule")


# STUDENT KERNEL
def anneal[S](
    initial: S,
    score: Callable[[S], float],
    mutate: Callable[[S, random.Random], S],
    schedule: Schedule,
    rng: random.Random,
    on_step: Callable[[StepInfo], None] | None = None,
) -> AnnealResult[S]:
    """K18 — generic simulated-annealing loop (higher score = better).

    Contract
        initial  : start state (for Playfair a 25-letter key string).
        score    : state → float, higher is better (Playfair: K08 sum on 600 letters).
        mutate   : (state, rng) → a NEW state; must not modify its input (K15).
        schedule : sequence of (temperature, iterations) pairs (K17).
        rng      : explicit random.Random; pass it to mutate and to accept (K16) — never
                   use the global random module, so a seed reproduces the run exactly.
        on_step  : if given, called once after each temperature step with
                   StepInfo(step = index of that step, temperature, current_score,
                   best_score, iterations_done (cumulative), accepted (cumulative)).
        returns  : AnnealResult(best_state, best_score, final_state, final_score,
                   iterations, accepted, improvements).
    Invariants
        - iterations = Σ of the iteration counts in the schedule (the initial scoring is
          not an iteration); best_score ≥ final_score; best_score ≥ score(initial);
        - best_score == score(best_state) and final_score == score(final_state);
        - on_step is called exactly len(schedule) times.

    Pseudocode
        current ← initial ; current_score ← score(initial)        ⟵ scored once, before the loop
        best ← current ; best_score ← current_score
        iterations ← 0 ; accepted ← 0 ; improvements ← 0
        FOR EACH (step_index, (T, m)) IN schedule DO
            REPEAT m TIMES
                candidate ← mutate(current, rng)
                candidate_score ← score(candidate)
                iterations ← iterations + 1
                IF accept(candidate_score − current_score, T, rng) THEN
                    current ← candidate ; current_score ← candidate_score
                    accepted ← accepted + 1
                    IF current_score > best_score THEN
                        best ← current ; best_score ← current_score
                        improvements ← improvements + 1
                    END
                END
            END
            IF on_step given THEN on_step(StepInfo(step_index, T, current_score, best_score,
                                                   iterations, accepted)) END
        END
        RETURN AnnealResult(best, best_score, current, current_score,
                            iterations, accepted, improvements)
    """
    current = initial
    current_score = score(initial)
    best = current
    best_score = current_score
    iterations = 0
    accepted = 0
    improvements = 0

    for (step_index, (t, m)) in enumerate(schedule):
        for _ in range(m):
            candidate = mutate(current, rng)
            candidate_score = score(candidate)
            iterations += 1
            if accept(candidate_score - current_score, t, rng):
                current = candidate
                current_score = candidate_score
                accepted += 1
                if current_score > best_score:
                    best = candidate
                    best_score = current_score
                    improvements += 1

        if on_step is not None:
            on_step(
                StepInfo(
                    step_index,
                    t,
                    current_score,
                    best_score,
                    iterations,
                    accepted
                )
            )

    return AnnealResult(
        best,
        best_score,
        current,
        current_score,
        iterations,
        accepted,
        improvements
    )
    """
    Hints
        - Keep the best state SEPARATELY from the current one: annealing deliberately
          walks downhill sometimes, so the final state is often not the best one.
        - Store scores together with states; never re-score the current state in the loop
          (scoring is the expensive part: one decryption + 597 table look-ups for Playfair).
        - States must be immutable values or copied before mutation: if mutate changed its
          input in place, "best" would silently change together with "current". With
          Playfair keys as Python str this is automatic (strings are immutable); a list
          state would need an explicit copy.
        - Δ = candidate − current (not candidate − best).
        - Hoist attribute look-ups (e.g. bind rng and the functions to local names) out of
          the inner loop; it runs 300 000 times per Playfair run.

    Complexity: O(I · (cost(mutate) + cost(score))) for I = total iterations; O(1) extra
    states.
    References: SPEC.md §3.8, §7.3-7.4, §11.9; ASSUMPTIONS.md B1, C4;
    docs/PLAYFAIR_MODEL.md §8.
    """
    raise NotImplementedError("student kernel: anneal")
