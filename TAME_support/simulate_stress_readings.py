#!/usr/bin/env python3
"""Can a tracked tadpole cohort separate four readings of "stress"? (Written by Claude.)

Simulated data only. It says nothing about real animals. It asks whether two
statistics, step alignment A and speed-error exponent beta, would differ enough
between readings to be measurable, and where to set the prediction ranges.

Morphospace is R^d with the target at the origin (d=20 is 12 2D landmarks minus
translation, scale and rotation). Each animal starts at error norm about 1.

Readings:
  S1 error_gradient   dx = -M x dt, speed proportional to error
  S2a temperature     undirected motion, step variance proportional to error
  S2b run_and_tumble  fixed speed, keep heading while error falls, else re-draw
  S3 gated_directed   fixed speed toward the target until arrival, then stop
  modular variants    the same undirected rules, run separately in 10 2D organs

Each landmark set is digitized twice with independent error, so noise does not
correlate a step with the direction it is compared against.

Usage: simulate_stress_readings.py [--json OUT]
"""
import argparse
import json

import numpy as np

SEED = 20261108
D = 20
ANIMALS = 30
INTERVALS = 6
SUBSTEPS = 60
COHORTS = 400
NOISES = (0.01, 0.03, 0.06)  # per-coordinate digitizing error, initial error norm = 1
ARRIVAL = 0.05
MODULES = 10


def spectrum(rng, condition):
    """A random SPD rate matrix M = g^-1 H with the given eigenvalue spread."""
    q, _ = np.linalg.qr(rng.normal(size=(D, D)))
    values = np.geomspace(1.0, condition, D)
    return (q * values) @ q.T


def unit(v, axis=-1):
    return v / np.maximum(np.linalg.norm(v, axis=axis, keepdims=True), 1e-12)


def start(rng):
    return unit(rng.normal(size=(ANIMALS, D))) * rng.lognormal(0, 0.25, (ANIMALS, 1))


def error_gradient(rng, condition):
    M = spectrum(rng, condition)
    M = M / np.mean(np.linalg.eigvalsh(M)) * 3.0
    x = start(rng)
    rate = rng.lognormal(0, 0.3, (ANIMALS, 1))
    return run(x, rng, lambda x, dt: -rate * (x @ M) * dt + rng.normal(size=x.shape) * 0.002 * np.sqrt(dt))


def temperature(rng, condition):
    x = start(rng)
    rate = rng.lognormal(0, 0.3, (ANIMALS, 1))

    def step(x, dt):
        moving = np.linalg.norm(x, axis=1, keepdims=True) > ARRIVAL
        scale = np.sqrt(2 * 0.6 * rate * np.linalg.norm(x, axis=1, keepdims=True) / D * dt)
        return moving * scale * rng.normal(size=x.shape)

    return run(x, rng, step)


def run_and_tumble(rng, condition):
    x = start(rng)
    heading = unit(rng.normal(size=x.shape))
    speed = 1.2 * rng.lognormal(0, 0.3, (ANIMALS, 1))
    last = np.linalg.norm(x, axis=1, keepdims=True)

    def step(x, dt):
        nonlocal heading, last
        now = np.linalg.norm(x, axis=1, keepdims=True)
        worse = now >= last
        heading = np.where(worse, unit(rng.normal(size=x.shape)), heading)
        last = now
        return (now > ARRIVAL) * speed * heading * dt

    return run(x, rng, step)


def modular_run_and_tumble(rng, condition):
    x = start(rng)
    heading = unit(rng.normal(size=(ANIMALS, MODULES, 2)))
    speed = 1.2 * rng.lognormal(0, 0.3, (ANIMALS, 1, 1)) / np.sqrt(MODULES)
    last = np.linalg.norm(x.reshape(ANIMALS, MODULES, 2), axis=2, keepdims=True)

    def step(x, dt):
        nonlocal heading, last
        parts = x.reshape(ANIMALS, MODULES, 2)
        now = np.linalg.norm(parts, axis=2, keepdims=True)
        worse = now >= last
        heading = np.where(worse, unit(rng.normal(size=parts.shape)), heading)
        last = now
        return ((now > ARRIVAL / np.sqrt(MODULES)) * speed * heading * dt).reshape(ANIMALS, D)

    return run(x, rng, step)


def modular_temperature(rng, condition):
    x = start(rng)
    rate = rng.lognormal(0, 0.3, (ANIMALS, 1, 1))

    def step(x, dt):
        parts = x.reshape(ANIMALS, MODULES, 2)
        norm = np.linalg.norm(parts, axis=2, keepdims=True)
        scale = np.sqrt(2 * 0.6 * rate * norm / 2 * dt / np.sqrt(MODULES))
        moving = norm > ARRIVAL / np.sqrt(MODULES)
        return (moving * scale * rng.normal(size=parts.shape)).reshape(ANIMALS, D)

    return run(x, rng, step)


