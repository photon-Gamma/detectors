# history.mp4 — 台本

<!--
書き方は detectors.md と同じ (ページ = 「## シーン名 開始-終了 見出し」)
- できごと・年・到達点・グラフの値は history_table.md の表から描く
- 検出器の動く図は素材 (figures/) をそのまま埋め込んでいる
-->

## hist_title 0-end タイトル
光検出器は、どのように「光子 1 個」に近づいてきたか

## hist_ideal 0-180 理想の検出器
理想の検出器は、光子を吸収したときにだけ、雑音よりはっきり大きい信号を出す
出典: Natarajan ほか, Supercond. Sci. Technol. 25, 063001 (2012)

## hist_ideal 180-480 理想の条件
実際の検出器は、理想の条件を一つずつ分けて評価する
出典: Eisaman ほか, Rev. Sci. Instrum. 82, 071101 (2011)、Hadfield, Nat. Photon. 3, 696 (2009)

## hist_ideal 480-end 条件どうしの引っ張り合い
条件どうしは引っ張り合う。どれを優先したかの違いが、検出器の種類の多さになった
出典: McIntyre, IEEE Trans. Electron Devices ED-13, 164 (1966)、Natarajan ほか (2012)

## hist_eras 0-150 光を熱として測る
はじめは光を熱として測っていた。1800 年、温度計で目に見えない赤外線が見つかった
出典: Rogalski, Opto-Electron. Rev. 20, 279 (2012)

## hist_eras 150-300 光電効果の発見
1887 年、紫外の光が電気の現象を起こすことが見つかった (光電効果)
出典: Hertz, Ann. Phys. 267, 983 (1887)

## hist_eras 300-450 可視光へ
アルカリ金属を使うと、目に見える光でも電気が流れた
出典: Elster と Geitel の研究 (1889〜93)。arXiv:2304.07121 による

## hist_eras 450-end 光は粒でもある
光は光子という粒で吸収される。では、光子 1 個を測るにはどうすればよいか
出典: Einstein, Ann. Phys. 322, 132 (1905)

## hist_vacuum 0-150 光電管
真空の管の中で、光電面から出た電子を電流として測る光電管が作られた
出典: 浜松ホトニクス『光電子増倍管 その基礎と応用 第 4 版』

## hist_vacuum 150-300 二次電子で増やす
電子を金属などにぶつけると、もっと多くの電子が出る。これを何段も重ねる
出典: Lubsandorzhiev, arXiv:physics/0601159 (2006)

## hist_vacuum 300-450 光電子増倍管
こうして光電子増倍管 (PMT) ができ、光子 1 個でも見える大きさの信号になった
出典: Zworykin ほか, Proc. IRE 24, 351 (1936)

## hist_vacuum 450-end PMT に残る課題
ただし高い電圧と真空の管が必要で、磁場に弱く、量子効率にも限りがある
出典: 浜松ホトニクス『光電子増倍管 その基礎と応用 第 4 版』

## hist_semi 0-150 pn 接合
次は半導体。1940 年、シリコンの pn 接合に光を当てると電圧が出ることが見つかった
出典: Riordan & Hoddeson, IEEE Spectrum 34(6), 46 (1997) (解説記事)

## hist_semi 150-300 PIN フォトダイオード
間に i 層をはさんだ PIN で、光を吸収する層が広くなった
出典: NAE Memorial Tributes 24 (2022) (西澤潤一の追悼記事)

## hist_semi 300-450 PD は増倍しない
光子から電荷への変換は効率がよい。しかし増倍しないので、光子 1 個は雑音に埋もれる
出典: 浜松ホトニクス Si フォトダイオード カタログ KIRD0001E24

## hist_semi 450-600 APD
強い電界で電子をなだれのように増やす、アバランシェ・フォトダイオード (APD) が生まれた
出典: NAE Memorial Tributes 24 (2022) (西澤潤一の追悼記事)

## hist_semi 600-750 増倍のゆらぎ
なだれで増える数は毎回ちがう。このゆらぎが式で表され、設計の指針になった
出典: McIntyre, IEEE Trans. Electron Devices ED-13, 164 (1966)

## hist_semi 750-end 新しい課題
増やすだけでなく、「ゆらがずに」増やすことが次の課題になった
出典: McIntyre, IEEE Trans. Electron Devices ED-13, 164 (1966)

## hist_hybrid 0-150 真空管と半導体を合わせる
光電面の電子を高い電圧で加速し、半導体に打ち込んで増やす案が 1962 年に出た
出典: M. Suyama 博士論文 (2002) 2.1 節

## hist_hybrid 150-300 最初の HPD
1965 年に最初の HPD が作られた。1 回の打ち込みで 1200 倍に増えた
出典: Kalibjian, IEEE Trans. Nucl. Sci. NS-12, 367 (1965)。Suyama 博士論文 (2002) 2.1 節による

## hist_hybrid 300-450 市販の検出器へ
1990 年代、素粒子実験のための開発から市販品ができた。打ち込みだけで 1,000〜5,000 倍のゲイン
出典: Anzivino ほか, Nucl. Instrum. Methods A 365, 76 (1995)

## hist_hybrid 450-600 なだれ増倍と組み合わせる
アバランシェダイオードと組み合わせた小型の HPD で、ゲインは 65,000 になった
出典: Suyama ほか, IEEE Trans. Nucl. Sci. NS-44 (1997)。Suyama 博士論文 (2002) 2.2 節による

## hist_hybrid 600-end ゆらぎの小さい増倍
1 段目で一気に増えるのでゆらぎが小さく、光電子の数を 9 個まで区別できた
出典: Suyama ほか, IEEE Trans. Nucl. Sci. 51, 1056 (2004)

## hist_image 0-150 CCD
画像をとる検出器も進んだ。CCD は、ためた電荷を順に送って 1 か所で読み出す
出典: Boyle & Smith, Bell Syst. Tech. J. 49, 587 (1970)

## hist_image 150-300 CMOS イメージセンサ
CMOS イメージセンサは、画素ごとにアンプを持つ。電力とコストが下がった
出典: Fossum, IEEE Trans. Electron Devices 44, 1689 (1997)

## hist_image 300-450 電子増倍 CCD
残る壁は読み出しの雑音。EMCCD は、読み出す前に電荷を増やして雑音に勝つ
出典: Jerram ほか, Proc. SPIE 4306, 178 (2001)、Hynecek, IEEE Trans. Electron Devices 48, 2238 (2001)

## hist_image 450-end 増やさずに数える
読み出しの雑音を電子 1 個より十分小さくし、増倍なし・室温で光子の数を数えられた
出典: Ma ほか, Optica 4, 1474 (2017)

## hist_infrared 0-150 Si が見えない光
Si は、波長が約 1.1 μm より長い赤外の光をほとんど吸収しない
出典: Rogalski, Opto-Electron. Rev. 20, 279 (2012)

## hist_infrared 150-300 波長を選べる材料
HgCdTe は、混ぜる割合を変えると、吸収できる波長の端を選べる
出典: Lawson ほか, J. Phys. Chem. Solids 9, 325 (1959)

## hist_infrared 300-end 赤外の画像
検出器の列と読み出し回路を組み合わせ、赤外でも画像がとれるようになった。課題は冷却
出典: Rogalski, Opto-Electron. Rev. 20, 279 (2012)

## hist_count 0-150 ガイガーモード
APD を降伏電圧より高い電圧で使うと、光子 1 個でも大きなパルスが出る (SPAD)
出典: Cova ほか, Appl. Opt. 35, 1956 (1996)

## hist_count 150-300 SiPM (MPPC)
小さな SPAD をたくさん並べると、光った画素の数で光子の数がわかる
出典: Renker & Lorenz, JINST 4, P04004 (2009)

## hist_count 300-450 超伝導ナノワイヤ
超伝導の細い線を使う SNSPD は、暗計数がほとんどない
出典: Gol'tsman ほか, Appl. Phys. Lett. 79, 705 (2001)

## hist_count 450-end 超伝導転移端センサ
超伝導の TES では、検出効率 95% (波長 1556 nm) が報告された
出典: Lita ほか, Opt. Express 16, 3032 (2008)

## hist_timeline 0-285 真空管の時代
ここまでを、8 つの指標の年表で見る。1950 年までは真空管が中心

## hist_timeline 285-513 半導体の時代へ
1950 年代から、半導体の検出器と雑音の理論が進む。赤外にも広がる

## hist_timeline 513-855 画像と計数
CCD と CMOS で画像がとれるようになり、固体の素子でも光子を数えられるようになる

## hist_timeline 855-1050 超伝導の検出器
2000 年代からは、超伝導の SNSPD と TES が検出効率を大きく上げる

## hist_timeline 1050-end 理想に近づく
指標ごとに理想へ近づいてきた。ただし、達成した検出器は指標ごとにちがう

## hist_eff 0-160 検出効率の移り変わり
単一光子の検出効率を、報告された年の順に並べる
出典: Cova (1996)、Gol'tsman (2001)、Lita (2008)、Marsili (2013)、Reddy (2020)

## hist_eff 160-300 95% を超える
2008 年の TES で 95%、2020 年の SNSPD で 98% になった
出典: Lita ほか, Opt. Express 16, 3032 (2008)、Reddy ほか, Optica 7, 1649 (2020)

## hist_eff 300-end 残りは 2%
理想の 100% まで、残りは 2%。ただし、どちらも極低温に冷やして使う
出典: Lita ほか, Opt. Express 16, 3032 (2008)、Reddy ほか, Optica 7, 1649 (2020)

## hist_now 0-180 現在の到達点
指標ごとの最高の報告値を並べる。検出器はそれぞれちがう

## hist_now 180-end 1 台ですべては満たせない
どれも引き換えになるものがあり、1 台ですべてを満たす検出器はまだない

## hist_paths 0-180 増倍して雑音に勝つ
理想へ近づく道は三つ。一つ目は、信号を増やして回路の雑音に勝つ道

## hist_paths 180-360 読み出しの雑音を消す
二つ目は、増やさずに、読み出しの雑音そのものを小さくする道
出典: Boyle & Smith (1970)、Fossum (1997)、Ma ほか, Optica 4, 1474 (2017)

## hist_paths 360-end 物理現象を変える
三つ目は、超伝導のような別の現象を使う道。HPD は一つ目の道で、ゆらぎを小さくした
出典: Gol'tsman ほか (2001)、Lita ほか (2008)、Suyama ほか (2004)
