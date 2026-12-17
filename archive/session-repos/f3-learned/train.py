"""Run only independent-output null calibration, recording every seed."""
import os
for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(name, "2")
import argparse
import json
import math
import time
import warnings
from pathlib import Path
import numpy as np
import sklearn
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from gen import null_pairs
from features import transform


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, default=4096)
    parser.add_argument("--width", type=int, choices=(8, 32), default=8)
    parser.add_argument("--output", default="results/null.json")
    args = parser.parse_args()
    rows = []
    for seed in range(5):
        y, yp, labels = null_pairs(args.n, args.width, seed)
        train, test = train_test_split(np.arange(args.n), test_size=0.25,
                                      stratify=labels, random_state=seed)
        for feature in ("F1", "F2", "F3", "F4"):
            x = transform(y, yp, args.width, feature)
            models = {
                "logistic": LogisticRegression(max_iter=300, random_state=seed),
                "boosting": HistGradientBoostingClassifier(random_state=seed),
                "mlp": MLPClassifier(hidden_layer_sizes=(256, 256),
                                     early_stopping=True, random_state=seed),
            }
            for name, model in models.items():
                start = time.monotonic()
                with warnings.catch_warnings(record=True) as caught:
                    warnings.simplefilter("always")
                    model.fit(x[train], labels[train])
                correct = int(np.count_nonzero(model.predict(x[test]) == labels[test]))
                accuracy = correct / len(test)
                rows.append(dict(seed=seed, feature=feature, model=name,
                                 correct=correct, n_test=len(test), accuracy=accuracy,
                                 binomial_se=math.sqrt(accuracy * (1 - accuracy) / len(test)),
                                 null_se=0.5 / math.sqrt(len(test)),
                                 seconds=time.monotonic() - start,
                                 warnings=[str(w.message) for w in caught]))
        print(f"completed seed {seed}", flush=True)
    summary = []
    for feature in ("F1", "F2", "F3", "F4"):
        for name in ("logistic", "boosting", "mlp"):
            group = [v for v in rows if v["feature"] == feature and v["model"] == name]
            correct = sum(v["correct"] for v in group)
            total = sum(v["n_test"] for v in group)
            p = correct / total
            summary.append(dict(feature=feature, model=name, mean_test_accuracy=p,
                                pooled_binomial_se=math.sqrt(p * (1 - p) / total),
                                seed_sd=float(np.std([v["accuracy"] for v in group], ddof=1)),
                                all_seeds_above_four_sigma=all(
                                    v["accuracy"] > 0.5 + 4 * v["null_se"] for v in group)))
    result = dict(scope="independent-output generator-source null calibration only",
                  n_total_per_seed=args.n, width=args.width, seeds=list(range(5)),
                  split="75% training / 25% test, stratified; internal early stopping",
                  numpy=np.__version__, sklearn=sklearn.__version__,
                  summary=summary, runs=rows)
    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