def gated_directed(rng, condition):
    x = start(rng)
    speed = 1.4 * rng.lognormal(0, 0.3, (ANIMALS, 1))

    def step(x, dt):
        norm = np.linalg.norm(x, axis=1, keepdims=True)
        heading = unit(-x + rng.normal(size=x.shape) * 0.02)
        return (norm > ARRIVAL) * speed * heading * np.minimum(dt, norm / speed)

    return run(x, rng, step)


def run(x, rng, increment):
    path = [x.copy()]
    dt = 1.0 / (INTERVALS * SUBSTEPS)
    for _ in range(INTERVALS):
        for _ in range(SUBSTEPS):
            x = x + increment(x, dt)
        path.append(x.copy())
    return np.stack(path, axis=1)


def statistics(path, sigma, rng):
    a = path + rng.normal(size=path.shape) * sigma
    b = path + rng.normal(size=path.shape) * sigma
    floor = 9 * D * sigma**2
    step_a, step_b = a[:, 1:] - a[:, :-1], b[:, 1:] - b[:, :-1]
    error2 = np.sum(a[:, :-1] * b[:, :-1], axis=2)
    after2 = np.sum(a[:, 1:] * b[:, 1:], axis=2)
    speed2 = np.sum(step_a * step_b, axis=2)
    keep = (error2 > floor) & (after2 > floor) & (speed2 > 0)
    if keep.sum() < 10:
        return np.nan, np.nan, keep.sum()
    # Alignment: step from digitization a, direction to target from digitization b.
    toward = -b[:, :-1]
    cosine = np.sum(step_a * toward, axis=2) / (
        np.maximum(np.linalg.norm(step_a, axis=2) * np.linalg.norm(toward, axis=2), 1e-12)
    )
    x_, y_ = 0.5 * np.log(error2[keep]), 0.5 * np.log(speed2[keep])
    return float(np.mean(cosine[keep])), float(np.polyfit(x_, y_, 1)[0]), int(keep.sum())


READINGS = {
    "S1 error_gradient (isotropic)": (error_gradient, 1.0),
    "S1 error_gradient (metric spread 4)": (error_gradient, 4.0),
    "S2a temperature": (temperature, 1.0),
    "S2b run_and_tumble": (run_and_tumble, 1.0),
    "S2a temperature (modular 10x2D)": (modular_temperature, 1.0),
    "S2b run_and_tumble (modular 10x2D)": (modular_run_and_tumble, 1.0),
    "S3 gated_directed": (gated_directed, 1.0),
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--json")
    args = parser.parse_args()
    rng = np.random.default_rng(SEED)
    results = {}
    for name, (simulate, condition) in READINGS.items():
        results[name] = {}
        for sigma in NOISES:
            rows = []
            final = []
            for _ in range(COHORTS):
                path = simulate(rng, condition)
                rows.append(statistics(path, sigma, rng))
                final.append(np.median(np.linalg.norm(path[:, -1], axis=1)))
            rows = np.array(rows, dtype=float)
            ok = ~np.isnan(rows[:, 0])
            A = rows[ok, 0]
            beta = rows[ok, 1]
            results[name][str(sigma)] = {
                "cohorts_usable": int(ok.sum()),
                "A_p05": round(float(np.percentile(A, 5)), 3),
                "A_median": round(float(np.median(A)), 3),
                "A_p95": round(float(np.percentile(A, 95)), 3),
                "beta_p05": round(float(np.percentile(beta, 5)), 3),
                "beta_median": round(float(np.median(beta)), 3),
                "beta_p95": round(float(np.percentile(beta, 95)), 3),
                "median_final_error": round(float(np.median(final)), 3),
                "intervals_used": int(np.median(rows[ok, 2])),
            }
    print(f"{'reading':38} {'sigma':>6} {'A p5/med/p95':>22} {'beta p5/med/p95':>24} {'end err':>8} {'used':>5}")
    for name, by_sigma in results.items():
        for sigma, r in by_sigma.items():
            print(f"{name:38} {sigma:>6} {r['A_p05']:7.3f}{r['A_median']:7.3f}{r['A_p95']:7.3f}  "
                  f"{r['beta_p05']:8.3f}{r['beta_median']:8.3f}{r['beta_p95']:8.3f} {r['median_final_error']:8.3f} {r['intervals_used']:5d}")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as handle:
            json.dump({"seed": SEED, "d": D, "animals": ANIMALS, "intervals": INTERVALS, "cohorts": COHORTS, "results": results}, handle, indent=1, sort_keys=True)
            handle.write("\n")


if __name__ == "__main__":
    main()
