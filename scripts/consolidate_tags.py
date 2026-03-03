"""Consolidate bloated tags on existing memos to max 3 broad categories."""

import httpx

BASE_URL = "http://localhost:8000"

# Mapping: broad category -> keywords that match current tags
TAG_RULES: list[tuple[str, list[str]]] = [
    ("物理学", [
        "ニュートン", "運動", "慣性", "力", "加速度", "作用反作用",
        "量子力学", "波動", "シュレーディンガー", "不確定性", "観測",
        "相対性理論", "光速", "時空", "重力", "GPS",
    ]),
    ("生物学", [
        "DNA", "二重らせん", "塩基", "セントラルドグマ", "RNA", "タンパク質",
        "mRNA", "リボソーム", "転写", "翻訳",
        "進化論", "ダーウィン", "自然選択", "突然変異", "ガラパゴス", "フィンチ",
        "光合成", "葉緑体", "カルビン", "ATP", "NADPH",
    ]),
    ("経済学", [
        "需要", "供給", "均衡価格", "弾力性", "市場",
        "GDP", "経済指標", "経済成長", "インフレ", "名目", "実質",
        "インフレーション", "デフレ", "物価", "中央銀行", "金利", "金融",
    ]),
    ("哲学", [
        "デカルト", "懐疑", "コギト", "存在論",
        "プラトン", "イデア", "洞窟", "形而上学",
        "功利主義", "ベンサム", "ミル", "倫理学", "トロッコ", "幸福",
    ]),
    ("心理学", [
        "マズロー", "欲求", "自己実現", "モチベーション",
        "認知バイアス", "確証バイアス", "アンカリング", "サンクコスト", "意思決定",
        "パブロフ", "条件づけ", "連合学習", "行動心理学",
    ]),
    ("音楽", [
        "音楽理論", "12音階", "長調", "短調", "コード", "和音", "ダイアトニック",
        "ジャズ", "ニューオーリンズ", "ビバップ", "即興", "マイルス",
    ]),
    ("料理・食科学", [
        "メイラード", "料理科学", "アミノ酸", "褐色", "焙煎",
        "出汁", "うま味", "グルタミン酸", "イノシン酸", "昆布", "鰹節",
        "発酵", "乳酸菌", "酵母", "麹菌",
    ]),
    ("天文学", [
        "太陽系", "惑星", "小惑星", "カイパー", "冥王星",
        "ブラックホール", "事象の地平", "ホーキング", "M87",
        "ロケット", "推進", "ツィオルコフスキー",
    ]),
    ("歴史", [
        "産業革命", "蒸気機関", "イギリス", "労働",
        "フランス革命", "バスティーユ", "人権宣言", "ナポレオン", "ロベスピエール",
        "明治維新", "廃藩置県", "殖産興業", "文明開化",
    ]),
    ("数学", [
        "微分積分", "導関数", "定積分", "ライプニッツ",
        "確率論", "ベイズ", "大数の法則", "中心極限",
        "フーリエ", "FFT", "周波数", "信号処理", "JPEG",
    ]),
    ("地球科学", [
        "プレート", "地質学", "ウェゲナー", "地震", "火山", "マントル",
        "気候変動", "温室効果", "CO2", "パリ協定", "化石燃料",
    ]),
    ("医学", [
        "免疫", "白血球", "T細胞", "B細胞", "抗体", "ワクチン",
        "睡眠", "ノンレム", "レム", "成長ホルモン",
    ]),
    ("言語学", [
        "ソシュール", "シニフィアン", "シニフィエ", "ラング", "パロール",
        "チョムスキー", "生成文法", "普遍文法", "深層構造",
    ]),
    ("美術", [
        "印象派", "モネ", "筆触分割", "近代美術",
        "遠近法", "パースペクティブ", "消失点", "ブルネレスキ", "ルネサンス",
    ]),
    ("社会学", [
        "ウェーバー", "官僚制", "組織論",
        "デュルケーム", "社会的事実", "自殺率", "社会的統合",
    ]),
    ("建築・工学", [
        "建築", "ラーメン構造", "壁式", "トラス", "RC造", "耐震", "免震", "制振",
        "土壌", "植物栄養", "窒素", "リン酸", "カリウム",
    ]),
    ("Python", ["Python", "Pydantic", "FastAPI", "SQLAlchemy", "pytest"]),
    ("Web開発", [
        "JavaScript", "React", "TypeScript", "JSX", "props", "state", "useState",
        "Hooks", "useEffect", "Tailwind", "CSS", "Flexbox", "レイアウト",
        "REST API", "GET", "POST", "PUT", "DELETE", "HTTP",
    ]),
    ("コンピュータ科学", [
        "アルゴリズム", "計算量", "Big-O", "ソート", "データ構造",
        "オブジェクト指向", "カプセル化", "継承", "ポリモーフィズム", "SOLID",
        "TDD", "テスト駆動", "fixture",
        "デコレータ", "高階関数",
        "機械学習", "教師あり", "教師なし", "過学習", "正則化",
        "ベクトル検索", "embedding", "コサイン類似度", "pgvector", "RAG",
    ]),
    ("インフラ・セキュリティ", [
        "Docker", "Dockerfile", "docker-compose", "コンテナ",
        "CI/CD", "GitHub Actions", "DevOps",
        "Git", "ブランチ", "バージョン管理", "commit", "reflog",
        "Linux", "コマンドライン", "chmod", "grep", "sed", "awk",
        "TCP/IP", "DNS", "HTTPS", "TLS", "暗号化",
        "XSS", "CSRF", "SQLインジェクション", "OWASP", "セキュリティ",
        "認証", "JWT", "OAuth", "トークン",
    ]),
    ("データベース", [
        "正規化", "テーブル設計", "外部キー", "リレーション", "JOIN",
        "PostgreSQL", "ORM", "CRUD", "セッション管理",
    ]),
    ("設計・アーキテクチャ", [
        "クリーンアーキテクチャ", "依存関係", "Domain", "Repository",
        "テスタビリティ", "設計パターン", "依存性注入", "Depends",
        "型ヒント", "mypy", "型安全", "型チェック", "型アノテーション",
    ]),
]


