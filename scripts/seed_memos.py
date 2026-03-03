"""Seed script to populate ~20 memos for development/demo purposes."""

import httpx

BASE_URL = "http://localhost:8000"

MEMOS = [
    (
        "HTTPの基礎。GET、POST、PUT、DELETEなどのメソッドの違い。"
        "ステータスコード200、404、500の意味。"
        "リクエストヘッダーとレスポンスヘッダーの役割。"
        "REST APIを理解する上で必須の知識。"
    ),
    (
        "CSSのFlexboxレイアウト。display: flexで子要素を横並びにできる。"
        "justify-contentで主軸方向、align-itemsで交差軸方向の配置を制御。"
        "レスポンシブデザインに必須のレイアウト手法。"
    ),
    (
        "JavaScriptの非同期処理。コールバック、Promise、async/awaitの"
        "3つのパターン。Promiseチェーンでの.then()と.catch()。"
        "async/awaitで同期的に書けるが内部はPromise。イベントループの仕組み。"
    ),
    (
        "データベースの正規化。第1正規形から第3正規形まで。"
        "テーブル設計でデータの冗長性を排除し整合性を保つ。"
        "外部キーによるリレーション。正規化しすぎるとJOINが増えて"
        "パフォーマンスに影響する場合もある。"
    ),
    (
        "Gitの内部構造。commit、tree、blobオブジェクト。"
        "HEADは現在のブランチへのポインタ。reflogで操作履歴を追える。"
        "cherry-pickで特定のコミットだけを取り込む。"
    ),
    (
        "Pythonのデコレータパターン。関数を引数に取り関数を返す高階関数。"
        "@構文はシンタックスシュガー。FastAPIの@app.getもデコレータ。"
        "自作デコレータでログ出力やキャッシュを実装できる。"
    ),
    (
        "テスト駆動開発（TDD）の流れ。Red→Green→Refactorのサイクル。"
        "まずテストを書いて失敗させ、最小限の実装で通し、リファクタリングする。"
        "pytestのfixtureでテストの前準備を共通化。"
    ),
    (
        "オブジェクト指向プログラミングの4大原則。"
        "カプセル化、継承、ポリモーフィズム、抽象化。"
        "Pythonではabcモジュールで抽象クラスを定義。"
        "SOLID原則の中でも特に単一責任原則とインターフェース分離原則が重要。"
    ),
    (
        "ベクトル検索の仕組み。テキストをembeddingモデルで数値ベクトルに変換。"
        "コサイン類似度でベクトル間の距離を計算。"
        "pgvectorでPostgreSQLにベクトルインデックスを追加。RAGの基盤技術。"
    ),
    (
        "Tailwind CSSの設計思想。ユーティリティファーストで、"
        "class名に直接スタイルを記述する。"
        "コンポーネント指向と組み合わせるとCSSファイルが不要になる。"
        "v4からCSS変数ベースの設定に変わった。"
    ),
    (
        "認証と認可の違い。認証（Authentication）は本人確認、"
        "認可（Authorization）はアクセス制御。"
        "JWTトークンの構造：header.payload.signature。"
        "OAuth 2.0のフロー。セッションベースとトークンベースの比較。"
    ),
    (
        "クリーンアーキテクチャの考え方。依存関係は外側から内側に向かう。"
        "Domain層はフレームワークに依存しない。"
        "Repositoryパターンでデータアクセスを抽象化。"
        "テスタビリティが大幅に向上する。"
    ),
    (
        "Linuxの基本コマンド。ls、cd、mkdir、rm、cp、mv。"
        "パーミッション（rwx）とchmod。パイプ（|）でコマンドを連結。"
        "grep、sed、awkでテキスト処理。シェルスクリプトで自動化。"
    ),
    (
        "React HooksのuseEffectの正しい使い方。依存配列の重要性。"
        "空配列でマウント時のみ実行。クリーンアップ関数でメモリリーク防止。"
        "useEffectの中でasync関数を直接使えない理由。"
    ),
    (
        "CI/CDパイプラインの構築。GitHub Actionsでプッシュ時に"
        "テスト・lint・ビルドを自動実行。"
        "Dockerイメージのビルドとレジストリへのpush。"
        "デプロイの自動化でヒューマンエラーを防ぐ。"
    ),
    (
        "Pythonの型ヒントとmypy。関数の引数と戻り値に型アノテーション。"
        "Optional、Union、list[str]などの型表現。mypyで静的型チェック。"
        "大規模プロジェクトでバグの早期発見に役立つ。"
    ),
    (
        "ネットワークの基礎。TCP/IPモデルの4層構造。DNS名前解決の仕組み。"
        "HTTPSとTLS/SSLによる暗号化通信。"
        "ポート番号の役割（80=HTTP、443=HTTPS、5432=PostgreSQL）。"
    ),
    (
        "Pydanticによるデータバリデーション。BaseModelを継承してスキーマ定義。"
        "Field()でバリデーションルール追加。"
        "FastAPIと統合してリクエスト/レスポンスの自動検証。"
        "model_validatorでカスタムバリデーション。"
    ),
    (
        "アルゴリズムの計算量（Big-O記法）。"
        "O(1)定数時間、O(n)線形時間、O(log n)対数時間、O(n^2)二次時間。"
        "ソートアルゴリズムの比較：バブルソートO(n^2)、"
        "マージソートO(n log n)。"
    ),
    (
        "Webセキュリティの基礎。XSS（クロスサイトスクリプティング）、"
        "CSRF（クロスサイトリクエストフォージェリ）、SQLインジェクション。"
        "サニタイズ、CSRFトークン、パラメータ化クエリで対策。"
        "OWASP Top 10を意識する。"
    ),
]


def main() -> None:
    client = httpx.Client(base_url=BASE_URL, timeout=60.0)

    print(f"Seeding {len(MEMOS)} memos...\n")

    for i, content in enumerate(MEMOS, 1):
        try:
            resp = client.post("/memos", json={"content": content})
            resp.raise_for_status()
            data = resp.json()
            tags = ", ".join(data.get("tags", []))
            print(f"[{i:2d}/{len(MEMOS)}] {content[:50]}...")
            print(f"         tags: [{tags}]")
        except Exception as e:
            print(f"[{i:2d}/{len(MEMOS)}] ERROR: {e}")

    # Verify total count
    resp = client.get("/memos")
    total = len(resp.json())
    print(f"\nDone! Total memos in DB: {total}")


if __name__ == "__main__":
    main()
