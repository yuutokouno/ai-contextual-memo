"""PCA-based dimensionality reduction for embedding vectors."""

import math

import numpy as np
from sklearn.decomposition import PCA  # type: ignore[import-untyped]


def _l2_normalize(vectors: np.ndarray) -> np.ndarray:
    """L2 normalize each row vector."""
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    norms = np.where(norms == 0, 1.0, norms)
    return vectors / norms


def _clip_outliers(
    coords: np.ndarray, percentile: float = 95.0
) -> np.ndarray:
    """Clip coordinate values to the given percentile range."""
    abs_vals = np.abs(coords)
    threshold = np.percentile(abs_vals, percentile)
    if threshold > 0:
        result: np.ndarray = np.clip(coords, -threshold, threshold)
        return result
    return coords


def reduce_to_3d(
    embeddings: list[list[float]],
    scale: float = 20.0,
) -> list[dict[str, float]]:
    """Reduce high-dimensional embeddings to 3D coordinates using PCA.

    Steps:
        1. L2 normalize input vectors for consistent cosine similarity
        2. PCA to 3 dimensions
        3. Percentile-based outlier clipping (95th percentile)
        4. Scale to [-scale, scale]

    Args:
        embeddings: List of embedding vectors (all same dimensionality).
        scale: Max absolute value for each coordinate axis.

    Returns:
        List of {x, y, z} dicts scaled to [-scale, scale].
    """
    count = len(embeddings)
    if count == 0:
        return []

    if count == 1:
        return [{"x": 0.0, "y": 0.0, "z": 0.0}]

    # L2 normalize for better cosine-similarity-based separation
    arr = np.array(embeddings, dtype=np.float64)
    arr = _l2_normalize(arr)

    n_components = min(3, count)
    pca = PCA(n_components=n_components)
    reduced = pca.fit_transform(arr)

    # Clip outliers to improve spread
    reduced = _clip_outliers(reduced)

    # Pad to 3 dimensions if fewer components were used
    if n_components < 3:
        padding = np.zeros((count, 3 - n_components))
        reduced = np.hstack([reduced, padding])

    # Scale to [-scale, scale]
    max_abs = float(np.max(np.abs(reduced)))
    if max_abs > 0:
        reduced = reduced * (scale / max_abs)

    positions: list[dict[str, float]] = []
    for row in reduced:
        positions.append({
            "x": float(row[0]),
            "y": float(row[1]),
            "z": float(row[2]) if not math.isnan(row[2]) else 0.0,
        })

    return positions
