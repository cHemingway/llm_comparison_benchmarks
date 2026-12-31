# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "gerbonara==1.6.3", "shapely==2.1.2"]
# ///
"""How a board's angle error and antenna gain change with angle, as angle-detail.json for the viewer. It changes no score.

    uv run benchmarks/aoa/scoring/angle_detail.py jobs/<name>/<trial>
    uv run benchmarks/aoa/scoring/angle_detail.py jobs/<name>/<trial> --angles verifier-40db --em <folder>/em.npz

It uses the simulation that the scorer saved, em.npz, so it needs neither openEMS nor a GPU, and takes under a minute. It
first repeats the scorer's own sum and stops if the answer isn't the one in angles.json.
The scorer only tries tags up to 60 degrees from straight ahead. This goes on to 80, in even steps.
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "receiver" / "tests"))

import angle_score  # noqa: E402
import angles  # noqa: E402

# The patterns stop at 90 degrees and the estimator's search near 85, which would hide errors beyond 80.
THETA = np.arange(0, 81, 5)  # degrees from straight ahead
PHI = np.arange(0, 360, 15)  # degrees round the board, anticlockwise from x in the Gerbers


def detail(em: dict, circuits: np.ndarray, places: np.ndarray, order: list[int], facing: str, groups: list | None, shift: float) -> dict:
    """Errors in degrees and gains in dBi, at the frequency shift that the scorer chose. Lists follow theta, and maps theta then phi."""
    towards = angles.unit(*np.meshgrid(np.radians(THETA), np.radians(PHI), indexing="ij")).reshape(-1, 3)
    if facing != "top":
        towards = towards * [1, 1, -1]
    waves = angles.received(em, circuits, places, towards, facing)
    s = int(np.argmin(np.abs(angles.SHIFTS * 100 - shift)))
    rng = np.random.default_rng(1)
    truth = np.repeat(towards, angles.POLARISATIONS, axis=0)
    errors, gains = [], []
    for c in range(len(angles.CHANNELS)):
        i = c * len(angles.SHIFTS) + s
        signals = waves[i].reshape(-1, len(places))
        found = angles.estimate(signals, order, places, groups or [0] * len(places), em["frequencies"][i], facing, rng)
        errors.append(np.degrees(np.arccos(np.clip(np.sum(found * truth, axis=1), -1, 1))))
        gains.append(np.abs(waves[i]) ** 2)
    e = np.stack(errors).reshape(len(angles.CHANNELS), len(THETA), len(PHI), angles.POLARISATIONS)
    e = np.moveaxis(e, 1, 0)  # [theta, channel, phi, polarisation]
    # Both polarisations together, as in the scorer's antenna_gain_db: [theta, phi, antenna]
    g = (np.mean(gains, axis=0).mean(axis=1) * 2).reshape(len(THETA), len(PHI), len(places))
    flat = e.reshape(len(THETA), -1)

    def db(power):
        return np.round(10 * np.log10(power + 1e-12), 1).tolist()

    def deg(value):
        return np.round(value, 2).tolist()

    return {
        "theta": THETA.tolist(), "phi": PHI.tolist(), "scored_to": angles.VIEW, "snr_db": angles.SNR, "packets": flat.shape[1],
        "error": {"mean": deg(flat.mean(1)), "p90": deg(np.percentile(flat, 90, axis=1)), "min": deg(flat.min(1)), "max": deg(flat.max(1))},
        "error_map": deg(e.mean(axis=(1, 3))),
        "gain": {"mean": db(g.mean(axis=(1, 2))), "min": db(g.min(axis=(1, 2))), "max": db(g.max(axis=(1, 2)))},
    }


def trial_detail(output: Path, saved: Path, scored: dict) -> dict:
    """angle_score.main() keeps none of what it loads, so score_angles() is wrapped to get it."""
    kept = {}
    original = angles.score_angles

    def wrapped(em, circuits, places, order, facing, groups=None):
        kept.update(em=em, circuits=circuits, places=places, order=order, facing=facing, groups=groups)
        return original(em, circuits, places, order, facing, groups)

    angles.score_angles = wrapped
    try:
        again = angle_score.main(output, saved)
    finally:
        angles.score_angles = original
    if abs(again["mean_error"] - scored["mean_error"]) > 0.01 or again["shift_percent"] != scored["shift_percent"]:
        raise ValueError(f"{saved} gives a mean error of {again['mean_error']:.3f} at {again['shift_percent']}%, "
                         f"but the score has {scored['mean_error']:.3f} at {scored['shift_percent']}%")
    names = [a["name"] for a in json.loads((output / "array.json").read_text(encoding="utf-8-sig"))["antennas"]]
    return detail(**kept, shift=scored["shift_percent"]) | {
        "mean_error": round(scored["mean_error"], 2), "antenna_gain_db": dict(zip(names, scored["antenna_gain_db"]))}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("trial", type=Path)
    parser.add_argument("--angles", default="verifier", help="folder with the angles.json that counts")
    parser.add_argument("--em", type=Path, help="em.npz, if it isn't in that folder")
    args = parser.parse_args()
    folder = args.trial / args.angles
    saved = args.em or folder / "em.npz"
    if not saved.is_file():
        parser.error(f"no {saved}")
    scored = json.loads((folder / "angles.json").read_text(encoding="utf-8"))
    if "error" in scored:
        parser.error(f"the board couldn't be simulated: {scored['error']}")
    found = trial_detail(args.trial / "artifacts" / "app" / "output", saved, scored)
    (args.trial / "angle-detail.json").write_text(json.dumps(found) + "\n", encoding="utf-8", newline="\n")
    print(f"{'angle':>6}{'mean':>7}{'p90':>7}{'min':>7}{'max':>7}{'gain':>7}")
    for t, *row in zip(found["theta"], *(found["error"][k] for k in ("mean", "p90", "min", "max")), found["gain"]["mean"]):
        print(f"{t:6}" + "".join(f"{v:7.1f}" for v in row))


if __name__ == "__main__":
    main()