def classify(current_tags: list[str]) -> list[str]:
    """Return max 3 broad tags based on keyword matching."""
    tag_text = " ".join(current_tags)
    scores: dict[str, int] = {}
    for category, keywords in TAG_RULES:
        hits = sum(1 for kw in keywords if kw in tag_text)
        if hits > 0:
            scores[category] = hits
    ranked = sorted(scores, key=lambda c: scores[c], reverse=True)
    return ranked[:3] if ranked else current_tags[:3]


def main() -> None:
    client = httpx.Client(base_url=BASE_URL, timeout=30.0)

    resp = client.get("/memos")
    resp.raise_for_status()
    memos = resp.json()

    print(f"Consolidating tags for {len(memos)} memos...\n")

    for i, memo in enumerate(memos, 1):
        old_tags = memo["tags"]
        new_tags = classify(old_tags)

        if old_tags == new_tags:
            continue

        resp = client.patch(
            f"/memos/{memo['id']}",
            json={"tags": new_tags},
        )
        resp.raise_for_status()
        print(
            f"[{i:2d}] {old_tags[:3]}... ({len(old_tags)} tags)"
            f" -> {new_tags}"
        )

    # Summary
    resp = client.get("/memos")
    memos = resp.json()
    all_tags: dict[str, int] = {}
    for m in memos:
        for t in m.get("tags", []):
            all_tags[t] = all_tags.get(t, 0) + 1
    print(f"\nDone! Unique tags: {len(all_tags)}")
    for tag, count in sorted(all_tags.items(), key=lambda x: -x[1]):
        print(f"  {count:3d}  {tag}")


if __name__ == "__main__":
    main()
