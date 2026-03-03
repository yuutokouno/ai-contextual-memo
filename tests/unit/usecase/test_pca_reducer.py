import pytest

from app.infrastructure.memo.external.pca_reducer import reduce_to_3d


@pytest.mark.unit
class TestPCAReducer:
    def test_空リストでは空を返す(self) -> None:
        result = reduce_to_3d([])
        assert result == []

    def test_1件では原点を返す(self) -> None:
        result = reduce_to_3d([[1.0, 2.0, 3.0]])
        assert result == [{"x": 0.0, "y": 0.0, "z": 0.0}]

    def test_2件以上で3次元座標が返る(self) -> None:
        embeddings = [
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
            [0.0, 0.0, 1.0],
        ]
        result = reduce_to_3d(embeddings, scale=10.0)

        assert len(result) == 3
        for pos in result:
            assert "x" in pos
            assert "y" in pos
            assert "z" in pos

    def test_スケール範囲内に収まる(self) -> None:
        embeddings = [
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
            [0.0, 0.0, 1.0],
            [1.0, 1.0, 0.0],
        ]
        scale = 15.0
        result = reduce_to_3d(embeddings, scale=scale)

        for pos in result:
            assert abs(pos["x"]) <= scale + 0.01
            assert abs(pos["y"]) <= scale + 0.01
            assert abs(pos["z"]) <= scale + 0.01

    def test_L2正規化で類似ベクトルが近くなる(self) -> None:
        # Vectors with same direction but different magnitude
        embeddings = [
            [1.0, 0.0, 0.0],
            [2.0, 0.0, 0.0],  # same direction as first
            [0.0, 1.0, 0.0],  # orthogonal
        ]
        result = reduce_to_3d(embeddings)

        # After L2 normalization, [1,0,0] and [2,0,0] become identical
        # so they should be at the same position
        d_same = (
            (result[0]["x"] - result[1]["x"]) ** 2
            + (result[0]["y"] - result[1]["y"]) ** 2
            + (result[0]["z"] - result[1]["z"]) ** 2
        ) ** 0.5
        d_diff = (
            (result[0]["x"] - result[2]["x"]) ** 2
            + (result[0]["y"] - result[2]["y"]) ** 2
            + (result[0]["z"] - result[2]["z"]) ** 2
        ) ** 0.5

        assert d_same < d_diff
