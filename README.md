# 光検出器の動画と素材 (Python 版)

光検出器の説明動画 3 種類と、スライドや資料に単体で貼れる素材を作るプログラム。
検出器の動く図は素材として 1 か所に書き、動画にも同じ図を埋め込んでいる。このフォルダだけで動くので、フォルダごと渡せる。

| 動画 | 内容 | 長さ |
|---|---|---|
| `out/history.mp4` | 光検出器の歴史 (理想の条件、時代ごとの検出器、指標の年表、現在の到達点) | 4 分 23 秒 |
| `out/detectors.mp4` | PD・APD・PMT・MPPC・HPD の比較 | 3 分 14 秒 |
| `out/hpd1.mp4` 〜 `out/hpd3.mp4` | HPD の説明 (第 1 部 原理とゲイン、第 2 部 なだれ増倍と波高分布、第 3 部 X 線フィードバックとまとめ) | 9 分 49 秒、8 分 41 秒、12 分 28 秒 |

場面ごとの動画は `out/scenes/<動画>/` にある (スライドから場面ごとに開くため)。

| 説明資料 | 内容 |
|---|---|
| `docs/コードの説明.md` | プログラムのつくりと直し方 |
| `docs/データの説明.md` | `geant4_results/` と `script/hpd_data/` の中身、計算のしかた、使う場面、出典 |
| `docs/動画作成仕様書.md` | 動画と素材を作るときの決まり、動画ごとの仕様 |

## 準備

Python 3.10 以上と ffmpeg。conda では、専用の環境を作って入れる。

    conda create -n detectors --override-channels -c conda-forge python=3.13 ffmpeg
    conda activate detectors
    python -m pip install -r requirements.txt

`--override-channels` は defaults (repo.anaconda.com) を使わない指定。そこが 403 で使えない場合も入れられる。

日本語のフォントは自動で探す。別のフォントは環境変数 `PD_FONT` にファイルを指定する。

## 使い方

| やりたいこと | コマンド |
|---|---|
| すべて作る | `python make.py` |
| 動画だけ | `python make.py video` / `video history` / `video hpd` (3 部まとめて) |
| 素材 (GIF・MP4・PNG) だけ | `python make.py assets` / `assets pmt hpd` |
| ページごとの画像と説明文 | `python make.py pages` / `pages history` |
| 1 ページを確認 | `python make.py page history 5 12` (`out/check/`) |
| 台本の書き方を確認し、`{名前}` の値を見る | `python make.py check` / `check hpd1` |
| Geant4 の結果をコピー | `python make.py geant4-copy` (場所が違うとき `--from フォルダ`) |
| コピーした結果からグラフの値を作り直す | `python make.py hpd-data` |
| テスト | `python -m unittest discover tests` |

## 別の資料で使う

- `out/assets/` : 動く図。`dark/` は暗い背景、`light/` は白い背景。説明文と出典は `素材一覧.md`
- `out/pages/<動画>/` : 動画の全ページの画像 (字幕なし、出典つき、1920×960)。画像・説明文・時刻・出典を並べた `<動画>_pages.md` つき

## 直すところ

| 直したいもの | ファイル |
|---|---|
| 字幕・出典・ページの長さ | `script/<動画>.md` |
| 歴史の年・できごと・到達点・文献 | `script/history_table.md` |
| 5 つの検出器の比較表・容量・文献 | `script/detectors_table.md` |
| HPD のグラフの値と字幕の `{名前}` | `script/hpd_data/*.csv` (`make.py hpd-data` が作る) |
| 動く図 | `pdanim/figures/` |
| 動画の場面 | `pdanim/scenes/` |

## Geant4 の結果

シミュレーションは別のフォルダ (`../geant4`) にある。動画を作るときはそこを読まず、コピーもしない。

1. シミュレーションをやり直したら `python make.py geant4-copy` を実行する。必要な 38 個 (約 90 MB) だけを `geant4_results/` にコピーする。1 つでも足りなければ何もコピーしない
2. `python make.py hpd-data` を実行する。`geant4_results/` だけを読み、`script/hpd_data/` を作り直す
3. `python make.py video hpd` で動画を作り直す

コピーした日時と元のファイルの更新日時は `geant4_results/コピーの記録.md` に残る。

## 数値についての注意

- 動く図は、しくみを見せる模式図。寸法・時間・電子の数は実物の縮尺ではない
- HPD の空間電荷の式は、須山論文のデータ (AD 245〜382 V) に合わせた経験式で、論文の式ではない
- 回路雑音 (ENC) と W は、実測に合わせて決めた値
- X 線 1 個から光電子が約 100 個出るという数は仮定で、計算していない
- 引用は論文と浜松ホトニクスの資料。例外は、解説記事 (Riordan 1997) と追悼記事 (NAE 2022) で、動画の中にもそう書いた。Kalibjian 1965 と Suyama 1997 は、須山の博士論文 (2002) の引用による
